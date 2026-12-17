import logging

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.schemas import ChatRequest, ChatResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Agent Unified System",
    description="Multi-provider gateway and integration readiness registry.",
    version="0.3.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/")
async def root():
    return {
        "name": "AI Agent Unified System",
        "status": "running",
        "version": app.version,
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "version": app.version,
        "configured_chat_providers": len(settings.providers),
    }


@app.get("/v1/providers")
async def list_providers():
    """List configured chat providers and integration-key readiness, never secrets."""
    chat_providers = [
        {
            "id": provider_id,
            "model": provider.model,
            "configured": True,
            "protocol": "openai-compatible",
        }
        for provider_id, provider in sorted(settings.providers.items())
    ]
    integrations = [
        {
            "id": integration_id,
            "key_configured": bool(api_key),
            "status": "credentials_ready_adapter_required" if api_key else "needs_credentials",
        }
        for integration_id, api_key in sorted(settings.integration_keys.items())
    ]
    return {
        "chat_providers": chat_providers,
        "integrations": integrations,
        "default_provider": settings.default_provider,
    }


@app.get("/v1/models")
async def list_models():
    models = [
        {"id": provider.model, "object": "model", "provider": provider_id}
        for provider_id, provider in sorted(settings.providers.items())
    ]
    return {"data": models, "default_provider": settings.default_provider}


@app.post("/v1/chat/completions", response_model=ChatResponse)
async def chat_completions(request: ChatRequest):
    provider_id = (request.provider or settings.default_provider).lower()
    provider = settings.providers.get(provider_id)
    if provider is None:
        if not settings.providers:
            detail = "No chat provider configured. Set AI_PROVIDERS_JSON or AI_BASE_URL and AI_API_KEY."
        else:
            detail = f"Unknown or unconfigured provider: {provider_id}."
        raise HTTPException(status_code=503, detail=detail)

    payload = {
        "model": request.model or provider.model,
        "messages": [message.model_dump() for message in request.messages],
        "temperature": request.temperature,
        "stream": False,
    }
    headers = {"Authorization": f"Bearer {provider.api_key}"}
    url = provider.base_url + "/chat/completions"

    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI provider timed out.")
    except httpx.HTTPStatusError as exc:
        logger.warning("AI provider %s returned HTTP %s", provider_id, exc.response.status_code)
        raise HTTPException(
            status_code=502,
            detail=f"AI provider returned HTTP {exc.response.status_code}.",
        )
    except (httpx.HTTPError, ValueError):
        logger.exception("AI provider %s request failed", provider_id)
        raise HTTPException(status_code=502, detail="Unable to reach AI provider.")

    try:
        return ChatResponse.model_validate(data)
    except Exception:
        logger.exception("AI provider %s returned an unexpected response", provider_id)
        raise HTTPException(status_code=502, detail="Invalid response from AI provider.")

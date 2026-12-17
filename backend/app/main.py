import logging

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.schemas import ChatRequest, ChatResponse, ChatMessage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Agent Unified System",
    description="Unified gateway for AI models and agent workflows.",
    version="0.2.0",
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
    return {"status": "ok", "version": app.version}


@app.get("/v1/models")
async def list_models():
    """Return the configured default model without exposing credentials."""
    return {
        "data": [{"id": settings.default_model, "object": "model"}],
        "default": settings.default_model,
        "provider_configured": bool(settings.ai_base_url and settings.ai_api_key),
    }


@app.post("/v1/chat/completions", response_model=ChatResponse)
async def chat_completions(request: ChatRequest):
    if not settings.ai_base_url or not settings.ai_api_key:
        raise HTTPException(
            status_code=503,
            detail="AI provider is not configured. Set AI_BASE_URL and AI_API_KEY.",
        )

    payload = {
        "model": request.model or settings.default_model,
        "messages": [message.model_dump() for message in request.messages],
        "temperature": request.temperature,
        "stream": False,
    }

    url = settings.ai_base_url.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {settings.ai_api_key}"}

    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI provider timed out.")
    except httpx.HTTPStatusError as exc:
        logger.warning("AI provider returned HTTP %s", exc.response.status_code)
        raise HTTPException(
            status_code=502,
            detail=f"AI provider returned HTTP {exc.response.status_code}.",
        )
    except (httpx.HTTPError, ValueError):
        logger.exception("AI provider request failed")
        raise HTTPException(status_code=502, detail="Unable to reach AI provider.")

    try:
        return ChatResponse.model_validate(data)
    except Exception:
        logger.exception("AI provider returned an unexpected response")
        raise HTTPException(status_code=502, detail="Invalid response from AI provider.")

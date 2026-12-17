import logging

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.schemas import ChatRequest, ChatResponse, AgentRunRequest, WorkflowRunRequest, WebSearchRequest
from app.agents import public_agent_list
from app.agent_runtime import run_agent
from app.web_search import search_web
from app.anthropic_adapter import anthropic_chat_completion

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Agent Unified System",
    description="Multi-provider gateway and agent orchestration API.",
    version="0.5.0",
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
    return {"name": "AI Agent Unified System", "status": "running", "version": app.version, "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "ok", "version": app.version, "configured_chat_providers": len(settings.providers) + int(bool(settings.anthropic_api_key))}


@app.get("/v1/providers")
async def list_providers():
    chat_providers = [
        {"id": provider_id, "model": provider.model, "configured": True, "protocol": "openai-compatible"}
        for provider_id, provider in sorted(settings.providers.items())
    ]
    if settings.anthropic_api_key:
        chat_providers.append({
            "id": "anthropic", "model": settings.anthropic_model,
            "configured": True, "protocol": "anthropic-messages"
        })
    integrations = [
        {"id": integration_id, "key_configured": bool(api_key),
         "status": ("adapter_ready" if integration_id in ("tavily", "anthropic") else "credentials_ready_adapter_required") if api_key else "needs_credentials"}
        for integration_id, api_key in sorted(settings.integration_keys.items())
    ]
    return {"chat_providers": chat_providers, "integrations": integrations, "default_provider": settings.default_provider}


@app.get("/v1/models")
async def list_models():
    models = [{"id": p.model, "object": "model", "provider": pid} for pid, p in sorted(settings.providers.items())]
    if settings.anthropic_api_key:
        models.append({"id": settings.anthropic_model, "object": "model", "provider": "anthropic"})
    return {"data": models, "default_provider": settings.default_provider}


@app.post("/v1/search")
async def web_search(request: WebSearchRequest):
    """Search the web with the configured Tavily API key."""
    return await search_web(request.query, request.max_results)


@app.get("/v1/agents")
async def list_agents():
    return {"data": public_agent_list()}


@app.post("/v1/agents/run")
async def execute_agent(request: AgentRunRequest):
    return await run_agent(request.agent_id, request.task, request.context, request.provider)


@app.post("/v1/workflows/research-plan-write")
async def research_plan_write(request: WorkflowRunRequest):
    """Run three agents in sequence; each stage receives the previous stage output."""
    stages = []
    context = request.context
    for agent_id in ("researcher", "planner", "writer"):
        result = await run_agent(agent_id, request.task, context, request.provider)
        stages.append(result)
        context = "Original context:\n" + request.context + "\n\nPrevious stage output:\n" + result["output"]
    return {"workflow": "research-plan-write", "status": "completed", "stages": stages, "final_output": stages[-1]["output"]}


@app.post("/v1/chat/completions", response_model=ChatResponse)
async def chat_completions(request: ChatRequest):
    provider_id = (request.provider or settings.default_provider).lower()
    if provider_id == "anthropic":
        data = await anthropic_chat_completion(
            [message.model_dump() for message in request.messages],
            model=request.model,
        )
        return ChatResponse.model_validate(data)

    provider = settings.providers.get(provider_id)
    if provider is None:
        detail = "No chat provider configured. Set AI_PROVIDERS_JSON or AI_BASE_URL and AI_API_KEY." if not settings.providers and not settings.anthropic_api_key else f"Unknown or unconfigured provider: {provider_id}."
        raise HTTPException(status_code=503, detail=detail)

    payload = {
        "model": request.model or provider.model,
        "messages": [message.model_dump() for message in request.messages],
        "temperature": request.temperature,
        "stream": False,
    }
    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(
                provider.base_url + "/chat/completions",
                json=payload,
                headers={"Authorization": f"Bearer {provider.api_key}"},
            )
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI provider timed out.")
    except httpx.HTTPStatusError as exc:
        logger.warning("AI provider %s returned HTTP %s", provider_id, exc.response.status_code)
        raise HTTPException(status_code=502, detail=f"AI provider returned HTTP {exc.response.status_code}.")
    except (httpx.HTTPError, ValueError):
        logger.exception("AI provider %s request failed", provider_id)
        raise HTTPException(status_code=502, detail="Unable to reach AI provider.")

    try:
        return ChatResponse.model_validate(data)
    except Exception:
        logger.exception("AI provider %s returned an unexpected response", provider_id)
        raise HTTPException(status_code=502, detail="Invalid response from AI provider.")

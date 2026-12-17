"""Adapter that exposes Anthropic Messages API through our chat-completions shape."""
import time
import uuid

import httpx
from fastapi import HTTPException

from app.config import settings

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_API_VERSION = "2026-10-21"


async def anthropic_chat_completion(messages: list[dict], model: str | None = None) -> dict:
    if not settings.anthropic_api_key:
        raise HTTPException(status_code=503, detail="Claude is not configured. Set ANTHROPIC_API_KEY.")

    system_parts: list[str] = []
    conversation: list[dict] = []
    for message in messages:
        role = message.get("role")
        content = message.get("content", "")
        if role == "system":
            system_parts.append(str(content))
        elif role in ("user", "assistant"):
            conversation.append({"role": role, "content": str(content)})

    if not conversation:
        raise HTTPException(status_code=422, detail="Claude requires at least one user or assistant message.")

    payload = {
        "model": model or settings.anthropic_model,
        "max_tokens": 4096,
        "messages": conversation,
    }
    if system_parts:
        payload["system"] = "\n\n".join(system_parts)

    headers = {
        "x-api-key": settings.anthropic_api_key,
        "anthropic-version": ANTHROPIC_API_VERSION,
        "content-type": "application/json",
    }
    if settings.anthropic_workspace_id:
        headers["anthropic-workspace-id"] = settings.anthropic_workspace_id

    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(ANTHROPIC_API_URL, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Claude API timed out.")
    except httpx.HTTPStatusError as exc:
        # Do not return provider response bodies because they may contain sensitive details.
        raise HTTPException(status_code=502, detail=f"Claude API returned HTTP {exc.response.status_code}.")
    except (httpx.HTTPError, ValueError):
        raise HTTPException(status_code=502, detail="Unable to reach Claude API.")

    try:
        answer = "\n".join(
            block["text"] for block in data["content"]
            if block.get("type") == "text" and isinstance(block.get("text"), str)
        )
        if not answer:
            raise ValueError("Claude returned no text content")
        return {
            "id": data.get("id", f"chatcmpl-{uuid.uuid4().hex}"),
            "object": "chat.completion",
            "created": int(time.time()),
            "model": data.get("model", payload["model"]),
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": answer},
                "finish_reason": data.get("stop_reason") or "stop",
            }],
        }
    except (KeyError, TypeError, ValueError):
        raise HTTPException(status_code=502, detail="Claude API returned an invalid response.")

import httpx
from fastapi import HTTPException

from app.config import settings


async def run_agent(
    agent_id: str,
    task: str,
    context: str = "",
    provider_id: str | None = None,
) -> dict:
    from app.agents import AGENTS

    agent = AGENTS.get(agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail=f"Unknown agent: {agent_id}")

    selected_provider = (provider_id or settings.default_provider).lower()
    provider = settings.providers.get(selected_provider)
    if provider is None:
        raise HTTPException(status_code=503, detail="Selected AI provider is not configured.")

    user_content = task
    if context:
        user_content += "\n\nContext:\n" + context

    payload = {
        "model": provider.model,
        "messages": [
            {"role": "system", "content": agent.system_prompt},
            {"role": "user", "content": user_content},
        ],
        "temperature": 0.4,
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
        answer = data["choices"][0]["message"]["content"]
        if not isinstance(answer, str):
            raise ValueError("Assistant content is not text")
        return {
            "agent_id": agent_id,
            "agent_name": agent.name,
            "provider": selected_provider,
            "model": data.get("model", provider.model),
            "output": answer,
        }
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="AI provider timed out.")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"AI provider returned HTTP {exc.response.status_code}.")
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502, detail="AI provider returned an invalid response.")

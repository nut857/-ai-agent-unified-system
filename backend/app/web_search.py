"""Tavily web-search adapter."""
import httpx
from fastapi import HTTPException

from app.config import settings


async def search_web(query: str, max_results: int = 5) -> dict:
    api_key = settings.integration_keys.get("tavily", "")
    if not api_key:
        raise HTTPException(status_code=503, detail="Tavily is not configured. Set TAVILY_API_KEY in backend/.env.")

    payload = {
        "query": query,
        "search_depth": "basic",
        "max_results": max(1, min(max_results, 10)),
        "topic": "general",
        "include_answer": True,
        "include_raw_content": False,
    }
    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(
                "https://api.tavily.com/search",
                json=payload,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Tavily search timed out.")
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"Tavily returned HTTP {exc.response.status_code}.")
    except (httpx.HTTPError, ValueError):
        raise HTTPException(status_code=502, detail="Unable to reach Tavily search.")

    results = []
    for item in data.get("results", []):
        results.append({
            "title": str(item.get("title", "")),
            "url": str(item.get("url", "")),
            "content": str(item.get("content", "")),
            "score": item.get("score"),
            "published_date": item.get("published_date"),
        })
    return {
        "query": data.get("query", query),
        "answer": data.get("answer", ""),
        "results": results,
        "response_time": data.get("response_time"),
    }

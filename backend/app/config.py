import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Always load backend/.env, regardless of the directory used to start Uvicorn.
_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=_ENV_FILE, override=False)


def _csv_env(name: str, default: str) -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    api_key: str
    model: str


def _load_providers() -> dict[str, Provider]:
    """Load OpenAI-compatible providers from a JSON environment variable."""
    raw = os.getenv("AI_PROVIDERS_JSON", "").strip()
    providers: dict[str, Provider] = {}
    if raw:
        try:
            parsed = json.loads(raw)
            if not isinstance(parsed, dict):
                raise ValueError("AI_PROVIDERS_JSON must be a JSON object")
            for key, value in parsed.items():
                provider_id = str(key).strip().lower()
                if not re.fullmatch(r"[a-z0-9_-]{1,40}", provider_id):
                    raise ValueError(f"Invalid provider id: {provider_id}")
                if not isinstance(value, dict):
                    raise ValueError(f"Provider {provider_id} must be an object")
                base_url = str(value.get("base_url", "")).strip().rstrip("/")
                api_key = str(value.get("api_key", "")).strip()
                model = str(value.get("model", "")).strip()
                if base_url and api_key and model:
                    providers[provider_id] = Provider(provider_id, base_url, api_key, model)
        except (json.JSONDecodeError, ValueError) as exc:
            raise RuntimeError(f"Invalid AI_PROVIDERS_JSON: {exc}") from exc

    legacy_url = os.getenv("AI_BASE_URL", "").strip().rstrip("/")
    legacy_key = os.getenv("AI_API_KEY", "").strip()
    legacy_model = os.getenv("AI_DEFAULT_MODEL", "gpt-4o-mini").strip()
    if legacy_url and legacy_key and legacy_model:
        providers.setdefault("default", Provider("default", legacy_url, legacy_key, legacy_model))
    return providers


class Settings:
    ai_timeout_seconds: float = float(os.getenv("AI_TIMEOUT_SECONDS", "60"))
    cors_origins: list[str] = _csv_env(
        "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
    )
    providers: dict[str, Provider] = _load_providers()
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "").strip()
    anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5").strip()
    anthropic_workspace_id: str = os.getenv("ANTHROPIC_WORKSPACE_ID", "").strip()
    _requested_default: str = os.getenv("AI_DEFAULT_PROVIDER", "").strip().lower()
    default_provider: str = (
        _requested_default if _requested_default == "anthropic" and anthropic_api_key
        else _requested_default if _requested_default in providers
        else "default" if "default" in providers
        else "anthropic" if anthropic_api_key
        else next(iter(providers), "")
    )
    integration_keys: dict[str, str] = {
        "tavily": os.getenv("TAVILY_API_KEY", ""),
        "serper": os.getenv("SERPER_API_KEY", ""),
        "brave_search": os.getenv("BRAVE_SEARCH_API_KEY", ""),
        "exa": os.getenv("EXA_API_KEY", ""),
        "anthropic": anthropic_api_key,
        "google_gemini": os.getenv("GEMINI_API_KEY", ""),
        "crewai": os.getenv("CREWAI_API_KEY", ""),
        "omniroute": os.getenv("OMNIROUTE_API_KEY", ""),
        "graphify": os.getenv("GRAPHIFY_API_KEY", ""),
        "ponytail": os.getenv("PONYTAIL_API_KEY", ""),
    }


settings = Settings()

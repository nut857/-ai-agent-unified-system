import os


def _csv_env(name: str, default: str) -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


class Settings:
    ai_base_url: str = os.getenv("AI_BASE_URL", "")
    ai_api_key: str = os.getenv("AI_API_KEY", "")
    default_model: str = os.getenv("AI_DEFAULT_MODEL", "gpt-4o-mini")
    ai_timeout_seconds: float = float(os.getenv("AI_TIMEOUT_SECONDS", "60"))
    cors_origins: list[str] = _csv_env("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")


settings = Settings()

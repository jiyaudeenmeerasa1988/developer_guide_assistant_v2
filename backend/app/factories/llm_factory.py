from langchain_openai import ChatOpenAI

from backend.app.config import Settings
from backend.app.core.errors import ConfigurationError


def create_llm(settings: Settings) -> ChatOpenAI:
    if not settings.openai_api_key:
        raise ConfigurationError("OPENAI_API_KEY is not configured")

    kwargs: dict = {
        "model": settings.llm_model,
        "api_key": settings.openai_api_key,
        "timeout": settings.request_timeout_seconds,
        "max_retries": 2,
    }
    if settings.parsed_temperature is not None:
        kwargs["temperature"] = settings.parsed_temperature

    return ChatOpenAI(**kwargs)

from backend.app.config import Settings
from backend.app.core.errors import ConfigurationError
from backend.app.factories.llm_factory import create_llm
from backend.app.guardrails.base import Guardrail
from backend.app.guardrails.keyword_guardrail import KeywordGuardrail
from backend.app.guardrails.llm_guardrail import LLMGuardrail
from backend.app.guardrails.moderation_guardrail import OpenAIModerationGuardrail
from backend.app.guardrails.off_guardrail import OffGuardrail


def create_guardrail(settings: Settings) -> Guardrail:
    if settings.guardrail_mode == "off":
        return OffGuardrail()
    if settings.guardrail_mode == "keyword":
        return KeywordGuardrail(settings.keyword_blocklist_items)
    if settings.guardrail_mode == "llm":
        return LLMGuardrail(create_llm(settings))
    if settings.guardrail_mode == "openai_moderation":
        if not settings.openai_api_key:
            raise ConfigurationError("OPENAI_API_KEY is required for OpenAI moderation")
        return OpenAIModerationGuardrail(
            api_key=settings.openai_api_key,
            model=settings.guardrail_model,
        )
    raise ConfigurationError(f"Unknown GUARDRAIL_MODE={settings.guardrail_mode}")

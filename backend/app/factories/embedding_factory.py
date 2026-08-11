from __future__ import annotations

from langchain_core.embeddings import Embeddings

from backend.app.config import Settings
from backend.app.core.errors import ConfigurationError


def create_embeddings(settings: Settings) -> Embeddings:
    if settings.embedding_provider == "openai":
        if not settings.openai_api_key:
            raise ConfigurationError("OPENAI_API_KEY is required for OpenAI embeddings")

        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(
            model=settings.embedding_model,
            api_key=settings.openai_api_key,
            request_timeout=settings.request_timeout_seconds,
            max_retries=2,
        )

    if settings.embedding_provider == "huggingface":
        try:
            from langchain_huggingface import HuggingFaceEmbeddings
        except ImportError as exc:
            raise ConfigurationError(
                "Hugging Face embeddings selected. Install "
                "backend/requirements-huggingface.txt first."
            ) from exc

        return HuggingFaceEmbeddings(
            model_name=settings.embedding_model,
            encode_kwargs={"normalize_embeddings": True},
        )

    raise ConfigurationError(
        f"Unsupported embedding provider: {settings.embedding_provider}"
    )

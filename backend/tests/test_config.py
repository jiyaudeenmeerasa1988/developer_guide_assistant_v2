from pathlib import Path

from backend.app.config import Settings


def test_default_model_choices_are_explicit():
    settings = Settings(_env_file=None)
    assert settings.llm_model
    assert settings.embedding_model
    assert settings.embedding_provider in {"openai", "huggingface"}
    assert settings.guardrail_mode in {"off", "keyword", "llm", "openai_moderation"}


def test_paths_are_paths():
    settings = Settings(_env_file=None, docs_dir="data/docs")
    assert isinstance(settings.docs_dir, Path)

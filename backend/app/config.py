from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]

EmbeddingProvider = Literal["openai", "huggingface"]
GuardrailMode = Literal["off", "keyword", "llm", "openai_moderation"]
RetrievalMode = Literal["vector", "hybrid"]


class Settings(BaseSettings):
    """Application configuration loaded from the project-root .env file."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Developer Guide Assistant"
    openai_api_key: str = ""

    llm_model: str = "gpt-4o-mini"
    llm_temperature: str = "0"

    embedding_provider: EmbeddingProvider = "openai"
    embedding_model: str = "text-embedding-3-small"

    guardrail_mode: GuardrailMode = "openai_moderation"
    guardrail_model: str = "omni-moderation-latest"
    guardrail_apply_to_output: bool = True
    keyword_blocklist: str = ""

    retrieval_mode: RetrievalMode = "vector"
    top_k: int = Field(default=4, ge=1, le=20)
    fetch_k: int = Field(default=12, ge=1, le=50)
    multi_query_count: int = Field(default=3, ge=1, le=5)
    enable_query_rewrite: bool = True

    docs_dir: Path = Path("data/docs")
    faiss_dir: Path = Path("data/faiss_index")
    auto_index: bool = True
    trust_local_faiss_index: bool = False
    chunk_size: int = Field(default=900, ge=200, le=4000)
    chunk_overlap: int = Field(default=150, ge=0, le=1000)

    enable_neo4j: bool = False
    neo4j_uri: str = ""
    neo4j_username: str = ""
    neo4j_password: str = ""
    neo4j_database: str = ""
    neo4j_top_k: int = Field(default=3, ge=1, le=10)

    app_api_key: str = ""
    cors_origins: str = "http://localhost:8501,http://127.0.0.1:8501"
    max_history_turns: int = Field(default=6, ge=1, le=30)
    max_upload_mb: int = Field(default=15, ge=1, le=200)
    request_timeout_seconds: int = Field(default=60, ge=5, le=600)
    log_level: str = "INFO"
    no_answer_message: str = (
        "I couldn't find that information in the available developer documentation."
    )

    @field_validator("docs_dir", "faiss_dir", mode="before")
    @classmethod
    def normalize_path(cls, value: str | Path) -> Path:
        path = Path(value)
        return path if path.is_absolute() else PROJECT_ROOT / path

    @field_validator("log_level")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        return value.strip().upper()

    @model_validator(mode="after")
    def validate_cross_fields(self) -> "Settings":
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")
        if self.retrieval_mode == "hybrid" and not self.enable_neo4j:
            raise ValueError("RETRIEVAL_MODE=hybrid requires ENABLE_NEO4J=true")
        return self

    @property
    def parsed_temperature(self) -> float | None:
        raw = self.llm_temperature.strip()
        return None if raw == "" else float(raw)

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def keyword_blocklist_items(self) -> list[str]:
        return [item.strip().lower() for item in self.keyword_blocklist.split(",") if item.strip()]

    @property
    def neo4j_configured(self) -> bool:
        return bool(
            self.enable_neo4j
            and self.neo4j_uri
            and self.neo4j_username
            and self.neo4j_password
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

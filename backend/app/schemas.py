from __future__ import annotations

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(min_length=1, max_length=8000)
    session_id: str = Field(default="default", min_length=1, max_length=128)


class SourceItem(BaseModel):
    id: str
    source: str
    page: int | None = None
    score: float | None = None
    preview: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    session_id: str
    rewritten_question: str
    retrieval_queries: list[str]
    guardrail_mode: str
    citation_valid: bool


class IngestResponse(BaseModel):
    message: str
    files_processed: int
    chunks_indexed: int


class HealthResponse(BaseModel):
    status: str
    llm_model: str
    embedding_provider: str
    embedding_model: str
    guardrail_mode: str
    retrieval_mode: str
    vector_index_ready: bool
    neo4j_enabled: bool
    neo4j_connected: bool


class RuntimeConfigResponse(BaseModel):
    llm_model: str
    embedding_provider: str
    embedding_model: str
    guardrail_mode: str
    guardrail_model: str
    retrieval_mode: str
    top_k: int
    multi_query_count: int
    query_rewrite: bool
    neo4j_enabled: bool

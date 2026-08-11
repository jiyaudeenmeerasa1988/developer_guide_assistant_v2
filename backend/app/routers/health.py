from fastapi import APIRouter, Depends

from backend.app.container import AppContainer
from backend.app.dependencies import get_container
from backend.app.schemas import HealthResponse, RuntimeConfigResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(container: AppContainer = Depends(get_container)) -> HealthResponse:
    settings = container.settings
    return HealthResponse(
        status="ok" if container.vector_store.ready else "degraded",
        llm_model=settings.llm_model,
        embedding_provider=settings.embedding_provider,
        embedding_model=settings.embedding_model,
        guardrail_mode=settings.guardrail_mode,
        retrieval_mode=settings.retrieval_mode,
        vector_index_ready=container.vector_store.ready,
        neo4j_enabled=settings.enable_neo4j,
        neo4j_connected=container.neo4j_store.connected,
    )


@router.get("/config", response_model=RuntimeConfigResponse)
def runtime_config(container: AppContainer = Depends(get_container)) -> RuntimeConfigResponse:
    settings = container.settings
    return RuntimeConfigResponse(
        llm_model=settings.llm_model,
        embedding_provider=settings.embedding_provider,
        embedding_model=settings.embedding_model,
        guardrail_mode=settings.guardrail_mode,
        guardrail_model=settings.guardrail_model,
        retrieval_mode=settings.retrieval_mode,
        top_k=settings.top_k,
        multi_query_count=settings.multi_query_count,
        query_rewrite=settings.enable_query_rewrite,
        neo4j_enabled=settings.enable_neo4j,
    )

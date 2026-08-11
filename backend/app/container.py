from __future__ import annotations

from backend.app.config import Settings
from backend.app.factories.embedding_factory import create_embeddings
from backend.app.factories.llm_factory import create_llm
from backend.app.guardrails.factory import create_guardrail
from backend.app.services.citations import CitationService
from backend.app.services.ingestion import IngestionService
from backend.app.services.intent_router import IntentRouter
from backend.app.services.memory import ConversationMemory
from backend.app.services.neo4j_store import Neo4jStoreService
from backend.app.services.query_planner import QueryPlanner
from backend.app.services.rag_service import RAGService
from backend.app.services.retriever import RetrievalService
from backend.app.services.vector_store import VectorStoreService


class AppContainer:
    """Creates services once and keeps all wiring in one easy-to-debug location."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.llm = create_llm(settings)
        self.embeddings = create_embeddings(settings)
        self.guardrail = create_guardrail(settings)
        self.memory = ConversationMemory(settings.max_history_turns)
        self.vector_store = VectorStoreService(settings, self.embeddings)
        self.neo4j_store = Neo4jStoreService(settings)
        self.ingestion = IngestionService(settings, self.vector_store, self.neo4j_store)
        self.query_planner = QueryPlanner(
            self.llm,
            enable_rewrite=settings.enable_query_rewrite,
            query_count=settings.multi_query_count,
        )
        self.retriever = RetrievalService(settings, self.vector_store, self.neo4j_store)
        self.citations = CitationService()
        self.intent_router = IntentRouter(settings)
        self.rag = RAGService(
            settings=settings,
            llm=self.llm,
            guardrail=self.guardrail,
            memory=self.memory,
            query_planner=self.query_planner,
            retriever=self.retriever,
            citations=self.citations,
            intent_router=self.intent_router,
        )

    def startup(self) -> None:
        if self.settings.enable_neo4j:
            self.neo4j_store.connect()
        self.ingestion.initialize()

    def shutdown(self) -> None:
        self.neo4j_store.close()

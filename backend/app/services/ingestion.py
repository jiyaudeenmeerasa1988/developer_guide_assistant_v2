from __future__ import annotations

import logging

from backend.app.config import Settings
from backend.app.services.chunker import ChunkingService
from backend.app.services.document_loader import DocumentLoaderService
from backend.app.services.neo4j_store import Neo4jStoreService
from backend.app.services.vector_store import VectorStoreService

logger = logging.getLogger(__name__)


class IngestionService:
    """Owns the document -> chunks -> stores ingestion workflow."""

    def __init__(
        self,
        settings: Settings,
        vector_store: VectorStoreService,
        neo4j_store: Neo4jStoreService,
    ):
        self.settings = settings
        self.loader = DocumentLoaderService()
        self.chunker = ChunkingService(settings.chunk_size, settings.chunk_overlap)
        self.vector_store = vector_store
        self.neo4j_store = neo4j_store

    def initialize(self) -> None:
        self.settings.docs_dir.mkdir(parents=True, exist_ok=True)
        self.settings.faiss_dir.mkdir(parents=True, exist_ok=True)

        loaded = self.vector_store.try_load_local()
        if not loaded and self.settings.auto_index:
            self.rebuild()
        elif loaded and self.neo4j_store.connected:
            self._sync_neo4j_from_docs()

    def rebuild(self) -> tuple[int, int]:
        documents, files_processed = self.loader.load_directory(self.settings.docs_dir)
        if not documents:
            self.vector_store.clear()
            logger.warning("No supported documents found in %s", self.settings.docs_dir)
            return files_processed, 0

        chunks = self.chunker.split(documents)
        self.vector_store.build(chunks)
        if self.neo4j_store.connected:
            self.neo4j_store.sync_chunks(chunks)
        logger.info("Indexed %s chunks from %s files", len(chunks), files_processed)
        return files_processed, len(chunks)

    def _sync_neo4j_from_docs(self) -> None:
        documents, _ = self.loader.load_directory(self.settings.docs_dir)
        if documents:
            self.neo4j_store.sync_chunks(self.chunker.split(documents))

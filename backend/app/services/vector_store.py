from __future__ import annotations

import logging
from pathlib import Path
from threading import RLock

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from backend.app.config import Settings
from backend.app.core.errors import IndexNotReadyError
from backend.app.services.index_manifest import IndexManifest

logger = logging.getLogger(__name__)


class VectorStoreService:
    MANIFEST_NAME = "manifest.json"

    def __init__(self, settings: Settings, embeddings: Embeddings):
        self.settings = settings
        self.embeddings = embeddings
        self._store: FAISS | None = None
        self._lock = RLock()

    @property
    def ready(self) -> bool:
        return self._store is not None

    @property
    def manifest_path(self) -> Path:
        return self.settings.faiss_dir / self.MANIFEST_NAME

    def try_load_local(self) -> bool:
        """Load only when the user explicitly trusts the local pickle-backed index."""
        if not self.settings.trust_local_faiss_index:
            logger.info("Local FAISS loading disabled by TRUST_LOCAL_FAISS_INDEX=false")
            return False
        if not self._local_index_is_compatible():
            return False

        try:
            self._store = FAISS.load_local(
                str(self.settings.faiss_dir),
                self.embeddings,
                allow_dangerous_deserialization=True,
            )
            logger.info("Loaded compatible FAISS index from %s", self.settings.faiss_dir)
            return True
        except Exception:
            logger.exception("Failed to load local FAISS index")
            self._store = None
            return False

    def build(self, chunks: list[Document]) -> None:
        if not chunks:
            self.clear()
            return
        with self._lock:
            self._store = FAISS.from_documents(chunks, self.embeddings)
            self.settings.faiss_dir.mkdir(parents=True, exist_ok=True)
            self._store.save_local(str(self.settings.faiss_dir))
            self._expected_manifest().save(self.manifest_path)

    def clear(self) -> None:
        with self._lock:
            self._store = None

    def search(self, query: str, k: int | None = None) -> list[tuple[Document, float]]:
        if self._store is None:
            raise IndexNotReadyError(
                "Vector index is not ready. Add documents to data/docs and rebuild the index."
            )
        return self._store.similarity_search_with_score(query, k=k or self.settings.fetch_k)

    def _expected_manifest(self) -> IndexManifest:
        return IndexManifest.create(
            embedding_provider=self.settings.embedding_provider,
            embedding_model=self.settings.embedding_model,
            chunk_size=self.settings.chunk_size,
            chunk_overlap=self.settings.chunk_overlap,
            docs_dir=self.settings.docs_dir,
        )

    def _local_index_is_compatible(self) -> bool:
        index_file = self.settings.faiss_dir / "index.faiss"
        pickle_file = self.settings.faiss_dir / "index.pkl"
        if not index_file.exists() or not pickle_file.exists():
            return False

        stored = IndexManifest.load(self.manifest_path)
        if stored is None:
            logger.warning("FAISS manifest missing; local index will not be trusted")
            return False

        expected = self._expected_manifest()
        if not stored.compatible_with(expected):
            logger.info("FAISS index configuration/documents changed; rebuild required")
            return False
        return True

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from langchain_core.documents import Document

from backend.app.config import Settings
from backend.app.services.neo4j_store import Neo4jStoreService
from backend.app.services.vector_store import VectorStoreService


@dataclass(frozen=True)
class RetrievedDocument:
    document: Document
    score: float


class RetrievalService:
    def __init__(
        self,
        settings: Settings,
        vector_store: VectorStoreService,
        neo4j_store: Neo4jStoreService,
    ):
        self.settings = settings
        self.vector_store = vector_store
        self.neo4j_store = neo4j_store

    def retrieve(self, queries: list[str]) -> list[RetrievedDocument]:
        ranked_lists: list[list[Document]] = []

        for query in queries:
            vector_hits = self.vector_store.search(query, self.settings.fetch_k)
            ranked_lists.append([doc for doc, _ in vector_hits])

        if self.settings.retrieval_mode == "hybrid" and self.neo4j_store.connected:
            graph_docs: list[Document] = []
            for query in queries:
                graph_docs.extend(self.neo4j_store.search(query, self.settings.neo4j_top_k))
            if graph_docs:
                ranked_lists.append(graph_docs)

        fused = self.reciprocal_rank_fusion(ranked_lists)
        return fused[: self.settings.top_k]

    @classmethod
    def reciprocal_rank_fusion(
        cls,
        ranked_lists: list[list[Document]],
        constant: int = 60,
    ) -> list[RetrievedDocument]:
        scores: dict[str, float] = {}
        documents: dict[str, Document] = {}

        for docs in ranked_lists:
            for rank, doc in enumerate(docs, start=1):
                key = cls._doc_key(doc)
                documents[key] = doc
                scores[key] = scores.get(key, 0.0) + 1.0 / (constant + rank)

        return [
            RetrievedDocument(document=documents[key], score=score)
            for key, score in sorted(scores.items(), key=lambda item: item[1], reverse=True)
        ]

    @staticmethod
    def _doc_key(doc: Document) -> str:
        payload = "|".join(
            [
                str(doc.metadata.get("source", "")),
                str(doc.metadata.get("page", "")),
                doc.page_content,
            ]
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

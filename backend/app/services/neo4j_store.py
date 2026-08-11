from __future__ import annotations

import hashlib
import logging
import re
from typing import Iterable

from langchain_core.documents import Document

from backend.app.config import Settings

logger = logging.getLogger(__name__)
APP_SCOPE = "developer_guide_assistant_v2"


class Neo4jStoreService:
    """Optional Neo4j supplemental lexical retrieval.

    Neo4j is deliberately optional and never blocks application startup.
    A blank NEO4J_DATABASE uses the authenticated user's home database.
    Nodes are scoped to this application so rebuilds do not touch unrelated data.
    """

    def __init__(self, settings: Settings):
        self.settings = settings
        self._driver = None

    @property
    def enabled(self) -> bool:
        return self.settings.neo4j_configured

    @property
    def connected(self) -> bool:
        return self._driver is not None

    def connect(self) -> bool:
        if not self.enabled:
            return False
        try:
            from neo4j import GraphDatabase

            self._driver = GraphDatabase.driver(
                self.settings.neo4j_uri,
                auth=(self.settings.neo4j_username, self.settings.neo4j_password),
            )
            self._driver.verify_connectivity()
            logger.info("Neo4j connectivity verified")
            return True
        except Exception:
            logger.exception("Neo4j connection failed; continuing in vector-only mode")
            self._driver = None
            return False

    def close(self) -> None:
        if self._driver is not None:
            self._driver.close()
            self._driver = None

    def sync_chunks(self, chunks: Iterable[Document]) -> None:
        if self._driver is None:
            return

        rows = []
        for chunk in chunks:
            source = str(chunk.metadata.get("source", "unknown"))
            page = chunk.metadata.get("page")
            text = chunk.page_content
            chunk_id = hashlib.sha256(f"{source}|{page}|{text}".encode("utf-8")).hexdigest()
            rows.append({"id": chunk_id, "source": source, "page": page, "text": text})

        delete_query = """
        MATCH (n {app_scope: $app_scope})
        DETACH DELETE n
        """
        insert_query = """
        UNWIND $rows AS row
        MERGE (d:DeveloperDocument {source: row.source, app_scope: $app_scope})
        MERGE (c:DeveloperChunk {id: row.id, app_scope: $app_scope})
        SET c.text = row.text, c.page = row.page, c.source = row.source
        MERGE (d)-[:HAS_CHUNK]->(c)
        """
        try:
            with self._session() as session:
                session.run(delete_query, app_scope=APP_SCOPE).consume()
                session.run(insert_query, rows=rows, app_scope=APP_SCOPE).consume()
        except Exception:
            logger.exception("Neo4j chunk synchronization failed")

    def search(self, question: str, k: int) -> list[Document]:
        if self._driver is None:
            return []

        terms = self._keywords(question)
        if not terms:
            return []

        query = """
        MATCH (c:DeveloperChunk {app_scope: $app_scope})
        WITH c, reduce(score = 0, term IN $terms |
            score + CASE WHEN toLower(c.text) CONTAINS term THEN 1 ELSE 0 END
        ) AS hits
        WHERE hits > 0
        RETURN c.text AS text, c.source AS source, c.page AS page, hits
        ORDER BY hits DESC
        LIMIT $k
        """
        try:
            with self._session() as session:
                records = session.run(query, terms=terms, k=k, app_scope=APP_SCOPE)
                return [
                    Document(
                        page_content=record["text"],
                        metadata={
                            "source": record["source"],
                            "page": record["page"],
                            "retriever": "neo4j",
                            "graph_hits": record["hits"],
                        },
                    )
                    for record in records
                ]
        except Exception:
            logger.exception("Neo4j retrieval failed; continuing with vector results")
            return []

    def _session(self):
        database = self.settings.neo4j_database.strip() or None
        return self._driver.session(database=database)

    @staticmethod
    def _keywords(text: str) -> list[str]:
        tokens = re.findall(r"[A-Za-z0-9_./:-]{3,}", text.lower())
        stop = {
            "what", "when", "where", "which", "with", "from", "this", "that",
            "does", "have", "about", "your", "into", "using", "should",
        }
        return list(dict.fromkeys(token for token in tokens if token not in stop))[:10]

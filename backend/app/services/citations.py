from __future__ import annotations

import re
from pathlib import Path

from backend.app.schemas import SourceItem
from backend.app.services.retriever import RetrievedDocument


CITATION_PATTERN = re.compile(r"\[S(\d+)\]")


class CitationService:
    def build_context(
        self, retrieved: list[RetrievedDocument]
    ) -> tuple[str, list[SourceItem]]:
        blocks: list[str] = []
        sources: list[SourceItem] = []

        for index, item in enumerate(retrieved, start=1):
            source_id = f"S{index}"
            doc = item.document
            source = str(doc.metadata.get("source", "unknown"))
            page = doc.metadata.get("page")
            label = Path(source).name
            location = f"{label}, page {page}" if page else label

            blocks.append(f"[{source_id}] Source: {location}\n{doc.page_content}")
            sources.append(
                SourceItem(
                    id=source_id,
                    source=source,
                    page=page if isinstance(page, int) else None,
                    score=round(item.score, 6),
                    preview=" ".join(doc.page_content.split())[:260],
                )
            )

        return "\n\n---\n\n".join(blocks), sources

    def sanitize_and_validate(self, answer: str, sources: list[SourceItem]) -> tuple[str, bool]:
        valid_numbers = {int(source.id[1:]) for source in sources}
        cited_numbers = {int(value) for value in CITATION_PATTERN.findall(answer)}
        invalid = cited_numbers - valid_numbers

        if invalid:
            answer = CITATION_PATTERN.sub(
                lambda match: match.group(0)
                if int(match.group(1)) in valid_numbers
                else "",
                answer,
            )

        has_valid_citation = bool(cited_numbers & valid_numbers)
        return answer.strip(), has_valid_citation and not invalid

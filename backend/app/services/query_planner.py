from __future__ import annotations

import logging
from pydantic import BaseModel, Field

from backend.app.services.memory import Turn

logger = logging.getLogger(__name__)


class _QueryPlan(BaseModel):
    standalone_question: str
    retrieval_queries: list[str] = Field(min_length=1, max_length=5)


class QueryPlanner:
    def __init__(self, llm, enable_rewrite: bool, query_count: int):
        self.llm = llm
        self.enable_rewrite = enable_rewrite
        self.query_count = query_count
        self._planner = llm.with_structured_output(_QueryPlan)

    def plan(self, question: str, history: list[Turn]) -> _QueryPlan:
        if not self.enable_rewrite and self.query_count == 1:
            return _QueryPlan(standalone_question=question, retrieval_queries=[question])

        history_text = "\n".join(
            f"User: {turn.user}\nAssistant: {turn.assistant}" for turn in history[-4:]
        ) or "No previous conversation."

        try:
            plan = self._planner.invoke(
                [
                    (
                        "system",
                        "Rewrite follow-up questions into a standalone developer-documentation question. "
                        f"Also produce up to {self.query_count} concise retrieval queries that preserve "
                        "important exact tokens such as API names, headers, endpoints and error codes. "
                        "Do not answer the question.",
                    ),
                    (
                        "human",
                        f"Conversation:\n{history_text}\n\nCurrent question:\n{question}",
                    ),
                ]
            )
            queries = self._dedupe([plan.standalone_question, *plan.retrieval_queries])
            return _QueryPlan(
                standalone_question=plan.standalone_question.strip() or question,
                retrieval_queries=queries[: self.query_count],
            )
        except Exception:
            logger.exception("Query planning failed; falling back to the original question")
            return _QueryPlan(standalone_question=question, retrieval_queries=[question])

    @staticmethod
    def _dedupe(items: list[str]) -> list[str]:
        output: list[str] = []
        seen: set[str] = set()
        for item in items:
            clean = item.strip()
            key = clean.lower()
            if clean and key not in seen:
                output.append(clean)
                seen.add(key)
        return output or [items[0]]

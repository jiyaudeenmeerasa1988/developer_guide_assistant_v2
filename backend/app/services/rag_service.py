from __future__ import annotations

import logging

from backend.app.config import Settings
from backend.app.core.errors import GuardrailRejectedError
from backend.app.guardrails.base import Guardrail
from backend.app.schemas import QueryResponse
from backend.app.services.citations import CitationService
from backend.app.services.intent_router import IntentRouter
from backend.app.services.memory import ConversationMemory
from backend.app.services.query_planner import QueryPlanner
from backend.app.services.retriever import RetrievalService

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(
        self,
        settings: Settings,
        llm,
        guardrail: Guardrail,
        memory: ConversationMemory,
        query_planner: QueryPlanner,
        retriever: RetrievalService,
        citations: CitationService,
        intent_router: IntentRouter,
    ):
        self.settings = settings
        self.llm = llm
        self.guardrail = guardrail
        self.memory = memory
        self.query_planner = query_planner
        self.retriever = retriever
        self.citations = citations
        self.intent_router = intent_router

    def answer(self, question: str, session_id: str) -> QueryResponse:
        input_check = self.guardrail.check(question)
        if not input_check.allowed:
            raise GuardrailRejectedError(input_check.reason or "Input rejected by guardrail")

        history = self.memory.get(session_id)

        intent = self.intent_router.route(question)
        if intent.direct_answer:
            answer = intent.direct_answer
            self.memory.add(session_id, question, answer)
            return QueryResponse(
                answer=answer,
                sources=[],
                session_id=session_id,
                rewritten_question=question,
                retrieval_queries=[],
                guardrail_mode=self.settings.guardrail_mode,
                citation_valid=True,
            )

        plan = self.query_planner.plan(question, history)
        retrieved = self.retriever.retrieve(plan.retrieval_queries)
        context, sources = self.citations.build_context(retrieved)

        if not context:
            return self._no_answer(session_id, question, plan.standalone_question, plan.retrieval_queries)

        answer = self._generate_answer(
            question=plan.standalone_question,
            context=context,
            history=history,
        )

        if answer.strip() == "INSUFFICIENT_CONTEXT":
            answer = self.settings.no_answer_message
            sources = []
            citation_valid = True
        else:
            answer, citation_valid = self.citations.sanitize_and_validate(answer, sources)

        if self.settings.guardrail_apply_to_output:
            output_check = self.guardrail.check(answer)
            if not output_check.allowed:
                raise GuardrailRejectedError(
                    output_check.reason or "Generated output rejected by guardrail"
                )

        self.memory.add(session_id, question, answer)
        return QueryResponse(
            answer=answer,
            sources=sources,
            session_id=session_id,
            rewritten_question=plan.standalone_question,
            retrieval_queries=plan.retrieval_queries,
            guardrail_mode=self.settings.guardrail_mode,
            citation_valid=citation_valid,
        )

    def _generate_answer(self, question: str, context: str, history) -> str:
        history_text = "\n".join(
            f"User: {turn.user}\nAssistant: {turn.assistant}" for turn in history[-3:]
        ) or "No previous conversation."

        response = self.llm.invoke(
            [
                (
                    "system",
                    "You are a developer-documentation assistant. Answer strictly from the supplied "
                    "documentation context. Do not use outside knowledge. Every factual claim taken "
                    "from the context must include an inline citation such as [S1] or [S2]. "
                    "Code examples must come from the context; never invent code. If the context does "
                    "not contain enough information, respond with exactly INSUFFICIENT_CONTEXT. "
                    "Answer in the same language as the user's question unless code/API tokens "
                    "require English.",
                ),
                (
                    "human",
                    f"Conversation history:\n{history_text}\n\n"
                    f"Documentation context:\n{context}\n\n"
                    f"Question:\n{question}",
                ),
            ]
        )
        content = response.content
        return content if isinstance(content, str) else str(content)

    def _no_answer(
        self, session_id: str, original_question: str, rewritten: str, queries: list[str]
    ) -> QueryResponse:
        answer = self.settings.no_answer_message
        self.memory.add(session_id, original_question, answer)
        return QueryResponse(
            answer=answer,
            sources=[],
            session_id=session_id,
            rewritten_question=rewritten,
            retrieval_queries=queries,
            guardrail_mode=self.settings.guardrail_mode,
            citation_valid=True,
        )

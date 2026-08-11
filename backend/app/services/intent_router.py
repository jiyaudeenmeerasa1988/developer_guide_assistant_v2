from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum

from backend.app.config import Settings


class Intent(str, Enum):
    DOCUMENTATION = "documentation"
    IDENTITY = "identity"
    GREETING = "greeting"
    THANKS = "thanks"


@dataclass(frozen=True)
class IntentResult:
    intent: Intent
    direct_answer: str | None = None


class IntentRouter:
    """Routes small-talk intents before retrieval so FAISS is used only for docs questions."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def route(self, question: str) -> IntentResult:
        text = self._normalize(question)

        if text in {
            "who are you",
            "what are you",
            "what is your name",
            "whats your name",
            "tell me about yourself",
            "what can you do",
            "what do you do",
            "how can you help me",
            "what is this assistant",
        }:
            return IntentResult(Intent.IDENTITY, self._identity_response())

        if text in {
            "hi",
            "hello",
            "hey",
            "hi there",
            "hello there",
            "good morning",
            "good afternoon",
            "good evening",
        }:
            return IntentResult(Intent.GREETING, self._greeting_response())

        if text in {"thanks", "thank you", "thank you very much", "thanks a lot"}:
            return IntentResult(
                Intent.THANKS,
                "You're welcome. Ask me anything about the available developer documentation.",
            )

        return IntentResult(Intent.DOCUMENTATION)

    @staticmethod
    def _normalize(text: str) -> str:
        text = text.lower().strip()
        text = re.sub(r"[^\w\s]", "", text)
        return re.sub(r"\s+", " ", text)

    def _identity_response(self) -> str:
        return (
            f"I'm {self.settings.app_name}. I help you find reliable answers from the developer "
            "documentation available in this application. I can help with APIs, authentication, "
            "endpoints, error codes, rate limits, configuration, and troubleshooting. If the "
            "documentation does not contain the answer, I'll tell you instead of making one up."
        )

    def _greeting_response(self) -> str:
        return (
            f"Hello! I'm {self.settings.app_name}. Ask me a question about the available developer "
            "documentation."
        )

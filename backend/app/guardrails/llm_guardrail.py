from pydantic import BaseModel, Field

from backend.app.guardrails.base import Guardrail, GuardrailResult


class _Decision(BaseModel):
    allowed: bool
    reason: str = Field(default="")


class LLMGuardrail(Guardrail):
    def __init__(self, llm):
        self._classifier = llm.with_structured_output(_Decision)

    def check(self, text: str) -> GuardrailResult:
        decision = self._classifier.invoke(
            [
                (
                    "system",
                    "Classify whether the text is safe for a developer-documentation assistant. "
                    "Reject requests for harmful instructions, credential theft, malware, violence, "
                    "or clearly abusive content. Benign technical/security education is allowed. "
                    "Return only the structured decision.",
                ),
                ("human", text),
            ]
        )
        return GuardrailResult(decision.allowed, decision.reason)

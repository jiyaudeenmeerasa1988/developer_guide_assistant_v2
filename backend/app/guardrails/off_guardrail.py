from backend.app.guardrails.base import Guardrail, GuardrailResult


class OffGuardrail(Guardrail):
    def check(self, text: str) -> GuardrailResult:
        return GuardrailResult(allowed=True)

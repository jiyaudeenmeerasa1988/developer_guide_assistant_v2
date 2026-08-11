from backend.app.guardrails.base import Guardrail, GuardrailResult


class KeywordGuardrail(Guardrail):
    def __init__(self, blocked_terms: list[str]):
        self.blocked_terms = [term.lower() for term in blocked_terms if term]

    def check(self, text: str) -> GuardrailResult:
        lowered = text.lower()
        match = next((term for term in self.blocked_terms if term in lowered), None)
        if match:
            return GuardrailResult(False, f"Blocked keyword detected: {match}")
        return GuardrailResult(True)

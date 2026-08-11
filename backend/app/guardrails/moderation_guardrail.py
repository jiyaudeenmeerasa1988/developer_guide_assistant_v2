from openai import OpenAI

from backend.app.guardrails.base import Guardrail, GuardrailResult


class OpenAIModerationGuardrail(Guardrail):
    def __init__(self, api_key: str, model: str):
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def check(self, text: str) -> GuardrailResult:
        response = self.client.moderations.create(model=self.model, input=text)
        result = response.results[0]
        if result.flagged:
            return GuardrailResult(False, "OpenAI moderation flagged the content")
        return GuardrailResult(True)

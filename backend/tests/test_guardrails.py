from backend.app.guardrails.keyword_guardrail import KeywordGuardrail
from backend.app.guardrails.off_guardrail import OffGuardrail


def test_keyword_guardrail_blocks_configured_term():
    guard = KeywordGuardrail(["steal-password"])
    assert guard.check("please steal-password now").allowed is False


def test_keyword_guardrail_allows_normal_question():
    guard = KeywordGuardrail(["steal-password"])
    assert guard.check("What is the API rate limit?").allowed is True


def test_off_guardrail_always_allows():
    assert OffGuardrail().check("anything").allowed is True

from types import SimpleNamespace

from backend.app.services.intent_router import Intent, IntentRouter


def _router():
    return IntentRouter(SimpleNamespace(app_name="Developer Documentation Assistant"))


def test_identity_question_bypasses_documentation():
    result = _router().route("Who are you?")
    assert result.intent == Intent.IDENTITY
    assert result.direct_answer
    assert "Developer Documentation Assistant" in result.direct_answer


def test_greeting_bypasses_documentation():
    result = _router().route("Hello")
    assert result.intent == Intent.GREETING
    assert result.direct_answer


def test_documentation_question_routes_to_rag():
    result = _router().route("What authentication header should I use?")
    assert result.intent == Intent.DOCUMENTATION
    assert result.direct_answer is None

from backend.app.services.memory import ConversationMemory


def test_memory_is_bounded():
    memory = ConversationMemory(max_turns=2)
    memory.add("s", "q1", "a1")
    memory.add("s", "q2", "a2")
    memory.add("s", "q3", "a3")
    turns = memory.get("s")
    assert [t.user for t in turns] == ["q2", "q3"]


def test_memory_clear():
    memory = ConversationMemory(max_turns=2)
    memory.add("s", "q", "a")
    memory.clear("s")
    assert memory.get("s") == []

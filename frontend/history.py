from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, MutableMapping


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _new_conversation() -> dict[str, Any]:
    now = _now_iso()
    return {
        "session_id": uuid.uuid4().hex,
        "title": "New conversation",
        "messages": [],
        "created_at": now,
        "updated_at": now,
    }


def initialize_history(state: MutableMapping[str, Any]) -> None:
    if "conversations" not in state:
        conversation = _new_conversation()
        state["conversations"] = {conversation["session_id"]: conversation}
        state["active_conversation_id"] = conversation["session_id"]
        return

    if not state.get("active_conversation_id"):
        conversations = state.get("conversations", {})
        if conversations:
            state["active_conversation_id"] = next(iter(conversations))
        else:
            conversation = _new_conversation()
            state["conversations"] = {conversation["session_id"]: conversation}
            state["active_conversation_id"] = conversation["session_id"]


def get_active_conversation(state: MutableMapping[str, Any]) -> dict[str, Any]:
    initialize_history(state)
    active_id = state["active_conversation_id"]
    return state["conversations"][active_id]


def start_new_conversation(state: MutableMapping[str, Any]) -> dict[str, Any]:
    conversation = _new_conversation()
    state["conversations"][conversation["session_id"]] = conversation
    state["active_conversation_id"] = conversation["session_id"]
    return conversation


def switch_conversation(state: MutableMapping[str, Any], session_id: str) -> None:
    if session_id in state.get("conversations", {}):
        state["active_conversation_id"] = session_id


def add_message(
    state: MutableMapping[str, Any],
    role: str,
    content: str,
    *,
    sources: list[dict] | None = None,
    title_length: int = 42,
) -> None:
    conversation = get_active_conversation(state)
    conversation["messages"].append(
        {
            "role": role,
            "content": content,
            "sources": sources or [],
        }
    )
    conversation["updated_at"] = _now_iso()

    if role == "user" and conversation["title"] == "New conversation":
        conversation["title"] = make_title(content, title_length)


def make_title(text: str, max_length: int = 42) -> str:
    clean = " ".join(text.strip().split())
    if not clean:
        return "New conversation"
    if len(clean) <= max_length:
        return clean
    return clean[: max(1, max_length - 1)].rstrip() + "…"


def recent_conversations(
    state: MutableMapping[str, Any],
    limit: int = 20,
) -> list[dict[str, Any]]:
    conversations = list(state.get("conversations", {}).values())
    conversations.sort(key=lambda item: item.get("updated_at", ""), reverse=True)
    return conversations[: max(1, limit)]


def clear_all_conversations(state: MutableMapping[str, Any]) -> list[str]:
    existing_ids = list(state.get("conversations", {}).keys())
    conversation = _new_conversation()
    state["conversations"] = {conversation["session_id"]: conversation}
    state["active_conversation_id"] = conversation["session_id"]
    return existing_ids


def remove_empty_inactive_conversations(state: MutableMapping[str, Any]) -> None:
    active_id = state.get("active_conversation_id")
    conversations = state.get("conversations", {})
    empty_ids = [
        session_id
        for session_id, conversation in conversations.items()
        if session_id != active_id and not conversation.get("messages")
    ]
    for session_id in empty_ids:
        conversations.pop(session_id, None)

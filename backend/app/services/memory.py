from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from threading import RLock


@dataclass(frozen=True)
class Turn:
    user: str
    assistant: str


class ConversationMemory:
    """Simple in-process memory. Replace with Redis for multi-instance deployment."""

    def __init__(self, max_turns: int):
        self.max_turns = max_turns
        self._sessions: dict[str, list[Turn]] = defaultdict(list)
        self._lock = RLock()

    def get(self, session_id: str) -> list[Turn]:
        with self._lock:
            return list(self._sessions.get(session_id, []))

    def add(self, session_id: str, user: str, assistant: str) -> None:
        with self._lock:
            turns = self._sessions[session_id]
            turns.append(Turn(user=user, assistant=assistant))
            if len(turns) > self.max_turns:
                del turns[:-self.max_turns]

    def clear(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)

from __future__ import annotations

from threading import RLock

from voice_booking.state import ConversationState


class InMemoryConversationStore:
    def __init__(self) -> None:
        self._states: dict[str, ConversationState] = {}
        self._lock = RLock()

    def get(self, session_id: str) -> ConversationState:
        with self._lock:
            return self._states.setdefault(session_id, ConversationState(session_id=session_id))

    def reset(self, session_id: str | None = None) -> None:
        with self._lock:
            if session_id is None:
                self._states.clear()
            else:
                self._states.pop(session_id, None)

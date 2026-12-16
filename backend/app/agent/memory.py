from collections import defaultdict
from time import monotonic
from app.core.config import settings


class SessionMemory:
    """Process-local conversation context. Intentionally ephemeral and bounded."""
    def __init__(self, max_messages: int = 20, ttl_seconds: int = settings.context_ttl_seconds):
        self._items: dict[str, list[dict[str, str]]] = defaultdict(list)
        self.max_messages = max_messages
        self.ttl_seconds = ttl_seconds
        self._updated: dict[str, float] = {}

    def get(self, session_id: str) -> list[dict[str, str]]:
        if monotonic() - self._updated.get(session_id, 0) > self.ttl_seconds:
            self.clear(session_id)
        return list(self._items.get(session_id, []))

    def append(self, session_id: str, role: str, content: str) -> None:
        self._items[session_id].append({"role": role, "content": content})
        self._items[session_id] = self._items[session_id][-self.max_messages:]
        self._updated[session_id] = monotonic()

    def clear(self, session_id: str) -> None:
        self._items.pop(session_id, None)
        self._updated.pop(session_id, None)


memory = SessionMemory()


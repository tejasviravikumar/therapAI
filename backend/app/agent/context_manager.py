from collections import defaultdict, deque
from time import monotonic
from app.core.config import settings


class ContextManager:
    """Bounded process-local context with inactivity expiry; keys must be user-scoped."""
    def __init__(self, ttl_seconds: int = settings.context_ttl_seconds, max_turns: int = 10):
        self.ttl = ttl_seconds
        self.max_turns = max_turns
        self._turns = defaultdict(lambda: deque(maxlen=max_turns))
        self._updated = {}

    def get(self, key: str):
        if monotonic() - self._updated.get(key, 0) > self.ttl:
            self.clear(key)
        return list(self._turns.get(key, ()))

    def append(self, key: str, item: dict):
        self._turns[key].append(item)
        self._updated[key] = monotonic()

    def create(self, key: str):
        self._turns[key]
        self._updated[key] = monotonic()

    def clear(self, key: str):
        self._turns.pop(key, None)
        self._updated.pop(key, None)

    def contains(self, key: str) -> bool:
        self.get(key)
        return key in self._turns


context = ContextManager()

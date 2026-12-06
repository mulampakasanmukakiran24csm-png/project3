"""Thread-safe in-memory sliding-window rate limiter (per process)."""

import threading
import time
from collections import defaultdict, deque

_MAX_TRACKED_KEYS = 10_000


class RateLimiter:
    """Allow at most ``limit`` calls per ``window`` seconds for each key."""

    def __init__(self, limit: int, window: float) -> None:
        if limit < 1 or window <= 0:
            raise ValueError("limit must be >= 1 and window must be > 0.")
        self.limit = limit
        self.window = window
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        """Record a call for ``key``; return False if it exceeds the limit."""
        now = time.monotonic()
        with self._lock:
            hits = self._hits[key]
            while hits and now - hits[0] > self.window:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            if len(self._hits) > _MAX_TRACKED_KEYS:
                self._prune(now)
            return True

    def _prune(self, now: float) -> None:
        """Drop keys with no recent activity so memory cannot grow unbounded."""
        stale = [k for k, q in self._hits.items() if not q or now - q[-1] > self.window]
        for key in stale:
            del self._hits[key]

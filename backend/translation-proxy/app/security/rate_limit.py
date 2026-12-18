"""In-memory sliding-window rate limiter for stateless Cloud Run instances."""

from __future__ import annotations

import time
from collections import deque
from threading import Lock
from typing import Callable

from app.errors import RateLimitExceededError


class SlidingWindowRateLimiter:
    """Thread-safe per-client sliding-window rate limiter storing only timestamps."""

    def __init__(
        self,
        max_requests: int = 60,
        window_seconds: int = 60,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._clock = clock or time.monotonic
        self._buckets: dict[str, deque[float]] = {}
        self._lock = Lock()

    def check(self, client_key: str) -> None:
        now = self._clock()
        cutoff = now - self._window_seconds
        with self._lock:
            bucket = self._buckets.setdefault(client_key, deque())
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self._max_requests:
                raise RateLimitExceededError()
            bucket.append(now)

    def remaining(self, client_key: str) -> int:
        now = self._clock()
        cutoff = now - self._window_seconds
        with self._lock:
            bucket = self._buckets.get(client_key)
            if not bucket:
                return self._max_requests
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            return max(0, self._max_requests - len(bucket))

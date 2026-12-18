"""Content-free Idempotency-Key tracker per ADR-004 and ADR-005."""

from __future__ import annotations

import hashlib
import time
from threading import Lock
from typing import Callable


class IdempotencyGuard:
    """Tracks recently seen Idempotency-Key hashes without storing message payloads."""

    def __init__(
        self,
        ttl_seconds: int = 300,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._ttl_seconds = ttl_seconds
        self._clock = clock or time.monotonic
        self._seen: dict[str, float] = {}
        self._lock = Lock()

    @staticmethod
    def _hash_key(raw_key: str) -> str:
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    def record_or_check(self, idempotency_key: str | None) -> bool:
        """Return True if key was already seen within TTL, else record and return False."""
        if not idempotency_key:
            return False
        now = self._clock()
        digest = self._hash_key(idempotency_key)
        with self._lock:
            expired = [k for k, exp in self._seen.items() if exp <= now]
            for k in expired:
                del self._seen[k]
            if digest in self._seen:
                return True
            self._seen[digest] = now + self._ttl_seconds
            return False

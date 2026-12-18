"""Unit tests for bearer auth, sliding-window rate limiter, and idempotency guard."""

from __future__ import annotations

import pytest

from app.errors import RateLimitExceededError, UnauthorizedError
from app.security.auth import verify_client_token
from app.security.idempotency import IdempotencyGuard
from app.security.rate_limit import SlidingWindowRateLimiter


def test_verify_client_token_accepts_matching_bearer() -> None:
    verify_client_token("secret-token", "Bearer secret-token")


def test_verify_client_token_rejects_missing_or_wrong_token() -> None:
    with pytest.raises(UnauthorizedError):
        verify_client_token("secret-token", None)
    with pytest.raises(UnauthorizedError):
        verify_client_token("secret-token", "Bearer wrong-token")


def test_rate_limiter_enforces_window_and_recovers() -> None:
    now = [100.0]
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=10, clock=lambda: now[0])

    limiter.check("client-a")
    limiter.check("client-a")
    assert limiter.remaining("client-a") == 0

    with pytest.raises(RateLimitExceededError):
        limiter.check("client-a")

    now[0] += 11.0
    limiter.check("client-a")
    assert limiter.remaining("client-a") == 1


def test_idempotency_guard_detects_duplicates_and_expires() -> None:
    now = [50.0]
    guard = IdempotencyGuard(ttl_seconds=30, clock=lambda: now[0])

    assert guard.record_or_check("req-key-1") is False
    assert guard.record_or_check("req-key-1") is True

    now[0] += 31.0
    assert guard.record_or_check("req-key-1") is False

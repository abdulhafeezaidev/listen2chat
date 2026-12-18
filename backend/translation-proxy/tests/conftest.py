"""Shared pytest fixtures for FastAPI TestClient and isolated Settings."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture()
def test_settings() -> Settings:
    return Settings(
        service_name="listen2chat-test-proxy",
        environment="test",
        translation_provider="mock",
        speech_provider="mock",
        client_auth_token="test-client-secret",
        max_chars=4000,
        rate_limit_requests=10,
        rate_limit_window_seconds=60,
        idempotency_ttl_seconds=120,
        max_retries=1,
    )


@pytest.fixture()
def client(test_settings: Settings) -> TestClient:
    app = create_app(settings=test_settings)
    return TestClient(app)


@pytest.fixture()
def auth_headers() -> dict[str, str]:
    return {"Authorization": "Bearer test-client-secret"}

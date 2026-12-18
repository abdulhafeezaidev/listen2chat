"""End-to-end API contract tests for health, translate, and speech endpoints."""

from __future__ import annotations

import base64
import pytest
from fastapi.testclient import TestClient


@pytest.mark.contract
def test_health_and_readiness_endpoints(client: TestClient) -> None:
    assert client.get("/healthz").json() == {"status": "ok"}
    ready = client.get("/readyz")
    assert ready.status_code == 200
    body = ready.json()
    assert body["status"] == "ready"
    assert body["persistence"] == "none"


@pytest.mark.contract
def test_translate_endpoint_enforces_consent_and_returns_headers(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    denied = client.post(
        "/v1/translate",
        json={"text": "Hello", "consentConfirmed": False},
        headers=auth_headers,
    )
    assert denied.status_code == 403
    assert denied.json()["errorCategory"] == "CONSENT_REQUIRED"

    ok = client.post(
        "/v1/translate",
        json={"text": "Hello", "consentConfirmed": True},
        headers={**auth_headers, "Idempotency-Key": "idem-001"},
    )
    assert ok.status_code == 200
    assert ok.headers["Cache-Control"].startswith("no-store")
    assert "provider_translation;dur=" in ok.headers["Server-Timing"]
    assert ok.json()["translatedText"] == "سلام"
    assert ok.json()["provider"] == "mock-en-ur"


@pytest.mark.contract
def test_speech_endpoint_requires_explicit_cloud_tts_consent(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    denied = client.post(
        "/v1/speech/synthesize",
        json={"text": "سلام", "cloudTtsConsentConfirmed": False},
        headers=auth_headers,
    )
    assert denied.status_code == 403

    ok = client.post(
        "/v1/speech/synthesize",
        json={"text": "سلام", "voiceId": "ur-PK-UzmaNeural", "cloudTtsConsentConfirmed": True},
        headers=auth_headers,
    )
    assert ok.status_code == 200
    body = ok.json()
    raw_wav = base64.b64decode(body["audioBase64"])
    assert raw_wav.startswith(b"RIFF")
    assert body["voiceId"] == "ur-PK-UzmaNeural"

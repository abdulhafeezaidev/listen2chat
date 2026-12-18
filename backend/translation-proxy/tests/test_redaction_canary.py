"""ADR-008 canary-string redaction tests verifying zero message-content leakage."""

from __future__ import annotations

import logging
import pytest
from fastapi.testclient import TestClient

from app.observability.redacted_logger import RedactedLogger, sanitize_fields

CANARY = "L2C_CANARY_8472_PRIVATE_MSG"


@pytest.mark.privacy
def test_sanitize_fields_drops_disallowed_keys() -> None:
    raw = {
        "event": "translation_completed",
        "text": CANARY,
        "translatedText": f"اردو {CANARY}",
        "rawException": f"ValueError: {CANARY}",
        "status": "SUCCESS",
        "httpStatus": 200,
    }
    cleaned = sanitize_fields(raw)
    assert "text" not in cleaned
    assert "translatedText" not in cleaned
    assert "rawException" not in cleaned
    assert CANARY not in str(cleaned)
    assert cleaned["status"] == "SUCCESS"


@pytest.mark.privacy
def test_redacted_logger_never_emits_canary_to_logs(caplog: pytest.LogCaptureFixture) -> None:
    logger = RedactedLogger("listen2chat.canary.test")
    with caplog.at_level(logging.INFO, logger="listen2chat.canary.test"):
        logger.info(
            "translation_completed",
            correlationId="corr-123",
            status="SUCCESS",
            text=CANARY,
            translatedText=CANARY,
        )
    assert caplog.records
    for record in caplog.records:
        assert CANARY not in record.getMessage()


@pytest.mark.privacy
def test_translate_and_error_paths_never_leak_canary(
    client: TestClient,
    auth_headers: dict[str, str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.DEBUG):
        ok_resp = client.post(
            "/v1/translate",
            json={"text": f"Hello {CANARY}", "consentConfirmed": True},
            headers=auth_headers,
        )
        assert ok_resp.status_code == 200

        # Trigger validation error with canary inside oversized payload
        err_resp = client.post(
            "/v1/translate",
            json={"text": CANARY + ("x" * 4005), "consentConfirmed": True},
            headers=auth_headers,
        )
        assert err_resp.status_code == 400
        assert CANARY not in err_resp.text

    for record in caplog.records:
        assert CANARY not in record.getMessage()

"""ADR-008 allowlist-only structured logger that prevents message-content leaks."""

from __future__ import annotations

import json
import logging
from typing import Any, Mapping

ALLOWED_FIELDS: frozenset[str] = frozenset(
    {
        "event",
        "correlationId",
        "status",
        "httpStatus",
        "errorCategory",
        "providerCategory",
        "providerName",
        "charLengthBucket",
        "sourceLang",
        "targetLang",
        "voiceId",
        "backendProcessingMs",
        "providerTranslationMs",
        "speechSynthesisMs",
        "audioBytes",
        "idempotencyHit",
        "retryCount",
    }
)


def bucket_char_length(length: int) -> str:
    """Map exact character count to ADR-008 privacy-preserving bucket."""
    if length <= 50:
        return "0-50"
    if length <= 200:
        return "51-200"
    if length <= 1000:
        return "201-1000"
    return "1001-4000"


def sanitize_fields(fields: Mapping[str, Any]) -> dict[str, Any]:
    """Drop every key outside ALLOWED_FIELDS and strip unsafe complex objects."""
    sanitized: dict[str, Any] = {}
    for key, value in fields.items():
        if key not in ALLOWED_FIELDS:
            continue
        if isinstance(value, (int, float, bool)) or value is None:
            sanitized[key] = value
        elif isinstance(value, str):
            # Cap string length defensively so arbitrary payloads can never sneak in
            sanitized[key] = value[:64]
    return sanitized


class RedactedLogger:
    """Wrapper around stdlib logging enforcing ADR-008 allowlist serialization."""

    def __init__(self, name: str = "listen2chat.proxy") -> None:
        self._logger = logging.getLogger(name)

    def emit(self, level: int, event: str, **fields: Any) -> dict[str, Any]:
        payload = sanitize_fields({"event": event, **fields})
        self._logger.log(level, json.dumps(payload, sort_keys=True, separators=(",", ":")))
        return payload

    def info(self, event: str, **fields: Any) -> dict[str, Any]:
        return self.emit(logging.INFO, event, **fields)

    def warning(self, event: str, **fields: Any) -> dict[str, Any]:
        return self.emit(logging.WARNING, event, **fields)

    def error(self, event: str, **fields: Any) -> dict[str, Any]:
        return self.emit(logging.ERROR, event, **fields)

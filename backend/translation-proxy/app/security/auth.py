"""Constant-time bearer token verification for mobile client requests."""

from __future__ import annotations

import hmac
from app.errors import UnauthorizedError


def verify_client_token(expected_token: str, authorization_header: str | None) -> None:
    """Validate Authorization: Bearer <token> if a client token is configured."""
    if not expected_token:
        return
    if not authorization_header or not authorization_header.startswith("Bearer "):
        raise UnauthorizedError()
    provided = authorization_header[len("Bearer ") :].strip()
    if not hmac.compare_digest(provided, expected_token):
        raise UnauthorizedError()

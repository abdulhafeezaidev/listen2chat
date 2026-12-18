"""Unit tests for message validation and malformed surrogate rejection."""

from __future__ import annotations

import pytest

from app.errors import ValidationError
from app.validation import validate_message_text


def test_accepts_valid_trimmed_message() -> None:
    assert validate_message_text("  See you at 5 PM!  ") == "See you at 5 PM!"


def test_rejects_empty_and_whitespace_only() -> None:
    with pytest.raises(ValidationError) as exc_info:
        validate_message_text("   \n\t  ")
    assert exc_info.value.error_category == "EMPTY_MESSAGE"


def test_rejects_over_limit_message() -> None:
    with pytest.raises(ValidationError) as exc_info:
        validate_message_text("a" * 4001, max_chars=4000)
    assert exc_info.value.error_category == "MESSAGE_TOO_LONG"


def test_rejects_unpaired_utf16_surrogate() -> None:
    with pytest.raises(ValidationError) as exc_info:
        validate_message_text("Hello \ud800 world")
    assert exc_info.value.error_category == "MALFORMED_UNICODE"

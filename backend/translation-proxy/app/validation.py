"""Input validation and surrogate safety checks per G3 Spike 4 & ADR-004."""

from __future__ import annotations

from app.errors import ValidationError


def validate_message_text(text: str, max_chars: int = 4000) -> str:
    """Validate chat message text without echoing content into error messages."""
    if not isinstance(text, str):
        raise ValidationError("TEXT_TYPE_INVALID", "Message text must be a string.")

    # Reject unpaired UTF-16 surrogates (U+D800..U+DFFF)
    for ch in text:
        code = ord(ch)
        if 0xD800 <= code <= 0xDFFF:
            raise ValidationError(
                "MALFORMED_UNICODE",
                "Message text contains invalid Unicode surrogate code points.",
            )

    cleaned = text.strip()
    if not cleaned:
        raise ValidationError("EMPTY_MESSAGE", "Message text must not be empty.")

    if len(cleaned) > max_chars:
        raise ValidationError(
            "MESSAGE_TOO_LONG",
            f"Message exceeds maximum allowed length of {max_chars} characters.",
        )

    return cleaned

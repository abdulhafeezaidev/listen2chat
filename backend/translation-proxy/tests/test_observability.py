"""Unit tests for ADR-008 char-length bucketing and Server-Timing formatting."""

from __future__ import annotations

from app.observability.redacted_logger import bucket_char_length
from app.observability.timing import StageTimer, build_server_timing_header


def test_char_length_buckets_match_adr008() -> None:
    assert bucket_char_length(12) == "0-50"
    assert bucket_char_length(50) == "0-50"
    assert bucket_char_length(51) == "51-200"
    assert bucket_char_length(250) == "201-1000"
    assert bucket_char_length(3500) == "1001-4000"


def test_server_timing_header_format() -> None:
    header = build_server_timing_header({"backend": 1.25, "provider_translation": 142.5})
    assert header == "backend;dur=1.25, provider_translation;dur=142.50"


def test_stage_timer_measures_non_negative_duration() -> None:
    with StageTimer() as timer:
        _ = sum(range(100))
    assert timer.elapsed_ms >= 0.0

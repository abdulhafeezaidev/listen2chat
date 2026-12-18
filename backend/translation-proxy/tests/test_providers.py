"""Unit tests for provider registry and single jittered retry executor."""

from __future__ import annotations

import pytest

from app.config import Settings
from app.errors import UpstreamProviderError
from app.providers.mock_translation import MockTranslationProvider
from app.providers.registry import (
    create_speech_provider,
    create_translation_provider,
    execute_with_jittered_retry,
)
from app.providers.speech_providers import MockSpeechProvider


def test_registry_defaults_to_mock_providers() -> None:
    settings = Settings(translation_provider="mock", speech_provider="mock")
    assert isinstance(create_translation_provider(settings), MockTranslationProvider)
    assert isinstance(create_speech_provider(settings), MockSpeechProvider)


def test_jittered_retry_succeeds_after_single_transient_failure() -> None:
    calls = {"count": 0}

    def flaky_call() -> str:
        calls["count"] += 1
        if calls["count"] == 1:
            raise UpstreamProviderError(retryable=True)
        return "recovered"

    result, retries = execute_with_jittered_retry(flaky_call, max_retries=1, sleep_fn=lambda _: None)
    assert result == "recovered"
    assert retries == 1


def test_jittered_retry_does_not_retry_non_retryable_error() -> None:
    calls = {"count": 0}

    def fatal_call() -> str:
        calls["count"] += 1
        raise UpstreamProviderError(error_category="UPSTREAM_REJECTED", retryable=False)

    with pytest.raises(UpstreamProviderError):
        execute_with_jittered_retry(fatal_call, max_retries=2, sleep_fn=lambda _: None)
    assert calls["count"] == 1

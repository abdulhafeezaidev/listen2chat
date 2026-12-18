"""Provider factory and single jittered retry executor per G3 Spike 4 & ADR-006."""

from __future__ import annotations

import random
import time
from typing import Callable, TypeVar

from app.config import Settings
from app.errors import UpstreamProviderError
from app.providers.azure_translation import AzureTranslationProvider
from app.providers.google_translation import GoogleNmtTranslationProvider
from app.providers.mock_translation import MockTranslationProvider
from app.providers.speech_base import SpeechProvider
from app.providers.speech_providers import AzureNeuralSpeechProvider, MockSpeechProvider
from app.providers.translation_base import TranslationProvider

T = TypeVar("T")


def execute_with_jittered_retry(
    fn: Callable[[], T],
    max_retries: int = 1,
    base_delay_seconds: float = 0.05,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> tuple[T, int]:
    """Execute an upstream provider call with at most `max_retries` jittered retries."""
    attempts = 0
    while True:
        try:
            return fn(), attempts
        except UpstreamProviderError as exc:
            if not exc.retryable or attempts >= max_retries:
                raise
            attempts += 1
            jitter = random.uniform(0.5, 1.5)
            sleep_fn(base_delay_seconds * attempts * jitter)


def create_translation_provider(settings: Settings) -> TranslationProvider:
    if settings.translation_provider == "google":
        return GoogleNmtTranslationProvider(
            project_id=settings.google_cloud_project,
            location=settings.google_cloud_location,
            access_token=settings.gcp_access_token,
            timeout_seconds=settings.provider_timeout_seconds,
        )
    if settings.translation_provider == "azure":
        return AzureTranslationProvider(
            subscription_key=settings.azure_translator_key,
            region=settings.azure_translator_region,
            timeout_seconds=settings.provider_timeout_seconds,
        )
    return MockTranslationProvider()


def create_speech_provider(settings: Settings) -> SpeechProvider:
    if settings.speech_provider == "azure":
        return AzureNeuralSpeechProvider(
            speech_key=settings.azure_speech_key,
            region=settings.azure_speech_region,
            timeout_seconds=settings.provider_timeout_seconds,
        )
    return MockSpeechProvider()

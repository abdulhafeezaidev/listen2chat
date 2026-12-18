"""SpeechProvider abstraction for explicitly disclosed Cloud Urdu TTS (ADR-001, ADR-007)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class SpeechResult:
    audio_bytes: bytes
    mime_type: str
    provider_name: str
    voice_id: str


class SpeechProvider(ABC):
    """Abstract base class for explicitly disclosed Cloud Urdu speech synthesis."""

    name: str = "base-speech"
    provider_category: str = "CLOUD_SPEECH"

    @abstractmethod
    def synthesize(
        self,
        text: str,
        language: str = "ur-PK",
        voice_id: str = "ur-PK-AsadNeural",
        speaking_rate: float = 1.0,
    ) -> SpeechResult:
        """Synthesize Urdu text to in-memory audio bytes with zero disk persistence."""

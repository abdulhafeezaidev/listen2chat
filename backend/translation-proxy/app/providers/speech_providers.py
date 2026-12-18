"""Mock and Azure AI Speech Neural (ur-PK) TTS provider implementations."""

from __future__ import annotations

import struct
from xml.sax.saxutils import escape

import httpx

from app.errors import UpstreamProviderError
from app.providers.speech_base import SpeechProvider, SpeechResult


def _build_silent_wav(duration_ms: int = 80, sample_rate: int = 16000) -> bytes:
    """Build a tiny valid in-memory PCM WAV buffer for deterministic testing."""
    num_samples = int(sample_rate * (duration_ms / 1000.0))
    data_size = num_samples * 2
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        36 + data_size,
        b"WAVE",
        b"fmt ",
        16,
        1,
        1,
        sample_rate,
        sample_rate * 2,
        2,
        16,
        b"data",
        data_size,
    )
    return header + (b"\x00\x00" * num_samples)


class MockSpeechProvider(SpeechProvider):
    """Offline deterministic Urdu TTS mock returning a valid in-memory WAV header."""

    name = "mock-ur-pk-tts"
    provider_category = "MOCK_SPEECH"

    def synthesize(
        self,
        text: str,
        language: str = "ur-PK",
        voice_id: str = "ur-PK-AsadNeural",
        speaking_rate: float = 1.0,
    ) -> SpeechResult:
        _ = (text, language, speaking_rate)
        return SpeechResult(
            audio_bytes=_build_silent_wav(),
            mime_type="audio/wav",
            provider_name=self.name,
            voice_id=voice_id,
        )


class AzureNeuralSpeechProvider(SpeechProvider):
    """Disclosed Azure AI Speech Neural adapter targeting ur-PK-AsadNeural / UzmaNeural."""

    name = "azure-speech-ur-pk"
    provider_category = "CLOUD_SPEECH_AZURE"

    def __init__(self, speech_key: str, region: str, timeout_seconds: float = 8.0) -> None:
        self._key = speech_key
        self._region = region
        self._timeout = timeout_seconds

    def synthesize(
        self,
        text: str,
        language: str = "ur-PK",
        voice_id: str = "ur-PK-AsadNeural",
        speaking_rate: float = 1.0,
    ) -> SpeechResult:
        if not self._key or not self._region:
            raise UpstreamProviderError(
                error_category="PROVIDER_MISCONFIGURED",
                safe_message="Azure Speech credentials are not configured.",
                status_code=503,
                retryable=False,
            )

        rate_pct = int(round((speaking_rate - 1.0) * 100))
        rate_str = f"{rate_pct:+d}%"
        ssml = (
            f"<speak version='1.0' xml:lang='{escape(language)}'>"
            f"<voice name='{escape(voice_id)}'>"
            f"<prosody rate='{rate_str}'>{escape(text)}</prosody>"
            f"</voice></speak>"
        )
        url = f"https://{self._region}.tts.speech.microsoft.com/cognitiveservices/v1"
        headers = {
            "Ocp-Apim-Subscription-Key": self._key,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-16khz-32kbitrate-mono-mp3",
            "User-Agent": "listen2chat-translation-proxy",
        }
        try:
            response = httpx.post(url, content=ssml.encode("utf-8"), headers=headers, timeout=self._timeout)
        except httpx.TimeoutException as exc:
            raise UpstreamProviderError(
                error_category="UPSTREAM_TIMEOUT",
                safe_message="Speech synthesis provider timed out.",
                status_code=504,
                retryable=True,
            ) from exc
        except httpx.HTTPError as exc:
            raise UpstreamProviderError(
                error_category="UPSTREAM_NETWORK_ERROR",
                safe_message="Speech synthesis provider network failure.",
                status_code=502,
                retryable=True,
            ) from exc

        if response.status_code >= 500 or response.status_code == 429:
            raise UpstreamProviderError(
                error_category="UPSTREAM_TRANSIENT",
                safe_message="Speech synthesis provider temporarily unavailable.",
                status_code=503,
                retryable=True,
            )
        if response.status_code >= 400:
            raise UpstreamProviderError(
                error_category="UPSTREAM_REJECTED",
                safe_message="Speech synthesis provider rejected the request.",
                status_code=502,
                retryable=False,
            )

        return SpeechResult(
            audio_bytes=response.content,
            mime_type="audio/mpeg",
            provider_name=self.name,
            voice_id=voice_id,
        )

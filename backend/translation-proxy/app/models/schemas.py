"""Pydantic request and response models for translation-proxy."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class TranslateRequest(BaseModel):
    text: str = Field(..., description="User-selected English chat message text")
    source_lang: Literal["en"] = Field(default="en", alias="sourceLang")
    target_lang: Literal["ur", "ur-PK"] = Field(default="ur-PK", alias="targetLang")
    consent_confirmed: bool = Field(
        ...,
        alias="consentConfirmed",
        description="Explicit per-message user consent confirmation flag",
    )

    model_config = {"populate_by_name": True}


class TranslateResponse(BaseModel):
    translated_text: str = Field(..., alias="translatedText")
    source_lang: str = Field(..., alias="sourceLang")
    target_lang: str = Field(..., alias="targetLang")
    provider: str
    disclosure_label: str = Field(
        default="Translated via Listen2Chat Cloud (English -> Urdu)",
        alias="disclosureLabel",
    )
    correlation_id: str = Field(..., alias="correlationId")

    model_config = {"populate_by_name": True}


class SpeechSynthesisRequest(BaseModel):
    text: str = Field(..., description="Urdu text to synthesize via disclosed Cloud TTS")
    language: Literal["ur-PK", "ur-IN"] = Field(default="ur-PK")
    voice_id: str = Field(default="ur-PK-AsadNeural", alias="voiceId")
    speaking_rate: float = Field(default=1.0, ge=0.5, le=2.0, alias="speakingRate")
    cloud_tts_consent_confirmed: bool = Field(
        ...,
        alias="cloudTtsConsentConfirmed",
        description="Explicit user consent for Cloud Urdu TTS per ADR-001 / ADR-007",
    )

    model_config = {"populate_by_name": True}


class SpeechSynthesisResponse(BaseModel):
    audio_base64: str = Field(..., alias="audioBase64")
    mime_type: str = Field(default="audio/wav", alias="mimeType")
    provider: str
    voice_id: str = Field(..., alias="voiceId")
    disclosure_label: str = Field(
        default="Synthesized via Disclosed Cloud Urdu TTS",
        alias="disclosureLabel",
    )
    correlation_id: str = Field(..., alias="correlationId")

    model_config = {"populate_by_name": True}


class ErrorResponse(BaseModel):
    error_category: str = Field(..., alias="errorCategory")
    message: str
    correlation_id: str = Field(..., alias="correlationId")

    model_config = {"populate_by_name": True}

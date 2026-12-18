"""Explicitly disclosed Cloud Urdu TTS synthesis endpoint (ADR-001, ADR-007)."""

from __future__ import annotations

import base64
import uuid
from fastapi import APIRouter, Header, Request, Response

from app.errors import ConsentRequiredError
from app.models.schemas import SpeechSynthesisRequest, SpeechSynthesisResponse
from app.observability.redacted_logger import bucket_char_length
from app.observability.timing import StageTimer, build_server_timing_header
from app.providers.registry import execute_with_jittered_retry
from app.security.auth import verify_client_token
from app.validation import validate_message_text

router = APIRouter(prefix="/v1", tags=["speech"])


@router.post("/speech/synthesize", response_model=SpeechSynthesisResponse)
def synthesize_speech(
    payload: SpeechSynthesisRequest,
    request: Request,
    response: Response,
    authorization: str | None = Header(default=None),
) -> SpeechSynthesisResponse:
    correlation_id = str(uuid.uuid4())
    request.state.correlation_id = correlation_id
    settings = request.app.state.settings
    logger = request.app.state.logger
    rate_limiter = request.app.state.rate_limiter
    speech_provider = request.app.state.speech_provider

    with StageTimer() as total_timer:
        verify_client_token(settings.client_auth_token, authorization)
        client_host = request.client.host if request.client else "unknown"
        rate_limiter.check(client_host)

        if not payload.cloud_tts_consent_confirmed:
            raise ConsentRequiredError(
                "Explicit cloud TTS consent is required before synthesizing Urdu audio remotely."
            )

        cleaned_text = validate_message_text(payload.text, max_chars=settings.max_chars)

        with StageTimer() as synthesis_timer:
            result, retry_count = execute_with_jittered_retry(
                lambda: speech_provider.synthesize(
                    cleaned_text,
                    language=payload.language,
                    voice_id=payload.voice_id,
                    speaking_rate=payload.speaking_rate,
                ),
                max_retries=settings.max_retries,
            )

    backend_overhead_ms = max(0.0, round(total_timer.elapsed_ms - synthesis_timer.elapsed_ms, 2))
    response.headers["Server-Timing"] = build_server_timing_header(
        {
            "backend": backend_overhead_ms,
            "speech_synthesis": synthesis_timer.elapsed_ms,
        }
    )
    response.headers["X-Correlation-Id"] = correlation_id
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    response.headers["Pragma"] = "no-cache"

    logger.info(
        "speech_synthesis_completed",
        correlationId=correlation_id,
        status="SUCCESS",
        httpStatus=200,
        providerCategory=speech_provider.provider_category,
        providerName=result.provider_name,
        voiceId=result.voice_id,
        charLengthBucket=bucket_char_length(len(cleaned_text)),
        backendProcessingMs=backend_overhead_ms,
        speechSynthesisMs=synthesis_timer.elapsed_ms,
        audioBytes=len(result.audio_bytes),
        retryCount=retry_count,
    )

    return SpeechSynthesisResponse(
        audioBase64=base64.b64encode(result.audio_bytes).decode("ascii"),
        mimeType=result.mime_type,
        provider=result.provider_name,
        voiceId=result.voice_id,
        correlationId=correlation_id,
    )

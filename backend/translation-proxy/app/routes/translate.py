"""Synchronous English-to-Urdu translation endpoint (ADR-002, ADR-004, ADR-005)."""

from __future__ import annotations

import uuid
from fastapi import APIRouter, Header, Request, Response

from app.errors import ConsentRequiredError
from app.models.schemas import TranslateRequest, TranslateResponse
from app.observability.redacted_logger import bucket_char_length
from app.observability.timing import StageTimer, build_server_timing_header
from app.providers.registry import execute_with_jittered_retry
from app.security.auth import verify_client_token
from app.validation import validate_message_text

router = APIRouter(prefix="/v1", tags=["translation"])


@router.post("/translate", response_model=TranslateResponse)
def translate_message(
    payload: TranslateRequest,
    request: Request,
    response: Response,
    authorization: str | None = Header(default=None),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> TranslateResponse:
    correlation_id = str(uuid.uuid4())
    request.state.correlation_id = correlation_id
    settings = request.app.state.settings
    logger = request.app.state.logger
    rate_limiter = request.app.state.rate_limiter
    idempotency = request.app.state.idempotency
    provider = request.app.state.translation_provider

    with StageTimer() as total_timer:
        verify_client_token(settings.client_auth_token, authorization)
        client_host = request.client.host if request.client else "unknown"
        rate_limiter.check(client_host)

        if not payload.consent_confirmed:
            raise ConsentRequiredError("Per-message user consent is required before cloud translation.")

        cleaned_text = validate_message_text(payload.text, max_chars=settings.max_chars)
        idempotency_hit = idempotency.record_or_check(idempotency_key)

        with StageTimer() as provider_timer:
            result, retry_count = execute_with_jittered_retry(
                lambda: provider.translate(
                    cleaned_text,
                    source_lang=payload.source_lang,
                    target_lang=payload.target_lang,
                ),
                max_retries=settings.max_retries,
            )

    backend_overhead_ms = max(0.0, round(total_timer.elapsed_ms - provider_timer.elapsed_ms, 2))
    response.headers["Server-Timing"] = build_server_timing_header(
        {
            "backend": backend_overhead_ms,
            "provider_translation": provider_timer.elapsed_ms,
        }
    )
    response.headers["X-Correlation-Id"] = correlation_id
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    response.headers["Pragma"] = "no-cache"

    logger.info(
        "translation_completed",
        correlationId=correlation_id,
        status="SUCCESS",
        httpStatus=200,
        providerCategory=provider.provider_category,
        providerName=result.provider_name,
        charLengthBucket=bucket_char_length(len(cleaned_text)),
        sourceLang=result.source_lang,
        targetLang=result.target_lang,
        backendProcessingMs=backend_overhead_ms,
        providerTranslationMs=provider_timer.elapsed_ms,
        idempotencyHit=idempotency_hit,
        retryCount=retry_count,
    )

    return TranslateResponse(
        translatedText=result.translated_text,
        sourceLang=result.source_lang,
        targetLang=result.target_lang,
        provider=result.provider_name,
        correlationId=correlation_id,
    )

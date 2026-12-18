"""FastAPI application factory for Listen2Chat stateless Cloud Run proxy."""

from __future__ import annotations

import uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import Settings
from app.errors import ProxyError
from app.models.schemas import ErrorResponse
from app.observability.redacted_logger import RedactedLogger
from app.providers.registry import create_speech_provider, create_translation_provider
from app.routes import health, speech, translate
from app.security.idempotency import IdempotencyGuard
from app.security.rate_limit import SlidingWindowRateLimiter


def create_app(settings: Settings | None = None) -> FastAPI:
    runtime_settings = settings or Settings.from_env()
    application = FastAPI(
        title="Listen2Chat Translation & Speech Proxy",
        version="0.2.0",
        docs_url="/docs" if runtime_settings.environment == "development" else None,
        redoc_url=None,
    )

    application.state.settings = runtime_settings
    application.state.logger = RedactedLogger()
    application.state.rate_limiter = SlidingWindowRateLimiter(
        max_requests=runtime_settings.rate_limit_requests,
        window_seconds=runtime_settings.rate_limit_window_seconds,
    )
    application.state.idempotency = IdempotencyGuard(
        ttl_seconds=runtime_settings.idempotency_ttl_seconds
    )
    application.state.translation_provider = create_translation_provider(runtime_settings)
    application.state.speech_provider = create_speech_provider(runtime_settings)

    @application.exception_handler(ProxyError)
    async def handle_proxy_error(request: Request, exc: ProxyError) -> JSONResponse:
        correlation_id = getattr(request.state, "correlation_id", str(uuid.uuid4()))
        application.state.logger.warning(
            "request_failed",
            correlationId=correlation_id,
            status="ERROR",
            httpStatus=exc.status_code,
            errorCategory=exc.error_category,
        )
        body = ErrorResponse(
            errorCategory=exc.error_category,
            message=exc.safe_message,
            correlationId=correlation_id,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=body.model_dump(by_alias=True),
            headers={
                "X-Correlation-Id": correlation_id,
                "Cache-Control": "no-store",
            },
        )

    application.include_router(health.router)
    application.include_router(translate.router)
    application.include_router(speech.router)
    return application


app = create_app()

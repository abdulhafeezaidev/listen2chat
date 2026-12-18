"""Health, readiness, and non-PII capability discovery endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Request

router = APIRouter(tags=["health"])


@router.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz")
def readyz(request: Request) -> dict[str, object]:
    settings = request.app.state.settings
    return {
        "status": "ready",
        "service": settings.service_name,
        "translationProvider": settings.translation_provider,
        "speechProvider": settings.speech_provider,
        "persistence": "none",
    }

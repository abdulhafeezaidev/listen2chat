"""Environment-driven settings for the stateless Cloud Run proxy."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Immutable runtime configuration loaded strictly from environment variables."""

    service_name: str = "listen2chat-translation-proxy"
    environment: str = "development"
    translation_provider: str = "mock"
    speech_provider: str = "mock"
    client_auth_token: str = ""
    max_chars: int = 4000
    rate_limit_requests: int = 60
    rate_limit_window_seconds: int = 60
    idempotency_ttl_seconds: int = 300
    provider_timeout_seconds: float = 8.0
    max_retries: int = 1
    google_cloud_project: str = ""
    google_cloud_location: str = "us-central1"
    gcp_access_token: str = ""
    azure_translator_key: str = ""
    azure_translator_region: str = ""
    azure_speech_key: str = ""
    azure_speech_region: str = ""

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            service_name=os.getenv("L2C_SERVICE_NAME", "listen2chat-translation-proxy"),
            environment=os.getenv("L2C_ENV", "development"),
            translation_provider=os.getenv("L2C_TRANSLATION_PROVIDER", "mock").lower(),
            speech_provider=os.getenv("L2C_SPEECH_PROVIDER", "mock").lower(),
            client_auth_token=os.getenv("L2C_CLIENT_AUTH_TOKEN", ""),
            max_chars=int(os.getenv("L2C_MAX_CHARS", "4000")),
            rate_limit_requests=int(os.getenv("L2C_RATE_LIMIT_REQUESTS", "60")),
            rate_limit_window_seconds=int(os.getenv("L2C_RATE_LIMIT_WINDOW_SECONDS", "60")),
            idempotency_ttl_seconds=int(os.getenv("L2C_IDEMPOTENCY_TTL_SECONDS", "300")),
            provider_timeout_seconds=float(os.getenv("L2C_PROVIDER_TIMEOUT_SECONDS", "8.0")),
            max_retries=int(os.getenv("L2C_MAX_RETRIES", "1")),
            google_cloud_project=os.getenv("GOOGLE_CLOUD_PROJECT", ""),
            google_cloud_location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
            gcp_access_token=os.getenv("GCP_ACCESS_TOKEN", ""),
            azure_translator_key=os.getenv("AZURE_TRANSLATOR_KEY", ""),
            azure_translator_region=os.getenv("AZURE_TRANSLATOR_REGION", ""),
            azure_speech_key=os.getenv("AZURE_SPEECH_KEY", ""),
            azure_speech_region=os.getenv("AZURE_SPEECH_REGION", ""),
        )

"""Google Cloud Translation NMT v3 adapter per ADR-002 and ADR-006."""

from __future__ import annotations

import httpx

from app.errors import UpstreamProviderError
from app.providers.translation_base import TranslationProvider, TranslationResult


class GoogleNmtTranslationProvider(TranslationProvider):
    """Stateless HTTPS adapter for Google Cloud Translation v3."""

    name = "google-nmt-v3"
    provider_category = "CLOUD_TRANSLATION_GCP"

    def __init__(
        self,
        project_id: str,
        location: str = "us-central1",
        access_token: str = "",
        timeout_seconds: float = 8.0,
    ) -> None:
        self._project_id = project_id
        self._location = location
        self._access_token = access_token
        self._timeout = timeout_seconds

    def translate(self, text: str, source_lang: str = "en", target_lang: str = "ur-PK") -> TranslationResult:
        if not self._project_id or not self._access_token:
            raise UpstreamProviderError(
                error_category="PROVIDER_MISCONFIGURED",
                safe_message="Google Cloud Translation credentials are not configured.",
                status_code=503,
                retryable=False,
            )

        url = (
            f"https://translation.googleapis.com/v3/projects/{self._project_id}"
            f"/locations/{self._location}:translateText"
        )
        payload = {
            "contents": [text],
            "mimeType": "text/plain",
            "sourceLanguageCode": source_lang,
            "targetLanguageCode": target_lang.split("-")[0],
        }
        headers = {
            "Authorization": f"Bearer {self._access_token}",
            "Content-Type": "application/json",
        }
        try:
            response = httpx.post(url, json=payload, headers=headers, timeout=self._timeout)
        except httpx.TimeoutException as exc:
            raise UpstreamProviderError(
                error_category="UPSTREAM_TIMEOUT",
                safe_message="Translation provider timed out.",
                status_code=504,
                retryable=True,
            ) from exc
        except httpx.HTTPError as exc:
            raise UpstreamProviderError(
                error_category="UPSTREAM_NETWORK_ERROR",
                safe_message="Translation provider network failure.",
                status_code=502,
                retryable=True,
            ) from exc

        if response.status_code >= 500 or response.status_code == 429:
            raise UpstreamProviderError(
                error_category="UPSTREAM_TRANSIENT",
                safe_message="Translation provider temporarily unavailable.",
                status_code=503,
                retryable=True,
            )
        if response.status_code >= 400:
            raise UpstreamProviderError(
                error_category="UPSTREAM_REJECTED",
                safe_message="Translation provider rejected the request.",
                status_code=502,
                retryable=False,
            )

        data = response.json()
        translations = data.get("translations") or []
        if not translations or "translatedText" not in translations[0]:
            raise UpstreamProviderError(
                error_category="UPSTREAM_MALFORMED_RESPONSE",
                safe_message="Translation provider returned an unexpected response.",
                status_code=502,
                retryable=False,
            )
        return TranslationResult(
            translated_text=translations[0]["translatedText"],
            provider_name=self.name,
            source_lang=source_lang,
            target_lang=target_lang,
        )

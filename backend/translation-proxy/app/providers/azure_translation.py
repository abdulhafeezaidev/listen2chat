"""Azure AI Translator adapter per ADR-006."""

from __future__ import annotations

import httpx

from app.errors import UpstreamProviderError
from app.providers.translation_base import TranslationProvider, TranslationResult


class AzureTranslationProvider(TranslationProvider):
    """Stateless HTTPS adapter for Azure AI Translator Text API v3.0."""

    name = "azure-translator-v3"
    provider_category = "CLOUD_TRANSLATION_AZURE"

    def __init__(
        self,
        subscription_key: str,
        region: str,
        timeout_seconds: float = 8.0,
    ) -> None:
        self._key = subscription_key
        self._region = region
        self._timeout = timeout_seconds

    def translate(self, text: str, source_lang: str = "en", target_lang: str = "ur-PK") -> TranslationResult:
        if not self._key or not self._region:
            raise UpstreamProviderError(
                error_category="PROVIDER_MISCONFIGURED",
                safe_message="Azure AI Translator credentials are not configured.",
                status_code=503,
                retryable=False,
            )

        url = "https://api.cognitive.microsofttranslator.com/translate"
        params = {
            "api-version": "3.0",
            "from": source_lang,
            "to": target_lang.split("-")[0],
        }
        headers = {
            "Ocp-Apim-Subscription-Key": self._key,
            "Ocp-Apim-Subscription-Region": self._region,
            "Content-Type": "application/json",
        }
        try:
            response = httpx.post(
                url,
                params=params,
                json=[{"text": text}],
                headers=headers,
                timeout=self._timeout,
            )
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
        try:
            translated = data[0]["translations"][0]["text"]
        except (IndexError, KeyError, TypeError) as exc:
            raise UpstreamProviderError(
                error_category="UPSTREAM_MALFORMED_RESPONSE",
                safe_message="Translation provider returned an unexpected response.",
                status_code=502,
                retryable=False,
            ) from exc

        return TranslationResult(
            translated_text=translated,
            provider_name=self.name,
            source_lang=source_lang,
            target_lang=target_lang,
        )

"""Typed error hierarchy ensuring raw message text never leaks into error responses."""

from __future__ import annotations


class ProxyError(Exception):
    """Base application error carrying a safe, non-PII error category."""

    status_code: int = 500
    error_category: str = "INTERNAL_ERROR"

    def __init__(self, error_category: str, safe_message: str, status_code: int | None = None) -> None:
        super().__init__(safe_message)
        self.error_category = error_category
        self.safe_message = safe_message
        if status_code is not None:
            self.status_code = status_code


class ValidationError(ProxyError):
    status_code = 400


class ConsentRequiredError(ProxyError):
    status_code = 403

    def __init__(self, safe_message: str = "Explicit per-message consent is required.") -> None:
        super().__init__("CONSENT_REQUIRED", safe_message, status_code=403)


class UnauthorizedError(ProxyError):
    status_code = 401

    def __init__(self) -> None:
        super().__init__("UNAUTHORIZED", "Invalid or missing client authentication token.", status_code=401)


class RateLimitExceededError(ProxyError):
    status_code = 429

    def __init__(self) -> None:
        super().__init__("RATE_LIMITED", "Rate limit exceeded. Please retry shortly.", status_code=429)


class UpstreamProviderError(ProxyError):
    status_code = 502

    def __init__(
        self,
        error_category: str = "UPSTREAM_UNAVAILABLE",
        safe_message: str = "Upstream provider failed to process the request.",
        status_code: int = 502,
        retryable: bool = True,
    ) -> None:
        super().__init__(error_category, safe_message, status_code=status_code)
        self.retryable = retryable

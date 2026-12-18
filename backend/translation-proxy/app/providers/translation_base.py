"""TranslationProvider abstraction and capability metadata (ADR-006)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class TranslationResult:
    translated_text: str
    provider_name: str
    source_lang: str
    target_lang: str


class TranslationProvider(ABC):
    """Abstract base class for pluggable English-to-Urdu cloud translation adapters."""

    name: str = "base"
    provider_category: str = "CLOUD_TRANSLATION"

    @abstractmethod
    def translate(self, text: str, source_lang: str = "en", target_lang: str = "ur-PK") -> TranslationResult:
        """Translate source English text to Urdu without persisting any content."""

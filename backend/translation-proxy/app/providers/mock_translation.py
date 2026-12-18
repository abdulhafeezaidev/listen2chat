"""Deterministic offline mock provider for unit, contract, and privacy tests."""

from __future__ import annotations

from app.providers.translation_base import TranslationProvider, TranslationResult

_MOCK_PHRASEBOOK: dict[str, str] = {
    "hello": "سلام",
    "how are you?": "آپ کیسے ہیں؟",
    "i will reach in 15 minutes.": "میں پندرہ منٹ میں پہنچ جاؤں گا۔",
    "please call me when you are free.": "جب آپ فارغ ہوں تو برائے مہربانی مجھے کال کریں۔",
}


class MockTranslationProvider(TranslationProvider):
    """Deterministic English-to-Urdu mock adapter requiring zero network access."""

    name = "mock-en-ur"
    provider_category = "MOCK_TRANSLATION"

    def translate(self, text: str, source_lang: str = "en", target_lang: str = "ur-PK") -> TranslationResult:
        normalized = text.strip().lower()
        translated = _MOCK_PHRASEBOOK.get(normalized, f"[اردو ترجمہ] {text.strip()}")
        return TranslationResult(
            translated_text=translated,
            provider_name=self.name,
            source_lang=source_lang,
            target_lang=target_lang,
        )

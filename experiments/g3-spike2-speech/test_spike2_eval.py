"""Unit tests for G3 Spike 2 Urdu sentence chunking and content-free metrics."""

from __future__ import annotations

import importlib.util
from pathlib import Path

_SCRIPT_PATH = Path(__file__).parent / "run_spike2_eval.py"
_SPEC = importlib.util.spec_from_file_location("run_spike2_eval", _SCRIPT_PATH)
assert _SPEC and _SPEC.loader
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)


def test_chunk_urdu_text_splits_on_urdu_punctuation() -> None:
    sample = "سلام! میں آج دیر سے آؤں گا۔ کیا آپ انتظار کریں گے؟"
    chunks = _MOD.chunk_urdu_text(sample, max_chunk_chars=100)
    assert len(chunks) == 3
    assert chunks[0] == "سلام!"
    assert chunks[1].endswith("۔")
    assert chunks[2].endswith("؟")


def test_chunk_urdu_text_wraps_long_sentence_on_word_boundaries() -> None:
    long_text = " ".join(["لفظ"] * 30)
    chunks = _MOD.chunk_urdu_text(long_text, max_chunk_chars=25)
    assert len(chunks) > 1
    assert all(len(c) <= 25 for c in chunks)


def test_summarize_corpus_is_content_free() -> None:
    corpus_path = Path(__file__).parent / "corpus" / "ur_speech_corpus_25.json"
    summary = _MOD.summarize_corpus(corpus_path)
    assert summary["messageCount"] == 25
    assert summary["totalChunks"] >= 25
    assert "سلام" not in str(summary)

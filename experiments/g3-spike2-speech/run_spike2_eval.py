"""G3 Spike 2: Urdu utterance chunking and speech payload sizing harness."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

# Urdu full stop (۔), question mark (؟), exclamation (!), and Latin period (.)
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[۔؟!.])\s+")


def chunk_urdu_text(text: str, max_chunk_chars: int = 180) -> list[str]:
    """Split Urdu text into natural pause/resume chunks without breaking words."""
    cleaned = text.strip()
    if not cleaned:
        return []
    sentences = [s.strip() for s in _SENTENCE_SPLIT_RE.split(cleaned) if s.strip()]
    chunks: list[str] = []
    for sentence in sentences:
        if len(sentence) <= max_chunk_chars:
            chunks.append(sentence)
            continue
        words = sentence.split()
        current: list[str] = []
        current_len = 0
        for word in words:
            projected = current_len + len(word) + (1 if current else 0)
            if current and projected > max_chunk_chars:
                chunks.append(" ".join(current))
                current = [word]
                current_len = len(word)
            else:
                current.append(word)
                current_len = projected
        if current:
            chunks.append(" ".join(current))
    return chunks


def summarize_corpus(corpus_path: Path, max_chunk_chars: int = 180) -> dict[str, Any]:
    """Compute content-free chunking and estimated audio size summary (ADR-008 safe)."""
    data = json.loads(corpus_path.read_text(encoding="utf-8"))
    messages = data["messages"]
    total_chunks = 0
    max_chunks_per_msg = 0
    est_mp3_kb_total = 0.0

    for msg in messages:
        text = msg["text"]
        chunks = chunk_urdu_text(text, max_chunk_chars=max_chunk_chars)
        total_chunks += len(chunks)
        max_chunks_per_msg = max(max_chunks_per_msg, len(chunks))
        # Rough estimate: ~14 Urdu chars/sec at 32 kbps MP3 (~4 KB/sec)
        est_seconds = max(1.0, len(text) / 14.0)
        est_mp3_kb_total += est_seconds * 4.0

    return {
        "messageCount": len(messages),
        "totalChunks": total_chunks,
        "avgChunksPerMessage": round(total_chunks / max(1, len(messages)), 2),
        "maxChunksPerMessage": max_chunks_per_msg,
        "estimatedAvgCloudAudioKb": round(est_mp3_kb_total / max(1, len(messages)), 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run G3 Spike 2 Urdu speech evaluation.")
    parser.add_argument("--dry-run", action="store_true", help="Compute local content-free metrics.")
    args = parser.parse_args()
    corpus_path = Path(__file__).parent / "corpus" / "ur_speech_corpus_25.json"
    summary = summarize_corpus(corpus_path)
    if args.dry_run or True:
        print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

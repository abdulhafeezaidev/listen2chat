"""Unit and privacy-redaction tests for the G3 Spike 1 translation benchmark harness."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from run_spike1_benchmark import (
    calculate_cost_per_1k_messages,
    load_corpus,
    nearest_rank_percentile,
    run_benchmark,
)


CORPUS_PATH = Path(__file__).parent / "corpus" / "en_chat_corpus_50.json"


class TestSpike1Harness(unittest.TestCase):
    def test_corpus_has_50_valid_synthetic_messages_across_5_strata(self) -> None:
        messages = load_corpus(CORPUS_PATH)
        self.assertEqual(len(messages), 50)
        strata_counts = {}
        ids = set()
        for msg in messages:
            self.assertNotIn(msg["id"], ids)
            ids.add(msg["id"])
            self.assertGreater(len(msg["text"]), 0)
            self.assertLessEqual(len(msg["text"]), 4000)
            strata_counts[msg["stratum"]] = strata_counts.get(msg["stratum"], 0) + 1
        self.assertEqual(
            strata_counts,
            {
                "short_casual": 10,
                "logistics_numbers": 10,
                "slang_expressions": 10,
                "names_urls_emojis": 10,
                "multi_sentence": 10,
            },
        )

    def test_cost_model_matches_validated_first_principles(self) -> None:
        # 1,000 messages x 120 chars = 120,000 chars (0.12M)
        self.assertEqual(calculate_cost_per_1k_messages("google_nmt", 120, 120), 2.40)
        self.assertEqual(calculate_cost_per_1k_messages("google_llm", 120, 120), 2.40)
        self.assertEqual(calculate_cost_per_1k_messages("azure_translator", 120, 120), 1.20)
        # Verify output expansion affects LLM only, not NMT or Azure S1
        self.assertEqual(calculate_cost_per_1k_messages("google_nmt", 120, 180), 2.40)
        self.assertEqual(calculate_cost_per_1k_messages("google_llm", 120, 180), 3.00)
        self.assertEqual(calculate_cost_per_1k_messages("azure_translator", 120, 180), 1.20)

    def test_nearest_rank_percentile(self) -> None:
        vals = [100.0, 200.0, 300.0, 400.0, 500.0]
        self.assertEqual(nearest_rank_percentile(vals, 50), 300.0)
        self.assertEqual(nearest_rank_percentile(vals, 95), 500.0)
        self.assertIsNone(nearest_rank_percentile([], 50))

    def test_dry_run_generates_artifacts_and_redacts_canary_from_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            # Inject a unique canary message into a temp corpus
            canary = "L2C_CANARY_948172_PRIVATE_CHECK"
            temp_corpus = tmp_dir / "canary_corpus.json"
            temp_corpus.write_text(
                json.dumps(
                    {
                        "messages": [
                            {"id": "C01", "stratum": "short_casual", "text": canary},
                            {"id": "C02", "stratum": "short_casual", "text": "Second test line."},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            out_dir = tmp_dir / "results"
            summary = run_benchmark(temp_corpus, out_dir, dry_run=True)

            # Metrics JSON must contain ZERO message text / canary strings
            metrics_text = (out_dir / "spike1_metrics.json").read_text(encoding="utf-8")
            self.assertNotIn(canary, metrics_text)
            self.assertEqual(summary["corpus_size"], 2)

            # Blind evaluation sheets and unmasking key must be generated
            self.assertTrue((out_dir / "spike1_blind_eval.csv").exists())
            self.assertTrue((out_dir / "spike1_blind_eval.md").exists())
            key = json.loads((out_dir / "spike1_blind_key.json").read_text(encoding="utf-8"))
            self.assertEqual(set(key["C01"].values()), {"google_nmt", "google_llm", "azure_translator"})


if __name__ == "__main__":
    unittest.main()

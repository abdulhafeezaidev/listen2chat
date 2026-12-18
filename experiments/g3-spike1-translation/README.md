# Listen2Chat — G3 Spike 1: English-to-Urdu Translation Benchmark

Evaluates **Google Cloud Translation NMT (v3)**, **Google Cloud Translation LLM (`translation-llm`)**, and **Azure AI Translator** on 50 synthetic Pakistani-context English chat messages (`corpus/en_chat_corpus_50.json`).

## Usage

### 1. Run Unit & Privacy-Redaction Tests
```powershell
python -m unittest discover -s experiments/g3-spike1-translation -p "test_*.py" -v
```

### 2. Verify Harness Locally (Dry Run — Mock Data Only)
```powershell
python experiments/g3-spike1-translation/run_spike1_benchmark.py --dry-run
```

### 3. Run Live Cloud Provider Benchmark
Set environment variables (see `.env.example`; never commit real keys):
- **Google Cloud**: `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION` (default `us-central1`), and either `GCP_ACCESS_TOKEN` or `GOOGLE_APPLICATION_CREDENTIALS` (with `google-auth` installed).
- **Azure AI Translator**: `AZURE_TRANSLATOR_KEY` and `AZURE_TRANSLATOR_REGION`.

Then execute:
```powershell
python experiments/g3-spike1-translation/run_spike1_benchmark.py --live
```

Outputs in `experiments/g3-spike1-translation/results/` (git-ignored):
- `spike1_metrics.json`: Content-free latency (cold start, warm p50/p95), error rate, Urdu output char expansion ratio, and Pay-As-You-Go cost per 1,000 messages.
- `spike1_blind_eval.csv` & `spike1_blind_eval.md`: Randomized Provider A/B/C sheets for blind native Pakistani Urdu speaker scoring (1–5 Adequacy, 1–5 Spoken Naturalness, Critical Meaning Errors).
- `spike1_blind_key.json`: Unmasking key (keep hidden from human raters until scoring is complete).

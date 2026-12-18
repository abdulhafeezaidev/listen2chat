"""
Listen2Chat — G3 Spike 1: English-to-Urdu Cloud Translation Benchmark Harness

Compares:
  1. Google Cloud Translation NMT (v3 general/nmt)
  2. Google Cloud Translation LLM (v3 general/translation-llm)
  3. Azure AI Translator (v3 text translation)

Design rules:
  - ZERO hardcoded credentials (all tokens/keys read from environment variables).
  - ZERO message text written into telemetry/metrics logs (allowlist-only metrics).
  - Separates cold-start run #1 from warm runs (runs 2..N) for percentile accuracy.
  - Computes exact nearest-rank p50/p95 latencies and exact Pay-As-You-Go cost per
    1,000 messages from measured input AND output character counts.
  - Generates a blind human-evaluation sheet (randomized Provider A/B/C per message)
    plus a separate unmasking key so native Pakistani Urdu speakers can score
    adequacy and spoken naturalness without provider bias.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# Verified 2026 Pay-As-You-Go list rates (USD per 1,000,000 characters), excluding free tiers.
# Source: docs/research/cost-model-validation.md
PROVIDER_PRICING_PER_MILLION = {
    "google_nmt": {"input": 20.00, "output": 0.00},
    "google_llm": {"input": 10.00, "output": 10.00},
    "azure_translator": {"input": 10.00, "output": 0.00},
}


@dataclass
class TranslationCallResult:
    message_id: str
    stratum: str
    provider: str
    input_chars: int
    output_chars: int
    latency_ms: float
    status: str  # "OK" | "ERROR"
    error_category: Optional[str] = None
    translated_text: Optional[str] = None  # Never written to metrics/telemetry logs


def nearest_rank_percentile(values: List[float], percentile: float) -> Optional[float]:
    """Compute exact nearest-rank percentile on raw millisecond values."""
    if not values:
        return None
    sorted_vals = sorted(values)
    rank = max(1, math.ceil((percentile / 100.0) * len(sorted_vals)))
    return round(sorted_vals[rank - 1], 2)


def calculate_cost_per_1k_messages(
    provider: str,
    avg_input_chars: float,
    avg_output_chars: float,
) -> float:
    """Compute Pay-As-You-Go USD cost per 1,000 messages from measured avg char counts."""
    rates = PROVIDER_PRICING_PER_MILLION[provider]
    in_millions_per_1k = (avg_input_chars * 1000.0) / 1_000_000.0
    out_millions_per_1k = (avg_output_chars * 1000.0) / 1_000_000.0
    cost = (in_millions_per_1k * rates["input"]) + (out_millions_per_1k * rates["output"])
    return round(cost, 4)


def load_corpus(corpus_path: Path) -> List[Dict[str, str]]:
    with corpus_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    messages = data.get("messages", [])
    if not messages:
        raise ValueError(f"Corpus at {corpus_path} contains no messages.")
    for msg in messages:
        text = msg.get("text", "")
        if not text.strip() or len(text) > 4000:
            raise ValueError(f"Message {msg.get('id')} violates 1..4000 char constraint.")
    return messages


def _get_gcp_access_token() -> Optional[str]:
    """Obtain GCP bearer token from GCP_ACCESS_TOKEN env var or google-auth ADC."""
    token = os.environ.get("GCP_ACCESS_TOKEN")
    if token:
        return token.strip()
    try:
        import google.auth
        import google.auth.transport.requests

        credentials, _ = google.auth.default(
            scopes=["https://www.googleapis.com/auth/cloud-translation"]
        )
        credentials.refresh(google.auth.transport.requests.Request())
        return credentials.token
    except Exception:
        return None


def call_google_translate_v3(
    text: str,
    model_suffix: str,  # "general/nmt" or "general/translation-llm"
    project_id: str,
    location: str,
    access_token: str,
    timeout_s: float = 5.0,
) -> Tuple[Optional[str], float, Optional[str]]:
    url = (
        f"https://translation.googleapis.com/v3/projects/{urllib.parse.quote(project_id)}"
        f"/locations/{urllib.parse.quote(location)}:translateText"
    )
    payload = {
        "contents": [text],
        "sourceLanguageCode": "en",
        "targetLanguageCode": "ur",
        "mimeType": "text/plain",
        "model": f"projects/{project_id}/locations/{location}/models/{model_suffix}",
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=utf-8",
            "x-goog-user-project": project_id,
        },
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            raw = resp.read().decode("utf-8")
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        parsed = json.loads(raw)
        translated = parsed["translations"][0]["translatedText"]
        return translated, elapsed_ms, None
    except urllib.error.HTTPError as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return None, elapsed_ms, f"HTTP_{exc.code}"
    except urllib.error.URLError:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return None, elapsed_ms, "NETWORK_ERROR"
    except TimeoutError:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return None, elapsed_ms, "TIMEOUT"
    except Exception as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return None, elapsed_ms, f"UNEXPECTED_{type(exc).__name__}"


def call_azure_translator_v3(
    text: str,
    api_key: str,
    region: str,
    timeout_s: float = 5.0,
) -> Tuple[Optional[str], float, Optional[str]]:
    url = "https://api.cognitive.microsofttranslator.com/translate?api-version=3.0&from=en&to=ur"
    body = json.dumps([{"Text": text}]).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Ocp-Apim-Subscription-Key": api_key,
            "Ocp-Apim-Subscription-Region": region,
            "Content-Type": "application/json; charset=UTF-8",
            "X-ClientTraceId": str(uuid.uuid4()),
        },
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            raw = resp.read().decode("utf-8")
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        parsed = json.loads(raw)
        translated = parsed[0]["translations"][0]["text"]
        return translated, elapsed_ms, None
    except urllib.error.HTTPError as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return None, elapsed_ms, f"HTTP_{exc.code}"
    except urllib.error.URLError:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return None, elapsed_ms, "NETWORK_ERROR"
    except TimeoutError:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return None, elapsed_ms, "TIMEOUT"
    except Exception as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return None, elapsed_ms, f"UNEXPECTED_{type(exc).__name__}"


def call_dry_run_mock(text: str, provider: str) -> Tuple[str, float, Optional[str]]:
    """Deterministic local dry-run stub ONLY for harness verification (never reported as live data)."""
    simulated_urdu = f"[DRY_RUN:{provider}] " + ("ا" * len(text))
    return simulated_urdu, 1.0, None


def summarize_provider_results(
    provider: str, results: List[TranslationCallResult], is_dry_run: bool
) -> Dict[str, object]:
    """Build content-free telemetry summary (ZERO message text or translated text)."""
    ok = [r for r in results if r.status == "OK"]
    errors = [r for r in results if r.status != "OK"]
    latencies = [r.latency_ms for r in ok]
    cold_ms = round(latencies[0], 2) if latencies else None
    warm_latencies = latencies[1:] if len(latencies) > 1 else []

    total_in = sum(r.input_chars for r in ok)
    total_out = sum(r.output_chars for r in ok)
    avg_in = (total_in / len(ok)) if ok else 0.0
    avg_out = (total_out / len(ok)) if ok else 0.0
    expansion_ratio = round(total_out / total_in, 4) if total_in > 0 else None

    error_breakdown: Dict[str, int] = {}
    for err in errors:
        cat = err.error_category or "UNKNOWN"
        error_breakdown[cat] = error_breakdown.get(cat, 0) + 1

    return {
        "provider": provider,
        "mode": "DRY_RUN_MOCK" if is_dry_run else "LIVE_API",
        "total_requests": len(results),
        "successful_requests": len(ok),
        "error_rate_pct": round((len(errors) / len(results)) * 100.0, 2) if results else 0.0,
        "error_breakdown": error_breakdown,
        "cold_start_ms": cold_ms,
        "warm_sample_count": len(warm_latencies),
        "warm_p50_ms": nearest_rank_percentile(warm_latencies, 50),
        "warm_p95_ms": nearest_rank_percentile(warm_latencies, 95),
        "total_input_chars": total_in,
        "total_output_chars": total_out,
        "avg_input_chars": round(avg_in, 2),
        "avg_output_chars": round(avg_out, 2),
        "output_to_input_char_ratio": expansion_ratio,
        "payg_cost_per_1k_msgs_usd": (
            calculate_cost_per_1k_messages(provider, avg_in, avg_out) if ok else None
        ),
    }


def generate_blind_evaluation_artifacts(
    messages: List[Dict[str, str]],
    results_by_provider: Dict[str, List[TranslationCallResult]],
    output_dir: Path,
    seed: int = 20261218,
) -> Tuple[Path, Path, Path]:
    """
    Generate randomized Provider A / B / C blind evaluation sheets (CSV + Markdown)
    and a separate unmasking key JSON for native Pakistani Urdu speaker scoring.
    """
    rng = random.Random(seed)
    providers = sorted(results_by_provider.keys())
    lookup: Dict[Tuple[str, str], TranslationCallResult] = {}
    for prov, res_list in results_by_provider.items():
        for res in res_list:
            lookup[(prov, res.message_id)] = res

    labels = [chr(ord("A") + i) for i in range(len(providers))]
    csv_path = output_dir / "spike1_blind_eval.csv"
    md_path = output_dir / "spike1_blind_eval.md"
    key_path = output_dir / "spike1_blind_key.json"

    unmask_key: Dict[str, Dict[str, str]] = {}

    csv_headers = ["message_id", "stratum", "english_source"]
    for lbl in labels:
        csv_headers.extend(
            [
                f"option_{lbl}_urdu",
                f"option_{lbl}_adequacy_1_to_5",
                f"option_{lbl}_naturalness_1_to_5",
                f"option_{lbl}_critical_error_yes_no",
            ]
        )

    md_lines = [
        "# Listen2Chat — G3 Spike 1 Blind Native Pakistani Urdu Evaluation Sheet",
        "",
        "Score each option **1–5** for **Adequacy** (meaning preserved) and **Spoken Naturalness** "
        "(sounds natural to ordinary Pakistani Urdu listeners), and mark **Critical Meaning Error** (Yes/No).",
        "",
    ]

    with csv_path.open("w", encoding="utf-8-sig", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(csv_headers)

        for msg in messages:
            mid = msg["id"]
            shuffled = list(providers)
            rng.shuffle(shuffled)
            unmask_key[mid] = {labels[i]: shuffled[i] for i in range(len(shuffled))}

            row = [mid, msg["stratum"], msg["text"]]
            md_lines.append(f"## {mid} (`{msg['stratum']}`)")
            md_lines.append(f"**English**: {msg['text']}")
            md_lines.append("")

            for i, prov in enumerate(shuffled):
                lbl = labels[i]
                res = lookup.get((prov, mid))
                urdu = res.translated_text if (res and res.translated_text) else "[ERROR / MISSING]"
                row.extend([urdu, "", "", ""])
                md_lines.append(f"- **Option {lbl}**: {urdu}")
            md_lines.append("")
            writer.writerow(row)

    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    key_path.write_text(json.dumps(unmask_key, indent=2), encoding="utf-8")
    return csv_path, md_path, key_path


def detect_available_live_providers() -> Dict[str, Dict[str, str]]:
    available: Dict[str, Dict[str, str]] = {}
    gcp_project = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    gcp_location = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1").strip()
    gcp_token = _get_gcp_access_token() if gcp_project else None
    if gcp_project and gcp_token:
        available["google_nmt"] = {
            "project_id": gcp_project,
            "location": gcp_location,
            "access_token": gcp_token,
            "model_suffix": "general/nmt",
        }
        available["google_llm"] = {
            "project_id": gcp_project,
            "location": gcp_location,
            "access_token": gcp_token,
            "model_suffix": "general/translation-llm",
        }

    azure_key = os.environ.get("AZURE_TRANSLATOR_KEY", "").strip()
    azure_region = os.environ.get("AZURE_TRANSLATOR_REGION", "").strip()
    if azure_key and azure_region:
        available["azure_translator"] = {
            "api_key": azure_key,
            "region": azure_region,
        }
    return available


def run_benchmark(corpus_path: Path, output_dir: Path, dry_run: bool) -> Dict[str, object]:
    messages = load_corpus(corpus_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    run_id = str(uuid.uuid4())

    results_by_provider: Dict[str, List[TranslationCallResult]] = {}

    if dry_run:
        providers_to_run = ["google_nmt", "google_llm", "azure_translator"]
        for prov in providers_to_run:
            prov_results: List[TranslationCallResult] = []
            for msg in messages:
                translated, latency_ms, err = call_dry_run_mock(msg["text"], prov)
                prov_results.append(
                    TranslationCallResult(
                        message_id=msg["id"],
                        stratum=msg["stratum"],
                        provider=prov,
                        input_chars=len(msg["text"]),
                        output_chars=len(translated) if translated else 0,
                        latency_ms=latency_ms,
                        status="OK" if not err else "ERROR",
                        error_category=err,
                        translated_text=translated,
                    )
                )
            results_by_provider[prov] = prov_results
    else:
        available = detect_available_live_providers()
        if not available:
            raise RuntimeError(
                "No live provider credentials found. Set GOOGLE_CLOUD_PROJECT + "
                "(GOOGLE_APPLICATION_CREDENTIALS or GCP_ACCESS_TOKEN) and/or "
                "AZURE_TRANSLATOR_KEY + AZURE_TRANSLATOR_REGION."
            )
        for prov, cfg in available.items():
            prov_results = []
            for msg in messages:
                if prov in ("google_nmt", "google_llm"):
                    translated, latency_ms, err = call_google_translate_v3(
                        text=msg["text"],
                        model_suffix=cfg["model_suffix"],
                        project_id=cfg["project_id"],
                        location=cfg["location"],
                        access_token=cfg["access_token"],
                    )
                else:
                    translated, latency_ms, err = call_azure_translator_v3(
                        text=msg["text"],
                        api_key=cfg["api_key"],
                        region=cfg["region"],
                    )
                prov_results.append(
                    TranslationCallResult(
                        message_id=msg["id"],
                        stratum=msg["stratum"],
                        provider=prov,
                        input_chars=len(msg["text"]),
                        output_chars=len(translated) if translated else 0,
                        latency_ms=latency_ms,
                        status="OK" if not err else "ERROR",
                        error_category=err,
                        translated_text=translated,
                    )
                )
            results_by_provider[prov] = prov_results

    summary = {
        "run_id": run_id,
        "mode": "DRY_RUN_MOCK" if dry_run else "LIVE_API",
        "corpus_size": len(messages),
        "providers": {
            prov: summarize_provider_results(prov, res_list, is_dry_run=dry_run)
            for prov, res_list in results_by_provider.items()
        },
    }

    metrics_path = output_dir / "spike1_metrics.json"
    metrics_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    generate_blind_evaluation_artifacts(messages, results_by_provider, output_dir)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Listen2Chat G3 Spike 1 Translation Benchmark")
    parser.add_argument(
        "--corpus",
        type=Path,
        default=Path(__file__).parent / "corpus" / "en_chat_corpus_50.json",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).parent / "results",
    )
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--dry-run", action="store_true", help="Verify harness locally with mock outputs")
    mode_group.add_argument("--live", action="store_true", help="Run against real cloud translation APIs")
    args = parser.parse_args()

    try:
        summary = run_benchmark(args.corpus, args.output_dir, dry_run=args.dry_run)
    except RuntimeError as exc:
        print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 2

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

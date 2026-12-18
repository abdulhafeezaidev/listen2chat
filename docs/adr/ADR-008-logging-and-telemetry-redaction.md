# ADR-008: Logging, Observability Schema, and Telemetry Redaction Policy

- **Status**: `Proposed (Revised v2.0 — extended to Cloud Run Backend & 9 Benchmark Metrics)`
- **Date**: 2026-12-18 (v1.0 initial; v2.0 revised for Cloud En->Ur MVP)
- **Related Requirements**: FR-10, NFR-02, NFR-03, NFR-04

## Historical Baseline (v1.0)
v1.0 mandated an allowlist-only `RedactedLogger` and typed `TelemetryEvent` schema in `:listen-feature`, banning direct `android.util.Log` calls, raw `exception.message` logging, and linkable correlation IDs, enforced by CI canary-string tests. **All v1.0 rules remain active.**

## v2.0 Revisions
1. **Stateless Backend Logging Parity**: Apply the identical allowlist-only structured logging schema to `backend/translation-proxy` on Google Cloud Run. Explicitly disable HTTP request/response body logging and upstream SDK payload debug logs so neither English source text, Urdu translated text, nor audio bytes ever appear in Cloud Logging.
2. **Separated Latency Instrumentation (8 Stages + Clock-Skew-Safe `Server-Timing`)**: Emit distinct non-content duration fields to support the benchmark plan ([scalability-and-reliability.md](file:///D:/03_Projects/listen2chat/docs/architecture/scalability-and-reliability.md)):
   - `androidRequestPrepMs`, `networkUploadMs` (OkHttp `EventListener`), `backendProcessingMs` (`Server-Timing`), `providerTranslationMs` (`Server-Timing`), `translationTransferMs`, `speechSynthesisMs`, `audioDownloadMs` (`0` for local TTS), `audioStartupMs`, `timeToFirstAudioMs`, and `endToEndLatencyMs`.
   - `charLengthBucket` (`0-50`, `51-200`, `201-1000`, `1001-4000`), `networkType` (`WIFI`, `CELLULAR`, `WEAK_SIM`), `status`, `errorCategory`, `providerCategory`, and random UUIDv4 `correlationId`.

## Decision (v2.0)
Enforce **Allowlist-Only Typed Observability (`RedactedLogger`)** across both Android client and Cloud Run backend, with automated canary-string redaction tests verifying **0 occurrences** of message text or translated text in Logcat, Cloud Logging, metrics, and crash dumps.

## Consequences
- **Positive**: Makes accidental content logging structurally impossible across the full client-to-cloud pipeline while providing granular, separated latency telemetry for G3 and G5 benchmarks.
- **Negative**: Debugging text-specific translation/TTS edge cases must use synthetic test fixtures locally rather than production logs.

## Privacy & Security Implications
- Directly protects Trust Boundary TB-6 across both device and cloud infrastructure.

## Conditions That Trigger Reconsideration
- Integration into a host messaging platform requiring forwarding of non-content events to the host's internal telemetry SDK (swap sink implementation while keeping the strict allowlist schema).

# ADR-005: Synchronous vs. Asynchronous Translation

- **Status**: `Proposed (Revised v2.0 — now applies directly to MVP Cloud Backend)`
- **Date**: 2026-12-18 (v1.0 initial; v2.0 revised for Cloud En->Ur MVP)
- **Related Requirements**: FR-05, FR-09, NFR-03, NFR-04

## Historical Baseline (v1.0)
In v1.0, synchronous stateless HTTP was proposed for a future optional Stage 1–2 remote translation backend, rejecting queues/workers to avoid latency and broker message persistence. **This reasoning remains unchanged and now governs the MVP backend directly.**

## Context (v2.0)
Under the Cloud-Based English-to-Urdu MVP, every *Translate and listen* action calls the stateless **Google Cloud Run** backend (`POST /v1/translate`, and optionally `POST /v1/synthesize`). Users expect interactive feedback within seconds, even on mobile networks.

## Options Considered
1. **Option A — Synchronous Stateless HTTPS Request/Response (Recommended)**
   - Android client invokes backend asynchronously off the main thread (Kotlin coroutines) with `2.0 s` connect / `5.0 s` total timeout and `Idempotency-Key`.
   - Cloud Run backend calls upstream provider (`3.0 s` timeout, max 1 jittered retry) and returns Urdu text directly in the HTTP response.
   - Zero queues, zero job-state databases, zero polling.
2. **Option B — Asynchronous Job Queue + Workers (Kafka/PubSub + Redis/DB)**
   - Adds persistent/semi-persistent message storage in brokers, higher median latency, polling complexity, and extra infrastructure cost.

## Decision (v2.0)
Adopt **Option A (Synchronous Stateless HTTPS)** for the MVP Cloud Run backend. Do not introduce queues, workers, Redis, Kafka, or job-status databases.

## Consequences
- **Positive**: Lowest TTFA for short English chat messages; zero message persistence in queues/DLQs; simplest secure deployment on Cloud Run.
- **Negative**: Must fail fast (`429`/`503`) with clear user Retry if upstream provider experiences sustained outages or extreme latency spikes.

## Privacy & Security Implications
- Keeps message plaintext strictly transient in HTTP request memory rather than queuing it in external broker infrastructure.

## Conditions That Trigger Reconsideration
- G3 Spike 1 / Spike 3 or production telemetry shows upstream translation P95 latency consistently exceeds `5–10 s`, exhausting synchronous HTTP connections.
- Multi-message batch translation (FR-14) is promoted to P0/P1 in a future phase.

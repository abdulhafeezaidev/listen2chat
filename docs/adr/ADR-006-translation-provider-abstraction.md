# ADR-006: Translation-Provider Abstraction and Fallback Behavior

- **Status**: `Proposed (Revised v2.0 — Cloud-Primary En->Ur Providers)`
- **Date**: 2026-12-18 (v1.0 initial; v2.0 revised for Cloud En->Ur MVP)
- **Related Requirements**: FR-04, FR-05, FR-09, FR-11, NFR-04, NFR-05, NFR-07
- **Research Reference**: [translation-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/translation-provider-evaluation.md)

## Historical Baseline (v1.0 — Updated for Cloud Primary)
v1.0 defined a thin `TranslationAdapter` interface focused on local-first ML with optional remote fallback. In v2.0, on-device translation is removed from MVP scope, so the abstraction now cleanly decouples the Android client and stateless backend from specific **cloud** translation vendors.

## Context
Our primary MVP hypothesis is **Google Cloud Translation NMT (v3)**, with **Google Cloud Translation LLM** and **Azure AI Translator** evaluated as comparators in G3 Spike 1. Hard-coding one vendor's SDK or error format across the app or backend creates lock-in, complicates G3 A/B comparison, and risks leaking raw SDK exception strings containing message text.

## Decision (v2.0)
Maintain a thin, vendor-agnostic **`TranslationProvider`** abstraction at two clean seams:
1. **Android Client (`TranslationProvider` interface in `:listen-feature`)**: Calls the Listen2Chat stateless backend over HTTPS/TLS (`Cache(null)`, `Idempotency-Key`, bounded timeouts) and returns sealed outcomes (`Success(translatedText, providerLatencyMs)` or normalized `Failure(OFFLINE | TIMEOUT | RATE_LIMITED | POLICY_BLOCKED | INVALID_INPUT | PROVIDER_ERROR | CANCELLED)`). Never holds cloud vendor credentials.
2. **Stateless Backend (`BackendTranslationProvider` interface in `backend/translation-proxy`)**: Encapsulates vendor-specific SDK/REST calls (e.g., `GoogleNmtProvider`, `GoogleLlmProvider`, `AzureTranslatorProvider`) using server-side credentials from Secret Manager, sanitizing all vendor exceptions before mapping to normalized HTTP error codes.
- **Fallback Rule**: Translation failures **never** destroy original English text and **never** silently route to an unapproved/undisclosed provider.

## Consequences
- **Positive**: Enables apples-to-apples G3 Spike 1 benchmarking and zero-friction provider switching if Azure Translator or Google LLM outperforms Google NMT; keeps vendor secrets strictly server-side; trivial contract testing via fakes/WireMock.
- **Negative**: Thin mapping layer on both client and backend.

## Privacy & Security Implications
- Guarantees `Privacy & Consent Gate` mediates every cloud translation call; strips raw vendor error strings to prevent accidental message leakage in logs.

## Conditions That Trigger Reconsideration
- Post-MVP reintroduction of on-device translation (can plug cleanly into the same Android `TranslationProvider` interface without rewriting `ListeningOrchestrator` or UI).

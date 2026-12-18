# ADR-004: Message-Content Retention and Diagnostics Policy

- **Status**: `Proposed (Revised v2.0 — extended to Stateless Backend API)`
- **Date**: 2026-12-18 (v1.0 initial; v2.0 revised for Cloud En->Ur MVP)
- **Related Requirements**: FR-10, FR-15, NFR-02

## Historical Baseline (v1.0)
v1.0 established a **strict zero-content-retention default** on the Android device (ephemeral RAM only, no `SavedStateHandle` text, no `synthesizeToFile()`, `Cache(null)`, `allowBackup="false"`, and FR-15 deferred). **All v1.0 on-device rules remain in full force.**

## v2.0 Revisions (Stateless Backend Extension)
Because the v2.0 MVP introduces a thin **Stateless Backend API** (`backend/translation-proxy` on Google Cloud Run) to proxy cloud English-to-Urdu translation (and optional disclosed Cloud Urdu TTS), zero-content-retention is explicitly extended across the backend boundary:
1. **Not a Messaging Backend**: The backend must attach **zero databases, zero object storage buckets, zero Redis/caches, and zero message queues**.
2. **Ephemeral Server RAM Only**: Incoming English text, returned Urdu text, and optional synthesized audio bytes live strictly in request-scoped memory and are discarded immediately once the HTTPS response completes.
3. **Zero Content Logging**: HTTP request/response body logging must be explicitly disabled at Cloud Run ingress, web framework middleware, and HTTP client layers.
4. **In-Memory Cloud Audio Playback**: If Cloud Urdu TTS is selected, the Android client decodes/plays the returned audio stream from an **in-memory buffer** (`ByteArrayDataSource`)—never writing temporary `.mp3`/`.wav` files to disk.

## Decision (v2.0)
Enforce **Strict Zero-Content-Retention across both Android Client and Stateless Backend**. Persist only non-content local user preferences (`speechRate`, `speechProviderMode`) in Jetpack DataStore; store zero message text, zero translated text, zero audio files, and zero chat identifiers.

## Consequences
- **Positive**: Eliminates secondary message repositories on both client and server; minimizes breach blast radius; simplifies compliance review.
- **Negative**: Every replay after closing the feature screen requires re-initiating translation (acceptable trade-off for MVP privacy).

## Privacy & Security Implications
- Verified in G3 Spike 4 & G5 via automated canary-string tests across Logcat, Cloud Run logs, and Android device storage (`Don't keep activities` + process kill).

## Conditions That Trigger Reconsideration
- Explicit host-platform approval of an opt-in offline replay cache with host-managed encryption and synchronized deletion hooks.

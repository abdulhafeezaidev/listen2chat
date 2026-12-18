# ADR-002: Local vs. Cloud Translation (English-to-Urdu MVP)

- **Status**: `Proposed (v2.0 — Supersedes v1.0 Local-First Translation Default)`
- **Date**: 2026-12-18 (v1.0 initial; v2.0 revised per Product Owner Pivot)
- **Related Requirements**: FR-04, FR-05, FR-09, FR-11, NFR-02, NFR-03
- **Research Reference**: [translation-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/translation-provider-evaluation.md)

## Historical Decision (v1.0 — SUPERSEDED for MVP)
In v1.0, Listen2Chat proposed a **local-first hybrid translation strategy** (Stage 0 device-only on-device ML translation, deferring remote translation to an optional Stage 1).

### Why v1.0 Was Superseded
The human product owner rejected on-device translation as the default MVP strategy because:
1. Android device compute capabilities vary widely (especially on lower-end devices), making on-device translation latency and memory behavior inconsistent.
2. Initial MVP scope is focused strictly on one high-value workflow: **English written message -> Cloud-based English-to-Urdu (Pakistan) translation -> Urdu speech synthesis**.

## Context
The MVP requires consistent, high-quality English-to-Urdu translation for informal chat messages across mid-range (Samsung A52s) and lower-end Android devices, without persisting message content, storing conversations, or embedding provider credentials in the Android client.

## Options Considered
1. **Option A — Managed Cloud Translation API behind Thin Stateless Backend (Google Cloud Translation NMT v3 as primary hypothesis; Azure AI Translator & Google Translation LLM as G3 comparators)**
   - Consistent translation latency independent of device CPU/RAM; zero GPU ops; **$1.20–$2.40 per 1,000 messages** (@120 chars/msg, gross list Pay-As-You-Go; see [cost-model-validation.md](file:///D:/03_Projects/listen2chat/docs/research/cost-model-validation.md)); documented no-persistent-storage / no-training privacy terms.
   - *Trade-off*: Requires internet connectivity; exits host E2EE boundary; requires per-message user consent and a thin stateless backend proxy.
2. **Option B — Self-Hosted Open-Source Model (`Helsinki-NLP/opus-mt-en-ur` or Gemma)**
   - Apache 2.0 (OPUS / Gemma 4+) or Gemma Terms (Gemma 2/3); keeps text inside project's own cloud VPC.
   - *Trade-off*: High GPU/container hosting cost and ops complexity at MVP scale; unverified informal chat quality; Google Colab cannot be used for production hosting.
3. **Option C — On-Device Translation (Rejected for MVP)**
   - Preserves E2EE and works offline, but fails MVP consistency/latency goals on lower-end Android hardware and adds 30–50 MB model download friction.

## Decision (v2.0)
Adopt **Option A (Cloud-Based English-to-Urdu Translation via Thin Stateless Backend)** for the MVP:
- **Primary Candidate Hypothesis**: **Google Cloud Translation NMT (v3)**, validated head-to-head against **Google Cloud Translation LLM** and **Azure AI Translator** in **G3 Spike 1** before moving this ADR to `Accepted`.
- **Hosting Boundary**: Single stateless container service (**Google Cloud Run** + Secret Manager); strictly **not** a messaging backend (zero DB, zero history, zero content logs).
- **Privacy Gate**: Enforce **per-message explicit consent** before transmitting any text; never claim E2EE covers cloud-transmitted text.

## Consequences
- **Positive**: Uniform translation quality and speed on Samsung A52s and lower-end devices; zero on-device model download friction; trivial per-message cost at MVP volumes.
- **Negative**: Fails when offline (must preserve original English text and fail gracefully); introduces a real privacy boundary requiring explicit user consent and backend maintenance.

## Privacy & Security Implications
- Transmitting message text to a cloud provider exits the host platform's E2EE domain (documented honestly in UI and [threat-model.md](file:///D:/03_Projects/listen2chat/docs/privacy/threat-model.md)).
- Provider credentials stay strictly server-side; HTTP disk caches and backend request-body logs are disabled.

## Conditions That Trigger Reconsideration
- G3 Spike 1 shows another managed candidate (e.g., Azure AI Translator or Google Translation LLM) significantly outperforms Google NMT on informal Pakistani Urdu chat quality or latency/cost.
- Host platform mandates strictly offline E2EE-preserving translation for a future product phase (re-evaluating on-device models when mobile NPU/model coverage matures).

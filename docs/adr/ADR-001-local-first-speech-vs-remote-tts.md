# ADR-001: Local-First Speech vs. Explicitly Disclosed Cloud Urdu TTS (and Pause/Resume Strategy)

- **Status**: `Proposed (Revised v2.0 — pending G3 Spike 2 measurements)`
- **Date**: 2026-12-18 (v1.0 initial; v2.0 revised for Cloud En->Ur MVP)
- **Related Requirements**: FR-05, FR-07, FR-09, FR-11, FR-12, NFR-02, NFR-03
- **Research Reference**: [urdu-speech-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/urdu-speech-provider-evaluation.md)

## Historical Baseline (v1.0 — Partially Superseded)
In v1.0, remote/cloud TTS was completely excluded from Stage 0–1 because Mode A (original-language speech) was local-only and no backend existed. Under the v2.0 pivot, the MVP focuses on **English -> Cloud Urdu translation -> Urdu speech synthesis**, introducing a thin stateless backend and making **Urdu (Pakistan) (`ur-PK`)** pronunciation consistency across devices (Samsung A52s + lower-end Android) a primary quality factor.

## Context
Listen2Chat must speak translated Urdu text with play, pause, resume, replay, and stop controls (FR-07), zero disk persistence (ADR-004), and TalkBack coexistence (FR-12).
- Android `TextToSpeech` has **no native `pause()`/`resume()` API**, varies across OEMs (Samsung TTS vs. Google Speech Services), and exposes cloud-backed voices (`isNetworkConnectionRequired == true`).
- Per our v2.0 provider research, Google Cloud TTS GA Standard/WaveNet/Chirp voices are under **`ur-IN`** (while `ur-PK` is on newer/Preview Gemini-TTS tiers), whereas **Azure AI Speech** offers GA native **`ur-PK`** neural voices (`ur-PK-AsadNeural`, `ur-PK-UzmaNeural`).

## Options Considered
1. **Option A — Local Offline Android `TextToSpeech` (`ur-PK`) Only**
   - Zero marginal cost, zero extra audio download on weak networks, zero cloud TTS egress.
   - *Trade-off*: Offline `ur-PK` voice may be missing or lower quality on some devices; requires `BreakIterator` sentence/clause chunking for pause/resume.
2. **Option B — Explicitly Selected & Disclosed Cloud Urdu TTS Only**
   - Consistent `ur-PK` neural quality across all devices and exact in-memory pause/resume (`ByteArrayDataSource`).
   - *Trade-off*: Adds 30–80 KB audio download per message (degrades on weak networks), incurs per-character cost (**~$0.48/1k msgs** Google `ur-IN` WaveNet or **~$1.80/1k msgs** Azure `ur-PK` Neural at list rates; see [cost-model-validation.md](file:///D:/03_Projects/listen2chat/docs/research/cost-model-validation.md)), and expands cloud egress.
3. **Option C — Decoupled `SpeechProvider` Supporting Local Offline `ur-PK` + Explicitly Selected/Disclosed Cloud Urdu TTS**
   - Default/local path uses offline Android `ur-PK` (`isNetworkConnectionRequired == false`) with in-memory `BreakIterator` chunking (Product Owner Decisions #2 & #3).
   - Cloud Urdu TTS is a separate, explicitly selected and disclosed `SpeechProvider` proxied through the stateless backend, evaluated in G3 Spike 2 (Azure `ur-PK` Neural vs. Google `ur-IN` WaveNet) both as a clear fallback when local `ur-PK` is unavailable and as an optional high-naturalness mode.
   - `TextToSpeech.synthesizeToFile()` remains **rejected** (disk persistence risk).

## Decision (v2.0)
Adopt **Option C**:
- Retain **in-memory sentence/clause chunking (`BreakIterator`)** as the initial local TTS playback strategy, subject to G3 Spike 2 benchmarking.
- **Hard-block unexpected Android network voices** (`isNetworkConnectionRequired == true`) in local-only speech mode.
- Treat Cloud Urdu TTS strictly as an **explicitly selected and disclosed provider**, proxied server-side and played from an **in-memory audio buffer** (zero disk writes).
- Lock the default MVP speech provider (Local offline vs. Cloud Urdu TTS) only after G3 Spike 2 measures Samsung A52s + lower-end device availability, weak-network TTFA, and native Pakistani Urdu speaker ratings.

## Consequences
- **Positive**: Preserves architectural flexibility; guarantees translated Urdu text is always readable even when local `ur-PK` voice is absent; zero disk audio files.
- **Negative**: Slightly higher G3 evaluation scope (testing both local and cloud TTS paths).

## Privacy & Security Implications
- Local mode produces zero network egress for speech (still crosses Binder IPC to system TTS engine).
- Cloud TTS mode requires explicit user disclosure before sending Urdu text to the cloud TTS provider; escalating from unavailable local TTS to Cloud TTS requires separate explicit user confirmation.

## Conditions That Trigger Reconsideration
- G3 Spike 2 shows offline `ur-PK` TTS is absent or unintelligible on Samsung A52s or the lower-end test device (justifying Cloud Urdu TTS as MVP default).
- Google Cloud TTS promotes dedicated `ur-PK` voices to GA with competitive pricing/latency.

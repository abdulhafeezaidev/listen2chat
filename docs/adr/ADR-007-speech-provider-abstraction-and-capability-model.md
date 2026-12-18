# ADR-007: Speech-Provider Abstraction and Urdu (`ur-PK`) Capability Model

- **Status**: `Proposed (Revised v2.0 — incorporates Product Owner Decisions #2, #3, #7)`
- **Date**: 2026-12-18 (v1.0 initial; v2.0 revised for Cloud En->Ur MVP)
- **Related Requirements**: FR-05, FR-07, FR-09, FR-11, FR-12, FR-13, NFR-06, NFR-07
- **Research Reference**: [urdu-speech-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/urdu-speech-provider-evaluation.md)

## Historical Baseline (v1.0 — Refined for Urdu-Pakistan MVP)
v1.0 introduced a BCP-47 script-aware `SpeechAdapter` for multilingual local Android TTS (blocking `isNetworkConnectionRequired == true` voices and requiring `<queries>` for `TTS_SERVICE` on API 30+). **Those Android TTS guardrails remain essential** and are now paired with an explicit Cloud Urdu TTS provider seam.

## Context (v2.0)
The MVP requires speaking translated Urdu (Pakistan, `ur-PK`) text cleanly on Samsung Galaxy A52s and lower-end Android devices, with TalkBack coexistence prioritized and a clear alternative when a local Urdu voice is unavailable.
- Local Android `TextToSpeech` `ur-PK` availability varies by OEM (Samsung TTS vs. Google Speech Services) and voice-pack installation.
- Cloud Urdu TTS providers differ sharply in `ur-PK` GA stability (Azure AI Speech offers GA `ur-PK-AsadNeural`/`ur-PK-UzmaNeural`; Google Cloud TTS GA WaveNet/Standard voices are `ur-IN`, while `ur-PK` is on newer/Preview Gemini-TTS tiers).

## Decision (v2.0)
Keep **`SpeechProvider`** strictly separate from `TranslationProvider`, with two explicit implementations behind one interface:
1. **`LocalAndroidTtsProvider`**:
   - Enforces `ur-PK` offline-only matching (`!voice.isNetworkConnectionRequired && !voice.features.contains(KEY_FEATURE_NOT_INSTALLED)`).
   - Declares `<queries>` for `android.intent.action.TTS_SERVICE`.
   - Uses in-memory `BreakIterator` sentence/clause chunking for pause/resume (Product Owner Decision #2).
   - Never silently switches to English or an undisclosed network voice (Product Owner Decision #3).
2. **`CloudUrduTtsProvider` (Explicitly Selected & Disclosed Only)**:
   - Calls the stateless backend (`POST /v1/synthesize`) only after explicit disclosure/consent, playing returned compressed audio from an **in-memory buffer** (`ByteArrayDataSource`) with exact pause/resume.
   - Evaluates Azure AI Speech (`ur-PK` GA Neural) vs. Google Cloud TTS (`ur-IN` GA WaveNet) in G3 Spike 2; **does not depend on Preview services for production**.
3. **Unavailable-Voice Fallback UX (Product Owner Decision #7)**:
   - Always keep the translated Urdu text visible for reading; offer clear, TalkBack-accessible alternatives (*"Install Offline Urdu Voice"* via `ACTION_INSTALL_TTS_DATA` OR explicit opt-in *"Play with Cloud Urdu Voice"* with disclosure).

## Consequences
- **Positive**: Decouples speech synthesis from translation; prevents silent cloud-voice egress; gives users a reliable fallback when local `ur-PK` is missing; cleanly testable via fakes.
- **Negative**: Must maintain both local chunked playback and in-memory buffered audio playback behind `PlaybackController`.

## Privacy & Security Implications
- Local mode blocks undisclosed Android network voices and surfaces non-system `tts.defaultEngine` packages.
- Cloud TTS mode keeps TTS provider keys strictly server-side and requires explicit user consent before sending translated Urdu text to the cloud TTS provider.

## Conditions That Trigger Reconsideration
- G3 Spike 2 results on Samsung A52s and the lower-end device determine whether Local Offline `ur-PK` or Disclosed Cloud `ur-PK` should be the MVP default.

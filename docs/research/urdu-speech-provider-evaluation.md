# Listen2Chat — Urdu (Pakistan) Speech Provider Evaluation

> **Scope**: Urdu (`ur-PK` / Urdu Pakistan) text-to-speech synthesis for the Listen2Chat MVP, strictly decoupled behind the `SpeechProvider` abstraction.
> **Method**: Based on official Android, Google Cloud Text-to-Speech, and Azure AI Speech documentation as of 2026. Preview services are **explicitly flagged and not treated as production-ready**. All pronunciation, naturalness, and latency hypotheses must be measured on real devices (Samsung A52s + lower-end Android device) in G3 Spike 2.

---

## 1. Critical Locale & Stability Findings (Documented Facts)

Before comparing providers, one major documented finding directly affects architecture:
1. **Google Cloud Text-to-Speech (`ur-IN` vs. `ur-PK`)**:
   - Google Cloud TTS's Generally Available (GA) traditional voice tiers (**Standard**, **WaveNet**, and **Chirp 3: HD**) are catalogued under **`ur-IN` (Urdu - India)** (e.g., `ur-IN-Standard-B`, `ur-IN-Wavenet-A/B`, `ur-IN-Chirp3-HD-*`), **not** `ur-PK`.
   - Explicit **`ur-PK` (Urdu - Pakistan)** support in Google Cloud TTS is exposed via newer **Gemini-TTS** models (token-billed, with Preview/evolving tiers). Per project rules, **Preview services must not be assumed production-ready**.
2. **Azure AI Speech (`ur-PK` GA Neural Voices)**:
   - Azure AI Speech provides **Generally Available (GA)** neural voices explicitly built for **`ur-PK` (Urdu - Pakistan)**: `ur-PK-AsadNeural` (Male) and `ur-PK-UzmaNeural` (Female), with full SSML support (rate, prosody, breaks).
3. **Android System `TextToSpeech` (On-Device)**:
   - Google Speech Services on Android provides an `ur-PK` voice pack on many devices, **but** availability is not guaranteed out of the box across OEMs (e.g., Samsung TTS vs. Google TTS) or lower-end devices, and Android `TextToSpeech` exposes both offline and cloud-backed voices (`isNetworkConnectionRequired == true`).

*(Note: Amazon Polly was checked and excluded because it does not offer native Urdu `ur-PK` voices. ElevenLabs was noted as a multilingual neural option, but excluded as a primary MVP candidate due to higher per-character cost, non-enterprise default privacy posture compared to GCP/Azure, and lack of dedicated `ur-PK` locale guarantees.)*

---

## 2. Provider Comparison Matrix

| Criterion | A. Android System `TextToSpeech` (Local Offline `ur-PK`) | B1. Google Cloud TTS (`ur-IN` GA WaveNet/Standard/Chirp) | B2. Google Cloud TTS (`ur-PK` Gemini-TTS) | C. Azure AI Speech (`ur-PK` GA Neural: Asad/Uzma) |
|---|---|---|---|---|
| **Urdu-Pakistan (`ur-PK`) Support & Stability** | `ur-PK` available via Google Speech Services on many devices, **but varies by OEM/install state**. | **GA**, but locale is **`ur-IN`** (Urdu - India), not `ur-PK`. | Supports **`ur-PK`**, but newer/Preview-evolving LLM-TTS tier (**do not assume production-ready** without GA verification). | **GA** native **`ur-PK`** voices (`ur-PK-AsadNeural`, `ur-PK-UzmaNeural`). |
| **Pronunciation & Naturalness (Estimate — Validate in G3)** | *Estimate*: Intelligible on Google TTS, less natural/expressive than cloud neural; OEM engines vary widely. | *Estimate*: High clarity (WaveNet/Chirp 3 HD), but `ur-IN` accent/intonation may differ subtly from Pakistani Urdu expectations. | *Estimate*: Very high naturalness & conversational prosody, but LLM-TTS risks occasional pronunciation drift on short chat strings. | *Estimate*: High naturalness and authentic Pakistani Urdu (`ur-PK`) pronunciation; supports SSML rate/prosody. |
| **Startup Latency / TTFA (Estimate — Measure in G3)** | *Estimate*: Warm start ~200–400 ms (no network); cold engine init ~300–1,500 ms. | *Estimate*: Network RTT + synthesis (~400–900 ms on good 4G; degrades on weak mobile networks). | *Estimate*: Higher TTFA than WaveNet due to LLM audio-token generation + network RTT. | *Estimate*: Network RTT + neural synthesis (~400–900 ms on good 4G; supports streaming). |
| **Voice Availability & Device Compatibility** | **Inconsistent**: Requires installed offline `ur-PK` voice pack; Samsung A52s may default to Samsung TTS instead of Google TTS. | **100% consistent** across all Android devices (`minSdk 26+`) via standard audio playback (`MediaPlayer`/`ExoPlayer`/`AudioTrack`). | **100% consistent** across devices, subject to API GA/regional availability. | **100% consistent** across all Android devices (`minSdk 26+`). |
| **Documented Pricing (Pay-As-You-Go)** | **$0** (device-local). | **Standard / WaveNet**: $4.00 / 1M chars (4M free/mo). **Chirp 3 HD**: $30.00 / 1M chars (1M free/mo). | Token-billed: Flash ~$0.50/1M text in + $10–$12/1M audio out (~25 tokens/sec audio). | **Neural TTS**: **$15.00 / 1M chars** (500k chars/mo on separate F0 free tier). |
| **Cost per 1,000 Messages (@~120 Urdu chars, list)** | **$0.00** | **~$0.48** (WaveNet/Standard) / **~$3.60** (Chirp 3 HD) | ~**$1.50–$3.00** (estimate; token-billed) | **~$1.80** |
| **Monthly Cost @ 100k Msgs (Gross List)** | **$0.00** | **~$48.00** (WaveNet; net ~$32 w/ 4M free tier) | Variable (token-billed) | **~$180.00** |
| **Privacy** | **Best (Local-Only)**: Zero network egress when `isNetworkConnectionRequired == false` is enforced. Still crosses Android Binder IPC to installed TTS engine. | **Cloud Egress**: Google Cloud TTS is documented as *stateless & resourceless* (does not log text/audio payloads; not used for training by default). Still requires explicit disclosure & consent. | **Cloud Egress**: Same cloud boundary; verify GA data-retention & logging terms before production. | **Cloud Egress**: Sends translated Urdu text to Azure Speech over TLS; review Azure Speech regional data-processing terms; requires explicit disclosure & consent. |
| **Offline Availability** | **Yes** (once offline `ur-PK` voice is installed). | **No** (requires network; however, MVP translation already requires network). | **No**. | **No** (however, MVP translation already requires network). |
| **Pause/Resume & Playback Control** | **Limited**: No native `pause()`/`resume()`; requires in-memory `BreakIterator` chunking (ADR-001). | **Exact**: Returned audio stream/in-memory buffer plays via `ExoPlayer`/`AudioTrack` with millisecond pause/resume. | **Exact** (audio stream/buffer). | **Exact** (audio stream/buffer). |
| **Failure Handling** | Missing voice pack, dead binder, OEM quirks, `isNetworkConnectionRequired` trap. | Network drop, weak-network buffering, 429/5xx, audio payload bandwidth (30–80 KB/10s). | Same + Preview stability/deprecation risk. | Network drop, weak-network buffering, 429/5xx, audio payload bandwidth. |

---

## 3. Architectural Recommendation (Keeping Local Speech Separate from Cloud Translation)

> **Important Scope Clarification**: Rejecting on-device **translation** for the MVP does **not** reject local **speech synthesis**. Translation is strictly **cloud-based (English → Urdu)**, while speech synthesis remains decoupled behind `SpeechProvider` so either **Local Offline Android `ur-PK` TTS** or **Explicitly Disclosed Cloud Urdu TTS** can speak the translated Urdu text. See [cost-model-validation.md](file:///D:/03_Projects/listen2chat/docs/research/cost-model-validation.md) for full cost comparisons.

### Performance, Cost & Privacy Comparison: Local Speech vs. Cloud Speech (Post-Cloud-Translation)
- **Local Offline Android `ur-PK` TTS**:
  - *Cost*: **$0.00** speech API fee and **$0.00** audio egress (saves **$48–$180/month** at 100k messages vs. Cloud TTS).
  - *Performance*: Zero extra network round-trip or 30–80 KB audio download (major advantage on weak mobile networks); cold engine init (~300–1,500 ms) vs. warm start (~200–400 ms); sentence-boundary pause/resume via `BreakIterator`.
  - *Privacy*: Translated Urdu text stays on-device after returning from the translation backend (crosses local Binder IPC to Android TTS; `isNetworkConnectionRequired == false` enforced).
- **Explicitly Disclosed Cloud Urdu TTS (Azure `ur-PK` Neural vs. Google `ur-IN` WaveNet)**:
  - *Cost*: **~$0.48/1k msgs** (Google `ur-IN` WaveNet) or **~$1.80/1k msgs** (Azure `ur-PK` Neural) + ~3–8 GB/mo audio egress at 100k msgs.
  - *Performance*: Consistent pronunciation across every Android device and exact millisecond pause/resume via in-memory `ByteArrayDataSource`, but adds a second cloud synthesis step + 30–80 KB audio download (sensitive to weak networks).
  - *Privacy*: Transmits translated Urdu text to a cloud speech provider (disclosed in unified per-message consent; never silently invoked).

### Recommended Dual-Path Evaluation Strategy for G3 Spike 2 (No Winner Declared Pre-Benchmark)
1. **Default / Local-First Speech Option**: **Android System `TextToSpeech` (Offline `ur-PK` Only)**
   - **Why**: Zero marginal cost, zero additional cloud egress for translated text, works without extra audio bandwidth on weak mobile networks (crucial since translated text is <1 KB while cloud audio is 30–80 KB), and aligns with the product owner's decision to block unexpected network voices in local-only mode.
   - **Trade-off**: Voice availability and pronunciation vary by device (Samsung A52s vs. lower-end Android); requires in-memory sentence/clause chunking for pause/resume; fails gracefully if `ur-PK` offline voice is not installed.
2. **Primary Cloud Speech Candidate (Explicitly Selected & Disclosed Alternative / Fallback)**: **Azure AI Speech (`ur-PK-AsadNeural` / `ur-PK-UzmaNeural`)** *evaluated alongside* **Google Cloud TTS (`ur-IN-Wavenet-A/B`)**
   - **Why**: Unlike Google Cloud TTS's GA catalog (which lists `ur-IN` rather than `ur-PK`, reserving `ur-PK` for newer/Preview Gemini-TTS tiers), **Azure AI Speech offers GA native `ur-PK` neural voices** with consistent quality across every Android device and exact pause/resume. However, if single-cloud simplicity (keeping both translation and TTS on GCP) is preferred and native Pakistani Urdu speakers rate Google `ur-IN-Wavenet` acceptable in G3 Spike 2, GCP WaveNet ($4/1M chars) is 3.75x cheaper than Azure Neural ($15/1M chars).
   - **Trade-off**: Cloud TTS requires explicit user disclosure (and consent covering cloud speech synthesis), adds 30–80 KB audio download per message on weak networks, and requires backend proxying (never embed cloud TTS keys in the Android APK).

### Handling Unavailable Local Urdu Voice (Product Owner Decision #7)
When local Android TTS has no offline `ur-PK` voice installed:
1. **Always display the labelled translated Urdu text** so the user still receives immediate value from translation.
2. **Never silently fall back** to an English voice or an undisclosed Android cloud voice (`isNetworkConnectionRequired == true`).
3. Present a clear, TalkBack-accessible fallback choice:
   - *(If Cloud TTS is enabled & disclosed)*: Offer an explicit **"Play with Cloud Urdu Voice"** action with disclosure.
   - *(If local-only)*: Offer **"Download Offline Urdu Voice"** (launching `TextToSpeech.Engine.ACTION_INSTALL_TTS_DATA` where supported) or clear instructions to enable Urdu in Android TTS settings.

---

## 4. Practical Validation Experiment (G3 Spike 2)
- **Devices**: Samsung Galaxy A52s + at least one lower-end Android device (API 26–34).
- **Test Set**: 25 translated Urdu messages from G3 Spike 1 (short, medium, numbers/dates, proper nouns, multi-sentence).
- **Candidates Compared**:
  1. Android System `TextToSpeech` (offline `ur-PK` on both devices — checking Google Speech Services vs. Samsung TTS).
  2. Azure AI Speech (`ur-PK-AsadNeural` & `ur-PK-UzmaNeural`).
  3. Google Cloud TTS (`ur-IN-Wavenet-A/B` GA; optionally note `ur-PK` Gemini-TTS GA status at test time).
- **Metrics**: Voice availability out-of-the-box, cold/warm TTFA (Wi-Fi vs. simulated weak 3G), audio payload size (KB), pause/resume responsiveness, TalkBack coexistence, and blind native Pakistani Urdu speaker ratings (1–5 pronunciation, 1–5 naturalness).

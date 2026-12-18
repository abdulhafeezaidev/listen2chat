# Listen2Chat — Revised Gated Development Plan & Feasibility Roadmap

> **Revision**: v2.0 (Prompt 02 — Cloud-Based English-to-Urdu MVP)
> **Scope**: Initial MVP supports `English written message -> Cloud English-to-Urdu translation -> Urdu speech synthesis -> Audio playback` on Android (`minSdk 26` provisional, `targetSdk 36`).
> **Do Not Skip Gates**: Do not proceed to G3 spikes or G4 implementation until the human product owner approves the revised v2.0 architecture, ADRs, and G3 plan.

---

## Gate Summary (G1–G6)

| Phase | Focus (Revised for Cloud En->Ur MVP) | Status |
|---|---|---|
| **G1**: Requirements & Discovery | PRD/Arch analysis, environment audit, revised Cloud En->Ur scope. | `Complete (Revised v2.0)` |
| **G2**: Architecture & Technical Decisions | Cloud translation & Urdu speech provider research, revised C4/sequences, threat model, ADRs, change log, Git init. | `Drafted — Awaiting Human Approval` |
| **G3**: Feasibility Prototypes (4 Spikes) | Empirical cloud En->Ur translation, Urdu speech (Android vs. Cloud), E2E Android->Backend->Audio prototype, and privacy/weak-network testing. | `Pending G2 Approval` |
| **G4**: Core Feature Implementation (MVP) | 3-module Android reference (`:listen-api`, `:listen-feature`, `:demo-host`) + thin stateless Cloud Run backend (`backend/translation-proxy`). | `Pending G3 Exit` |
| **G5**: Testing, Accessibility, Privacy & Reliability | TalkBack/RTL/200% font audit, canary-string redaction tests, weak-network/failure injection, Samsung A52s + lower-end device benchmarks. | `Pending G4 Exit` |
| **G6**: Engineering Review & Portfolio Preparation | Traceability matrix, compatibility report, reproducible build instructions, demo video, concise platform proposal. | `Pending G5 Exit` |

---

## Revised Phase G3 — Feasibility Prototypes (4 Structured Spikes)

> **Data Ethics Rule**: All G3 experiments use **synthetic or deliberately prepared English chat messages**. Never use private personal conversations.

### G3 Spike 1 — English-to-Urdu Translation Quality and Latency Comparison
- **Objective**: Empirically compare cloud English-to-Urdu translation candidates on informal chat text to validate or revise our primary hypothesis (**Google Cloud Translation NMT v3**).
- **Hypothesis**: Google Cloud Translation NMT v3 provides the lowest latency and reliable baseline quality for English->Urdu chat messages, while Google Translation LLM or Azure AI Translator may outperform on informal slang/tone at comparable cost.
- **Test Setup**: Standalone evaluation script (run locally or in Google Colab *strictly for experimentation, never production hosting*) invoking Google Cloud Translation NMT (v3), Google Cloud Translation LLM (`translation-llm`), and Azure AI Translator (optionally `Helsinki-NLP/opus-mt-en-ur` as an open-source reference baseline).
- **Test Data**: 50 deliberately prepared synthetic English chat messages across 5 categories (10 each): (1) short casual replies/greetings, (2) time/numbers/logistics, (3) informal slang/abbreviations, (4) proper nouns/places/emojis/URLs, (5) multi-sentence messages (200–600 chars).
- **Metrics**: Server-side translation inference latency (p50/p95/p99), network RTT, error rate, cost per 1,000 messages (at list pay-as-you-go rates, excluding free tiers), and blind native Pakistani Urdu speaker scores (1–5 adequacy, 1–5 spoken naturalness, critical meaning-error count).
- **Acceptance Criteria**: Selected primary provider achieves >=4.0/5 mean adequacy, zero critical meaning reversals on logistics/numbers, and acceptable server-side p95 latency (<1,000 ms).
- **Expected Output**: `docs/testing/g3-spike1-translation-report.md` and `ADR-002` / `ADR-006` updated from `Proposed` to `Accepted`.
- **Risks**: Formal/archaic Urdu vocabulary sounding unnatural when spoken; slang/abbreviation mistranslations; regional GCP/Azure endpoint latency variance from Pakistan.

### G3 Spike 2 — Urdu Speech Synthesis Comparison (Android Local TTS vs. Cloud Urdu TTS)
- **Objective**: Compare local offline Android `TextToSpeech` (`ur-PK`) against explicitly disclosed Cloud Urdu TTS (**Azure AI Speech `ur-PK-AsadNeural`/`ur-PK-UzmaNeural`** and **Google Cloud TTS `ur-IN-Wavenet-A/B`** GA) on real target hardware.
- **Hypothesis**: Offline Android `ur-PK` TTS offers zero marginal cost and superior weak-network TTFA, but varies in availability/naturalness between Samsung A52s and lower-end Android devices; Azure `ur-PK` Neural provides consistent Pakistani Urdu quality at the cost of extra audio bandwidth and cloud disclosure.
- **Test Setup**: Minimal Android test app installed on **Samsung Galaxy A52s** and **>=1 lower-end Android device** (`minSdk 26+`), testing both local offline TTS (with `isNetworkConnectionRequired == false` enforced and `BreakIterator` chunking) and cloud TTS audio playback from an in-memory buffer (`ByteArrayDataSource`).
- **Test Data**: 25 translated Urdu messages produced in Spike 1 (short, medium, numbers/dates, proper nouns, multi-sentence).
- **Metrics**: Out-of-the-box offline `ur-PK` availability (Samsung TTS vs. Google Speech Services), cold/warm audio synthesis latency, TTFA (Wi-Fi vs. weak 3G), audio payload size (KB), pause/resume responsiveness, TalkBack coexistence behavior, cost per 1,000 messages, and blind native Pakistani Urdu speaker ratings (1–5 pronunciation, 1–5 naturalness).
- **Acceptance Criteria**: Clear empirical decision on default MVP `SpeechProvider` + verified fallback UX when local offline `ur-PK` voice is absent; zero undisclosed network voice calls; working TalkBack coexistence.
- **Expected Output**: `docs/testing/g3-spike2-speech-report.md` and `ADR-001` / `ADR-007` updated from `Proposed` to `Accepted`.
- **Risks**: Samsung A52s defaulting to Samsung TTS without `ur-PK`; lower-end device missing offline Urdu voice pack; TalkBack `STREAM_ACCESSIBILITY` colliding with TTS audio; `ur-IN` WaveNet accent mismatch for Pakistani listeners.

### G3 Spike 3 — End-to-End Android-to-Backend-to-Provider-to-Audio Prototype
- **Objective**: Prove the complete MVP vertical slice (`:demo-host` -> `:listen-api` -> `Privacy & Consent Gate` -> `Google Cloud Run stateless backend` -> `TranslationProvider` -> labelled Urdu UI -> `SpeechProvider` -> audio playback) with zero content persistence.
- **Hypothesis**: A single stateless Google Cloud Run container (zero DB, zero K8s/Kafka/Redis) can securely proxy translation (and optional cloud TTS) with provider keys in Secret Manager while keeping client-to-audio TTFA within interactive expectations.
- **Test Setup**: Minimal 3-module Android prototype + single stateless Cloud Run container (testing `min-instances=0` cold start vs. `min-instances=1` warm latency) with TLS, client auth token, 4,000-char validation, rate limiting, and `Idempotency-Key`.
- **Test Data**: 20 synthetic English messages covering short, medium, and near-limit (3,500-char) payloads.
- **Metrics**: Translation request latency, translation response latency, audio synthesis latency, TTFA, end-to-end time, Cloud Run cold-start overhead, concurrent request behavior (1, 10, 50 concurrent requests), and APK secret-scan result.
- **Acceptance Criteria**: End-to-end flow succeeds on Samsung A52s and lower-end device; per-message consent blocks egress until confirmed; playback survives rotation and stops cleanly on `onStop`; zero provider secrets in APK; zero content stored on backend.
- **Expected Output**: `docs/testing/g3-spike3-e2e-report.md` and locked `:listen-api` / backend HTTP contract (`ADR-003`, `ADR-005`).
- **Risks**: Cloud Run cold-start latency spikes when `min-instances=0`; mobile TLS handshake overhead on cellular networks.

### G3 Spike 4 — Privacy, Failure Handling, Weak-Network, and Performance Testing
- **Objective**: Stress-test the prototype against real-world mobile failures, weak networks, privacy/redaction invariants, and accessibility requirements before committing to G4 MVP implementation.
- **Hypothesis**: Strict timeouts, single jittered retries, `Cache(null)`, `RedactedLogger`, and explicit fallback UI prevent crashes, overlapping audio, and plaintext leakage even under severe network degradation and process death.
- **Test Setup**: Samsung A52s + lower-end device tested under simulated weak network (300–600 ms RTT, 250–500 kbps, 3–5% packet loss), mid-flight airplane mode, mocked backend `429`/`503`/timeout, `Don't keep activities` + `adb shell am kill`, `mitmproxy` egress inspection, and TalkBack + 200% font scale.
- **Test Data**: Synthetic English messages containing unique privacy canary tokens (e.g., `L2C_CANARY_8472`) plus edge cases (empty, >4,000 chars, URLs, emojis, malformed surrogates).
- **Metrics**: Canary-string count in Logcat / Cloud Run logs / device storage (target: **0**), crash count under failure injection (target: **0**), weak-network TTFA & error recovery rate, memory delta, UI frame drops, and Accessibility Test Framework error count.
- **Acceptance Criteria**: 0 canary leaks across client & backend; 0 crashes; original English text preserved on all translation failures; zero overlapping audio sessions on rapid taps; `ACTION_AUDIO_BECOMING_NOISY` pauses immediately.
- **Expected Output**: `docs/testing/g3-spike4-hardening-report.md` and G3 -> G4 exit-gate sign-off package.
- **Risks**: Third-party HTTP/JSON libraries embedding payload snippets in exception messages; subtle Cloud Run ingress request-body logging defaults; TalkBack focus traps during consent dialogs.

---

## Phases G4, G5 & G6 (Updated for Cloud En->Ur MVP)

- **G4 — Core Feature Implementation**: Build production-quality `:listen-api`, `:listen-feature`, `:demo-host`, and `backend/translation-proxy` (Cloud Run) implementing all MVP P0 requirements (`FR-01`, `FR-02`, `FR-04`–`FR-07`, `FR-09`–`FR-12`) + `FR-13` (P1 speech rate).
- **G5 — Testing, Accessibility, Privacy & Reliability**: Execute full automated JVM/contract/UI/Accessibility test suites, canary-string redaction CI checks, Samsung A52s + lower-end device weak-network benchmarks, and native Pakistani Urdu speaker evaluation; lock numeric SLOs from measured baselines.
- **G6 — Engineering Review & Portfolio Preparation**: Finalize traceability matrix, compatibility report, reproducible Android + backend build docs, demonstration video, and concise platform-native proposal.

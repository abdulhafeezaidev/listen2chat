# Listen2Chat — Architecture Change Log

This document records all material architectural, scope, and policy changes across revisions so reviewers can trace why decisions evolved.

---

## v2.1 — 2026-12-18 (Prompt 03: Financial Correction, Security & Privacy Validation, G2 Exit Review)

### Summary of Corrections & Validations
1. **1,000x Cost Arithmetic Error Corrected**:
   - Created [cost-model-validation.md](file:///D:/03_Projects/listen2chat/docs/research/cost-model-validation.md) recalculating all providers from first principles (`1,000 msgs × 120 chars = 120,000 chars = 0.12M chars`).
   - Corrected per-1,000-message gross Pay-As-You-Go costs: Google NMT **$2.40** (was `$0.0024`), Google Translation LLM **~$2.40** (input + output billed), Azure Translator S1 **$1.20**, Google WaveNet TTS (`ur-IN`) **~$0.48**, Azure Speech Neural (`ur-PK`) **~$1.80**. Updated `translation-provider-evaluation.md`, `urdu-speech-provider-evaluation.md`, `ADR-001`, and `ADR-002`.
2. **Backend Security & Play Integrity Clarified**:
   - Explicitly corrected Play Integrity characterization in `architecture-review.md` and `threat-model.md`: Play Integrity is an **app/device attestation (anti-abuse) signal**, **NOT** user authentication.
   - Specified the simplest defensible demo-host access model: Cloud Secret Manager + least-privilege Cloud Run IAM for provider keys, non-public Cloud Run IAM or runtime-entered rotatable dev token for `:demo-host` (zero unnecessary identity infrastructure), per-client rate limits, and hard billing caps.
3. **Local Speech vs. Cloud Translation Explicitly Separated**:
   - Clarified in `urdu-speech-provider-evaluation.md` that rejecting on-device translation does not reject local offline Android `ur-PK` speech synthesis, documenting the cost ($0 vs. $48–$180/mo at 100k msgs), weak-network performance, and privacy trade-offs.
4. **8-Stage Benchmark & Percentile Methodology**:
   - Updated `scalability-and-reliability.md` and `ADR-008` to separate all 8 latency stages (`Android prep`, `Network upload`, `Backend processing`, `Provider translation`, `Response transfer`, `Speech synthesis`, `Audio download`, `Audio startup`), enforce clock-skew-safe `OkHttp EventListener` + `Server-Timing` instrumentation, and define p50/p95/p99 sample-size rules.
5. **Privacy Claims Precision**:
   - Refined `threat-model.md`, `translation-provider-evaluation.md`, and `urdu-speech-provider-evaluation.md` to distinguish no persistent storage, temporary in-memory processing, provider operational/audit logs, our own backend logs, data residency endpoints (global vs. EU/US; no Pakistan-local residency), and model-training terms.

---

## v2.0 — 2026-12-18 (Prompt 02: Cloud-Based English-to-Urdu MVP Pivot)

### Summary of Material Changes
1. **MVP Scope Narrowed & Focused**:
   - *Previous (v1.0)*: Broad multilingual scope (Urdu, Punjabi Shahmukhi, English, Arabic, Hindi, Roman Urdu, mixed-language) covering both Mode A (Original-language speech) and Mode B (Translate and listen).
   - *Revised (v2.0)*: Single primary MVP workflow: **English written message -> Cloud-based English-to-Urdu (Pakistan) translation -> Urdu speech synthesis -> Audio playback**. Mode A, other language pairs, and on-device translation are explicitly out of scope for the initial MVP.
2. **Translation Strategy Reversed (Local-First -> Cloud-Based MVP)**:
   - *Previous (v1.0)*: Local-first translation (`ADR-002`) with Stage 0 zero-backend prototype.
   - *Revised (v2.0)*: Product owner rejected on-device translation for MVP due to inconsistent device compute and latency. **Cloud-based English-to-Urdu translation** is now the MVP default (`ADR-002` superseded). Primary hypothesis: **Google Cloud Translation NMT (v3)**, compared against **Google Cloud Translation LLM** and **Azure AI Translator** in G3 Spike 1 ([translation-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/translation-provider-evaluation.md)).
3. **Stateless Backend Promoted from Optional Stage 1 to MVP Requirement**:
   - *Previous (v1.0)*: `optional-backend/` deferred until Stage 1.
   - *Revised (v2.0)*: A thin, stateless, zero-persistence **Backend API** (`backend/translation-proxy`, recommended deployment: **Google Cloud Run** + Secret Manager) is now required for MVP so provider API keys are never embedded in the Android APK. Strictly **not** a messaging backend (no DB, no chat history, no audio retention, no K8s/Kafka/Redis, no Colab hosting).
4. **Urdu Speech Architecture Refined (`ur-PK` Stability Finding)**:
   - Added [urdu-speech-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/urdu-speech-provider-evaluation.md).
   - Documented that Google Cloud TTS GA Standard/WaveNet/Chirp voices are catalogued under **`ur-IN`** (not `ur-PK`), while `ur-PK` is on newer/Preview Gemini-TTS tiers; **Azure AI Speech** offers GA native **`ur-PK`** neural voices (`ur-PK-AsadNeural`, `ur-PK-UzmaNeural`).
   - Retained decoupled `SpeechProvider` abstraction supporting local offline Android `ur-PK` TTS (blocking undisclosed network voices) and explicitly selected & disclosed Cloud Urdu TTS.
5. **Privacy & Consent Model Hardened for Cloud MVP**:
   - Upgraded to **per-message explicit consent** for cloud processing (Product Owner Decision #4).
   - Explicitly stated that E2EE does **not** protect message text once deliberately transmitted to cloud translation/speech providers.
   - Defined unified per-message consent scope when Cloud TTS is active vs. translation-only disclosure when local offline TTS is active (with separate consent required before escalating from unavailable local TTS to Cloud TTS).
6. **Android Platform & Product Owner Decisions Incorporated**:
   - `minSdk = 26` provisional; **`targetSdk` updated from API 35 to API 36 (Android 16)** based on Google Play's mandatory August 31, 2026 target API requirement (`android-36` confirmed installed locally).
   - Target test hardware locked to **Samsung Galaxy A52s** + >=1 **lower-end Android device**.
   - Retained in-memory `BreakIterator` sentence/clause chunking for local TTS pause/resume (subject to G3 benchmarking); playback survives rotation and stops when feature screen stops; FR-15 per-chat preferences deferred (zero `chatId` storage); TalkBack coexistence prioritized.
   - Git initialized (`git init`) with zero production code created.
7. **G3 Feasibility Plan & Performance Metrics Rewritten**:
   - Replaced local-translation spikes with 4 structured cloud-MVP spikes (Spike 1: En->Ur translation comparison; Spike 2: Urdu speech comparison; Spike 3: E2E Android->Backend->Provider->Audio prototype; Spike 4: Privacy, failure handling, weak-network, and performance testing).
   - Replaced hypothetical billion-user modeling with 9 measurable real-device & weak-network metrics separating provider inference from network/backend latency.

---

## v1.0 — 2026-12-18 (Prompt 01: Initial Engineering Discovery Baseline)
- Established initial requirements matrix, C4/sequence architecture review, local-first Stage 0 design, threat model, 8 initial ADRs (`ADR-001`–`ADR-008`), and G1–G6 roadmap from `Listen2Chat_Product_Requirements_Document.pdf` and `Listen2Chat_System_Design_Architecture.pdf`.

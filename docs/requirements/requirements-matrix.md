# Listen2Chat — Requirements Traceability Matrix & Gap Analysis (Revised MVP Scope)

> **Revision**: v2.0 (Prompt 02 — Cloud-Based English-to-Urdu MVP Pivot)
> **Authoritative Baseline**:
> - `Listen2Chat_Product_Requirements_Document.pdf` (v1.0)
> - `Listen2Chat_System_Design_Architecture.pdf` (v1.0)
> - Product Owner Scope Revision (Prompt 02): Initial MVP focuses on **English written message -> Cloud-based English-to-Urdu (Pakistan) translation -> Urdu speech synthesis -> Audio playback**.
>
> **Critical Platform Boundary**: Listen2Chat is an independent native-feature proposal and Android reference demonstrator. It does not modify WhatsApp, claim official affiliation, or access private WhatsApp databases, encryption keys, or internal APIs.

---

## 1. Revised MVP Scope Boundary

| In Scope (Initial MVP) | Explicitly Out of Scope (Deferred / Excluded from MVP) |
|---|---|
| User explicitly selects an **English** written message and initiates **Translate and listen**. | **On-device translation** (rejected for MVP due to inconsistent device compute/latency). |
| **Cloud-based English -> Urdu (`ur-PK` / `ur`) translation** via a thin stateless backend API (zero persistence). | **Other language pairs** (Punjabi, Arabic, Hindi, Roman Urdu, mixed-language auto-detection). |
| **Per-message explicit consent** before sending message text to cloud services. | **Mode A (Original-language speech)** as primary MVP path (deferred post-MVP; architecture remains extensible). |
| **Urdu speech synthesis** behind a decoupled `SpeechProvider` abstraction (Android local offline `ur-PK` TTS vs. explicitly selected & disclosed Cloud TTS). | **Automatic translation** of incoming messages or background message monitoring. |
| **Play, pause, resume, replay, stop** controls (survives rotation; stops when feature screen stops). | **Per-chat language preferences (FR-15)** and storing chat identifiers in the feature. |
| **TalkBack coexistence**, RTL Urdu rendering, 200% font scaling, clear Original/Translated labels. | **Multi-message sequential reading (FR-14)**, training a proprietary translation model, or building a competing messaging app. |

---

## 2. Functional Requirements Matrix (Aligned to Cloud En->Ur MVP)

| ID | Description (Revised for MVP) | Priority | MVP Scope Status | Acceptance Criteria | Architecture Component(s) | Planned Verification Method | Dependencies | Current Status |
|---|---|---|---|---|---|---|---|---|
| **FR-01** | Expose a user-initiated message-level *Translate and listen* action in the proposed host UI. | P0 | **In Scope (MVP)** | User selects a written English message in `:demo-host` and explicitly initiates *Translate and listen*; zero automatic reading or background monitoring. | Demo Host UI, Message Action Adapter | UI instrumentation test; manual walkthrough. | FR-02, ADR-003. | `Draft / Unverified` |
| **FR-02** | Pass selected text and minimum required metadata through an authorized internal interface. | P0 | **In Scope (MVP)** | In-process `ListenRequest` (`:listen-api`) passes only selected text (max 4,000 chars), source (`en`), target (`ur-PK`), random UUIDv4 `correlationId`, `idempotencyKey`, and `HostPrivacyPolicy`; no `chatId`, no `Intent` extras. | Message Action Adapter (`:listen-api`) | Unit & contract tests; Gradle module boundary verification. | ADR-003; host authorization for real platform integration. | `Draft / Unverified` |
| **FR-03** | Support original-language TTS when a compatible voice is available. | P0 (PRD) / **Deferred (MVP)** | **Deferred Post-MVP** | Deferred from initial English->Urdu MVP; `SpeechProvider` and `ListeningOrchestrator` keep the seam open without implementing multi-language Mode A yet. | Listening Orchestrator, SpeechProvider | Deferred until post-MVP expansion. | ADR-001, ADR-007. | `Deferred (Post-MVP)` |
| **FR-04** | Target language selection (fixed to Urdu Pakistan `ur-PK` for initial MVP). | P0 | **Scoped to `ur-PK` (MVP)** | MVP targets Urdu (Pakistan) (`ur-PK`); contract and `PreferenceStore` remain extensible for future target languages without hardcoding vendor IDs. | Listening Orchestrator, Feature UI, Preference Store | Unit tests; UI verification. | ADR-002, ADR-006. | `Draft / Unverified` |
| **FR-05** | Support cloud-based English-to-Urdu translation followed by Urdu speech playback. | P0 | **In Scope (MVP)** | After explicit per-message consent, backend translates English text via approved `TranslationProvider`, returns Urdu text, UI displays it, and `SpeechProvider` speaks it. | Listening Orchestrator, Privacy & Consent Gate, Stateless Backend API, TranslationProvider, SpeechProvider, Playback Controller | End-to-end integration tests (G3 Spike 3); native Pakistani Urdu speaker evaluation (G3 Spike 1 & 2). | FR-06, FR-11, ADR-002, ADR-005, ADR-006, ADR-007. | `Draft / Unverified` |
| **FR-06** | Clearly label original (English) and translated (Urdu) text. | P0 | **In Scope (MVP)** | Translated Urdu text is inspectable in RTL alongside/toggled with original English text; both explicitly labelled; translation or speech failure never destroys original text. | Feature UI, Listening Orchestrator | UI tests (LTR English + RTL Urdu); TalkBack semantic label audit; failure-path tests. | FR-05, FR-12. | `Draft / Unverified` |
| **FR-07** | Provide play, pause, resume, replay, and stop controls. | P0 | **In Scope (MVP)** | All 5 controls work reliably; no overlapping sessions on rapid taps; playback survives screen rotation and stops cleanly when the feature screen stops; pauses on `ACTION_AUDIO_BECOMING_NOISY`. | Playback Controller, SpeechProvider, Listening Orchestrator | Unit state-machine tests; on-device rotation, stop, rapid-tap, and audio-focus tests (Samsung A52s + lower-end device). | ADR-001 (in-memory chunking for local TTS / in-memory buffer for cloud TTS). | `Draft / Unverified` |
| **FR-08** | Allow manual source-language correction. | P0 (PRD) / **Deferred (MVP)** | **Deferred Post-MVP** | Deferred from initial English->Urdu MVP (source is fixed to English). Re-enabled when multilingual detection is introduced. | Language Resolver, Feature UI | Deferred. | Post-MVP multilingual scope. | `Deferred (Post-MVP)` |
| **FR-09** | Provide clear unsupported-voice, offline, and provider-failure states. | P0 | **In Scope (MVP)** | Offline network, translation timeout, HTTP 429/5xx, unavailable local Urdu voice, or cloud TTS failure displays an explicit, TalkBack-accessible error with safe fallback (e.g., readable Urdu text + voice alternative). Never silently falls back to an undisclosed cloud voice. | Listening Orchestrator, TranslationProvider, SpeechProvider, Feature UI | Failure-injection tests (G3 Spike 4: airplane mode, weak network, 429, 5xx, timeout, missing local `ur-PK` voice). | ADR-006, ADR-007. | `Draft / Unverified` |
| **FR-10** | Store non-content preferences without retaining message content by default. | P0 | **In Scope (MVP)** | Speech rate and preferred speech provider mode persist locally; original text, translated text, and audio buffers are discarded on session end / screen stop and never persisted on device or backend. | Preference Store, Listening Orchestrator, Stateless Backend API | Process-death & storage inspection; backend statelessness audit; canary-string test. | ADR-004. | `Draft / Unverified` |
| **FR-11** | Disclose external cloud processing and obtain explicit per-message consent before transmitting text. | P0 | **In Scope (MVP)** | Before every cloud request (initial MVP), UI clearly explains that message text is sent to a cloud translation provider (and cloud speech provider, if selected); zero bytes leave the device before user confirms; host `remoteProcessingAllowed == false` hard-blocks egress. | Privacy & Consent Gate, Feature UI, TranslationProvider, SpeechProvider | Unit tests asserting zero egress pre-consent; UI consent-flow tests; mitmproxy audit. | ADR-002, ADR-004. | `Draft / Unverified` |
| **FR-12** | Support TalkBack, text scaling, RTL Urdu, and accessible labels. | P0 | **In Scope (MVP)** | TalkBack announces controls, consent prompt, and Urdu/English labels cleanly without colliding with TTS playback; 150%–200% font scaling clips zero controls; Urdu renders RTL cleanly; status not communicated by color alone. | Feature UI, Playback Controller | Accessibility Test Framework; manual TalkBack + 200% font scale + RTL walkthrough on Samsung A52s + lower-end device. | Product Owner Decision #7. | `Draft / Unverified` |
| **FR-13** | Configurable speech rate where supported. | P1 | **In Scope (P1)** | User adjusts speech rate within safe bounds; persisted in `PreferenceStore`; applied to local Android TTS or cloud TTS SSML. | Preference Store, SpeechProvider, Feature UI | Unit tests; on-device audio verification. | FR-07, FR-10, ADR-007. | `Draft / Unverified` |
| **FR-14** | Sequential reading of multiple selected messages. | P2 | **Deferred** | Out of scope for initial MVP. | Message Action Adapter, Listening Orchestrator | Deferred. | ADR-003 extension. | `Deferred (P2)` |
| **FR-15** | Per-chat language preferences. | P2 | **Deferred (PO Approved)** | Explicitly deferred per Product Owner Decision #6; no chat identifiers stored in `:listen-feature`. | N/A (Host-owned if ever adopted) | Verified absent in `PreferenceStore` & `:listen-api`. | Product Owner Decision #6. | `Deferred (PO Approved)` |

---

## 3. Non-Functional Requirements Matrix

| ID | Area | Requirement (Revised for Cloud En->Ur MVP) | Priority | Planned Verification Method | Current Status |
|---|---|---|---|---|---|
| **NFR-01** | Accessibility | TalkBack coexistence (prioritized), RTL Urdu layout, 200% font scaling, >=48dp touch targets, non-color status indicators, clear fallback when local Urdu voice is unavailable. | P0 | Android Accessibility Test Framework + manual TalkBack audit on Samsung A52s & lower-end device. | `Draft / Unverified` |
| **NFR-02** | Privacy | Explicit per-message consent before cloud transmission; zero message/translation/audio logging or retention on Android or backend; no E2EE claims for cloud-transmitted text; block undisclosed Android TTS network voices. | P0 | Automated canary-string redaction tests (client + backend); mitmproxy egress check; process-death storage audit. | `Draft / Unverified` |
| **NFR-03** | Performance | Measure translation request latency, translation response latency, audio synthesis latency, TTFA, end-to-end time, error rate, cost per 1,000 messages, and weak-network behavior on real devices before locking numeric SLOs. | P0 | G3 Spikes 1–4 benchmark suite on Samsung A52s + lower-end device under Wi-Fi, 4G, and weak network. | `Draft / Unverified` |
| **NFR-04** | Reliability | Handle offline network, weak network, backend/provider timeouts, HTTP 429/5xx, duplicate taps (`Idempotency-Key`), missing local Urdu voice, audio focus loss, rotation, and screen stop without crashes. | P0 | Unit, contract, and G3 Spike 4 failure-injection suite. | `Draft / Unverified` |
| **NFR-05** | Security | Provider API keys kept strictly server-side (never in APK); TLS 1.2+/1.3; authenticated/rate-limited backend boundary; 4,000-char payload cap; `Cache(null)`; zero unauthorized WhatsApp access. | P0 | APK secret scan; TLS & auth verification; backend rate-limit & boundary tests; threat-model audit. | `Draft / Unverified` |
| **NFR-06** | Compatibility | `minSdk = 26` (provisional), **`targetSdk = 36` (Android 16)** (validated against current Google Play 2026 requirement for new apps/updates); tested on **Samsung Galaxy A52s** + at least one **lower-end Android device**. | P0 | On-device G3 & G5 compatibility matrix. | `Draft / Unverified` |
| **NFR-07** | Maintainability | Explicit `:listen-api` / `:listen-feature` / `:demo-host` modules + decoupled `TranslationProvider` & `SpeechProvider` interfaces + thin stateless backend; ADRs and change log maintained. | P0 | Architecture/ADR review; CI build & contract test suite. | `Draft / Unverified` |

---

## 4. Unresolved Questions & Product Owner Decisions Log

### Resolved by Product Owner (Prompt 02 §10)
- `minSdk = 26` provisional; test on Samsung A52s + >=1 lower-end device. *(Note: `targetSdk` validated at **API 36 / Android 16** per Google Play's August 31, 2026 mandatory target API requirement for new apps and updates.)*
- In-memory sentence/clause chunking retained as initial local TTS playback strategy (subject to G3 benchmarking).
- Unexpected network voices blocked in local-only speech mode; cloud TTS must be explicitly selected and disclosed.
- Per-message consent for cloud processing initially.
- Playback survives rotation and stops when the feature screen stops.
- Per-chat preferences (FR-15) deferred; zero chat identifiers stored in feature.
- TalkBack coexistence prioritized; clear alternative required when Urdu voice is unavailable.
- Git initialized (`git init` completed); no application code or Gradle modules until architecture approval.

### Still Requiring Human Approval
1. **Confirm `targetSdk = 36` (Android 16)** (replacing the Prompt 01 suggestion of API 35, because Google Play mandated API 36 as of August 31, 2026 and `android-36` is already installed in the local SDK).
2. **Speech Mode Default for MVP**: Confirm whether MVP defaults to **Local Android offline `ur-PK` TTS** (with explicit opt-in Cloud TTS fallback when unavailable) OR **Cloud Urdu TTS by default** (evaluated in G3 Spike 2: Azure AI Speech `ur-PK-AsadNeural`/`UzmaNeural` vs. Google Cloud TTS `ur-IN-Wavenet`).
3. **Consent Consolidation when Cloud TTS is Used**: Approve a single unified per-message consent dialog that explicitly names *both* cloud translation and cloud speech synthesis (when cloud TTS is selected), vs. a translation-only disclosure when local offline Urdu TTS is selected.
4. **Backend Hosting & Client Auth for G3/MVP**: Confirm **Google Cloud Run** (stateless container, Secret Manager, zero DB/K8s/Kafka/Redis) with short-lived demo/App Check/HMAC client authentication for the reference backend.
5. **Approval to Enter G3 (Feasibility Spikes 1–4)**.

# Listen2Chat — Revised Architecture Review (Cloud-Based English-to-Urdu MVP)

> **Revision**: v2.0 (Prompt 02 — Cloud Translation Pivot)
> **Change Log**: See [architecture-change-log.md](file:///D:/03_Projects/listen2chat/docs/architecture/architecture-change-log.md) for all material changes from v1.0.
> **Architectural Position**: Listen2Chat is an independent native accessibility feature proposal for WhatsApp-style messaging platforms, NOT a separate messaging app and NOT an official WhatsApp integration. The MVP demonstrates **English text -> Cloud English-to-Urdu translation -> Urdu speech synthesis -> Audio playback** through an explicit host-to-feature seam (`:demo-host` -> `:listen-api` -> `:listen-feature`) and a thin, stateless, zero-persistence backend API.

---

## 1. Revised Logical Flow & Component Evaluation

```text
Android Host (:demo-host)
  -> Listen2Chat Feature (:listen-api / :listen-feature)
  -> Privacy & Consent Gate (per-message explicit confirmation)
  -> Stateless Backend API (TLS, auth, validation, rate limiting — NO storage)
  -> TranslationProvider (Cloud En->Ur, e.g., Google Cloud Translation NMT v3)
  -> Urdu Translation (returned transiently; displayed labelled for inspection)
  -> SpeechProvider (Local offline Android ur-PK TTS OR explicitly disclosed Cloud Urdu TTS)
  -> Audio Playback (Play/Pause/Resume/Replay/Stop, TalkBack-safe, survives rotation, stops on screen stop)
```

| Architecture Area | Revised MVP Design | Key Controls & Engineering Rationale |
|---|---|---|
| **Host-to-Feature Contract (`:listen-api`)** | Preserved & tightened. | In-process `ListenRequest(selectedText, sourceLang="en", targetLang="ur-PK", correlationId, idempotencyKey, hostPolicy)`. Max `4,000` chars; zero `chatId`/`messageId`; never passed via `Intent` extras or `SavedStateHandle`. |
| **Privacy & Consent Gate** | Upgraded to mandatory **per-message consent** for cloud processing. | Displays clear disclosure before any network call: *"This message will be sent to a cloud service for English-to-Urdu translation [and Urdu speech synthesis, if Cloud TTS is active]. It is not end-to-end encrypted once sent."* Hard-blocked if `hostPolicy.remoteProcessingAllowed == false`. |
| **Backend API Boundary** | **Promoted to MVP requirement** (thin stateless proxy). | Strictly **NOT a messaging backend**: zero conversation DB, zero message history, zero audio retention, zero content logging. Holds provider credentials server-side (Secret Manager). Validates payload (<=4,000 chars, UTF-8), enforces rate limits, bounded timeouts, single jittered retry, and `Idempotency-Key` deduplication. |
| **Simplest Secure Deployment** | **Google Cloud Run** (single stateless container service) + Secret Manager + HTTPS/TLS. | Serverless scale-to-zero / min-instances=1, automatic TLS, IAM-scoped secret injection, zero cluster ops. **No Kubernetes, microservices, Redis, Kafka, or databases.** *Google Colab is strictly prohibited for hosting (experimentation only).* |
| **Authentication & Credentials** | Server-side provider keys + simplest defensible demo-host access control. | Android APK **never** contains Google/Azure translation or TTS API keys (stored in Cloud Secret Manager, accessed via least-privilege Cloud Run IAM). For `:demo-host`, use non-public Cloud Run IAM invoker auth or a runtime-entered rotatable dev bearer token (no unnecessary user-identity infrastructure) + per-client rate limits + hard billing caps. *Note: Play Integrity is app/device attestation (anti-abuse), NOT user authentication.* |
| **TranslationProvider** | Cloud-based En->Ur behind clean backend & client adapters. | Primary candidate: **Google Cloud Translation NMT (v3)**; compared against **Google Translation LLM** and **Azure AI Translator** in G3 Spike 1 ([translation-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/translation-provider-evaluation.md)). |
| **SpeechProvider** | Strictly decoupled from `TranslationProvider`. | Supports (1) **Android System `TextToSpeech`** (offline `ur-PK` only; `isNetworkConnectionRequired == false` enforced; in-memory `BreakIterator` chunking for pause/resume) and (2) **Explicitly Selected & Disclosed Cloud Urdu TTS** (Azure AI Speech GA `ur-PK-AsadNeural`/`UzmaNeural` vs. Google Cloud TTS `ur-IN-Wavenet` evaluated in G3 Spike 2; [urdu-speech-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/urdu-speech-provider-evaluation.md)). |
| **Audio Delivery & Playback** | In-memory playback; zero disk persistence. | Local TTS uses `BreakIterator` chunking; Cloud TTS plays returned compressed audio (e.g., MP3/Opus) from an **in-memory buffer** via `ExoPlayer`/`MediaPlayer` data source (`ByteArrayDataSource`) — **never** written to disk. Survives rotation (`ViewModel`), stops on feature screen `onStop`, pauses on `ACTION_AUDIO_BECOMING_NOISY`. |
| **Failure & Weak-Network Handling** | Graceful degradation at every stage. | Network drop -> fail fast, preserve original English text. Translation timeout/429/5xx -> bounded timeout, offer manual Retry. Local Urdu voice missing -> **keep translated Urdu text visible for reading**, never silently switch to cloud or English voice, offer explicit alternative (download voice or opt-in Cloud TTS). |
| **Accessibility (TalkBack + RTL)** | Prioritized per PO Decision #7. | Urdu text rendered RTL (`BidiFormatter` / `TEXT_DIRECTION_RTL`), English LTR; `AccessibilityManager.isTouchExplorationEnabled` pauses/ducks TTS when TalkBack focuses transport controls; 200% font scaling; >=48dp targets. |

---

## 2. Revised C4 Architecture Diagrams

### 2.1 Level 1 — System Context (Cloud En->Ur MVP)

```mermaid
flowchart TB
    user["End User<br/>(Person)<br/>Selects English message, confirms cloud consent,<br/>inspects Urdu text, listens to Urdu speech"]

    subgraph device["User Android Device (minSdk 26, targetSdk 36)"]
        host["Host Messaging Client<br/>(:demo-host in Reference Impl)<br/>Owns chat UI & message handoff"]
        feature["Listen2Chat Feature<br/>(:listen-api + :listen-feature)<br/>Consent Gate, Orchestrator, Playback, UI"]
        localTts["Android System TTS Service<br/>(Binder IPC — Offline ur-PK Only)<br/>Zero network egress when local-only"]
        audio["Android Audio & TalkBack<br/>(AudioManager / Accessibility)"]
    end

    subgraph cloud["Listen2Chat Stateless Backend (Google Cloud Run — No DB/Storage)"]
        api["Stateless Translation & Speech Proxy API<br/>TLS, Client Auth, Validation, Rate Limit,<br/>Secret Manager (Zero Content Persistence)"]
    end

    transProv["Cloud Translation Provider<br/>(Primary: Google Cloud Translation NMT v3;<br/>Comparator: Azure Translator / GCP LLM)"]
    speechProv["Optional Cloud Urdu TTS Provider<br/>(Explicitly Selected & Disclosed Only:<br/>Azure Speech ur-PK / GCP TTS)"]

    user -->|"Selects English message & confirms consent"| host
    host -->|"In-process ListenRequest"| feature
    feature -->|"HTTPS / TLS (post-consent only)"| api
    api -->|"Server-side credentials (TLS)"| transProv
    api -.->|"Optional TLS (only if Cloud TTS selected)"| speechProv
    feature -->|"Binder IPC (offline ur-PK, if Local TTS)"| localTts
    feature -->|"AudioFocus & TalkBack arbitration"| audio
    localTts -->|"Audio output"| audio
```

### 2.2 Level 2 — Container Architecture

```mermaid
flowchart LR
    subgraph androidApp["Android Reference Application"]
        demoHost[":demo-host<br/>Mock Chat UI"]
        apiMod[":listen-api<br/>Typed Kotlin Contract"]
        featMod[":listen-feature<br/>Orchestrator, Consent Gate,<br/>Adapters, Playback, Compose UI"]
        prefs[("Jetpack DataStore<br/>Non-content prefs only:<br/>speechRate, speechProviderMode")]
    end

    subgraph cloudRun["Stateless Backend (Google Cloud Run)"]
        edge["HTTPS Ingress & Auth<br/>TLS, Client Auth, Rate Limiter,<br/>4,000-char Input Validator"]
        orchApi["Stateless Orchestration API<br/>Translation & Optional Speech Proxy,<br/>Bounded Timeouts, Single Retry, Redacted Metrics"]
        secrets["Cloud Secret Manager<br/>Provider API Keys / IAM"]
    end

    transVendor["Cloud Translation API<br/>(En -> Ur)"]
    ttsVendor["Cloud Urdu TTS API<br/>(Optional, Disclosed)"]
    androidTts["Android System TTS<br/>(Offline ur-PK)"]

    demoHost --> apiMod
    demoHost -.->|"DI wiring"| featMod
    featMod --> apiMod
    featMod --> prefs
    featMod -->|"HTTPS (post-consent)"| edge
    edge --> orchApi
    orchApi --> secrets
    orchApi --> transVendor
    orchApi -.-> ttsVendor
    featMod -->|"Binder IPC (offline only)"| androidTts
```

### 2.3 Level 3 — Component Architecture (`:listen-feature`)

```mermaid
flowchart TB
    adapter["Message Action Adapter<br/>Validates En text <= 4,000 chars,<br/>creates UUIDv4 correlationId"]
    ui["Accessible Listening UI<br/>Per-message consent dialog,<br/>Original (LTR) / Urdu (RTL) labels,<br/>TalkBack & 200% font scale"]
    orch["Listening Orchestrator<br/>Single-active-session state machine,<br/>Job cancellation, RAM cleanup"]
    gate["Privacy & Consent Gate<br/>Per-message consent for cloud translation<br/>(+ cloud TTS if active); blocks host-restricted<br/>& undisclosed Android network voices"]
    trans["TranslationProvider (Client Adapter)<br/>Calls Stateless Backend API over TLS<br/>with Idempotency-Key & Cache(null)"]
    speech["SpeechProvider (Abstraction)<br/>1) LocalAndroidTtsProvider (offline ur-PK)<br/>2) CloudUrduTtsProvider (in-memory audio)"]
    playback["Playback Controller<br/>Play/Pause/Resume/Replay/Stop,<br/>AudioFocus, BecomingNoisy, TalkBack"]
    prefs["Preference Store<br/>speechRate, speechProviderMode<br/>(zero message content or chatIds)"]
    obs["RedactedLogger<br/>Allowlist-only non-content telemetry"]

    adapter --> orch
    ui <--> orch
    orch --> gate
    orch --> trans
    orch --> speech
    orch --> playback
    orch --> prefs
    orch --> obs
    gate -.->|"Consent token"| trans
    gate -.->|"Provider & offline policy"| speech
    speech --> playback
```

---

## 3. Revised Sequence Diagrams

### 3.1 Cloud English-to-Urdu Translate & Listen (With Per-Message Consent)

```mermaid
sequenceDiagram
    actor User
    participant Host as Demo Host (:demo-host)
    participant Orch as Listening Orchestrator
    participant Gate as Privacy & Consent Gate
    participant API as Stateless Backend (Cloud Run)
    participant Trans as Cloud Translation Provider
    participant Speech as SpeechProvider (Local or Cloud)
    participant Play as Playback Controller

    User->>Host: Select English message -> "Translate and listen"
    Host->>Orch: start(ListenRequest[text, en->ur-PK, correlationId, hostPolicy])
    Orch->>Orch: Validate <= 4,000 chars & cancel prior session
    Orch->>Gate: checkConsentRequired(speechMode, hostPolicy)
    alt hostPolicy.remoteProcessingAllowed == false
        Gate-->>Orch: PolicyBlocked
        Orch-->>User: Explain cloud translation is disabled for this chat
    else Permitted
        Gate-->>User: Show per-message consent dialog (names cloud translation [+ cloud TTS if active])
        User->>Gate: Confirm
        Orch->>API: POST /v1/translate (TLS, auth, Idempotency-Key, text)
        API->>Trans: Translate En -> Ur (server-side credentials, 3s timeout)
        Trans-->>API: Urdu text
        API-->>Orch: 200 OK { translatedText } (discarded from backend RAM)
        Orch-->>User: Display labelled Original (EN) + Translated (UR RTL)
        alt Local Offline Android ur-PK TTS selected
            Orch->>Speech: synthesizeLocal(urduText, offlineOnly=true)
            Speech-->>Play: Chunked utterances (in-memory)
        else Disclosed Cloud Urdu TTS selected
            Orch->>API: POST /v1/synthesize (TLS, Urdu text)
            API-->>Speech: Compressed audio bytes (in-memory ByteArrayDataSource)
            Speech-->>Play: Audio buffer ready
        end
        Play-->>User: Audible Urdu speech playback
        Note over Orch: On stop / screen onStop -> discard original, Urdu text & audio buffer
    end
```

### 3.2 Translation Failure or Network Disconnection

```mermaid
sequenceDiagram
    actor User
    participant Orch as Listening Orchestrator
    participant API as Stateless Backend (Cloud Run)

    User->>Orch: Confirm per-message consent
    Orch->>API: POST /v1/translate (connect 2s, total 5s timeout)
    API-->>Orch: NetworkError / Timeout / 429 / 503
    Orch->>Orch: Log redacted failure metric (zero text content)
    Orch-->>User: Show accessible error + Retry button<br/>Original English text preserved intact
```

### 3.3 Unavailable Local Urdu Voice (Graceful Fallback)

```mermaid
sequenceDiagram
    actor User
    participant Orch as Listening Orchestrator
    participant Speech as LocalAndroidTtsProvider

    Note over Orch: Urdu translation already succeeded and is displayed
    Orch->>Speech: checkCapability(ur-PK, offlineOnly=true)
    Speech-->>Orch: VoiceUnavailable (no offline ur-PK voice installed)
    Orch-->>User: Keep translated Urdu text visible for reading.<br/>Show clear choice: "Install Offline Urdu Voice"<br/>OR "Play with Cloud Urdu Voice" (explicit disclosure)
    Note over Speech: Never silently switch to English or undisclosed network TTS
```

---

## 4. Revised Repository Structure (Still Deferred Until Architecture Approval)

```text
listen2chat/
├── docs/
│   ├── requirements/requirements-matrix.md
│   ├── architecture/
│   │   ├── architecture-review.md
│   │   ├── scalability-and-reliability.md
│   │   └── architecture-change-log.md
│   ├── research/
│   │   ├── translation-provider-evaluation.md
│   │   └── urdu-speech-provider-evaluation.md
│   ├── adr/ (README.md + ADR-001..008)
│   ├── privacy/threat-model.md
│   └── roadmap/development-plan.md
├── android/                             # Created only after G2 approval (G3/G4)
│   ├── listen-api/                      # Host-to-feature contract
│   ├── listen-feature/                  # Feature logic, Consent Gate, Providers, UI
│   └── demo-host/                       # Isolated mock chat harness
└── backend/                             # Created only after G2 approval (G3 Spike 3 / G4)
    └── translation-proxy/               # Single stateless Cloud Run service (no DB/queues)
```

*(Note: `backend/translation-proxy/` is promoted from "optional-backend" to a narrow MVP requirement because cloud translation is now the default MVP path and provider secrets must never be embedded in the Android client.)*

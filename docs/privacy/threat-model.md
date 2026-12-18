# Listen2Chat — Privacy & Security Threat Model (Revised Cloud En->Ur MVP)

> **Revision**: v2.0 (Prompt 02 — Cloud-Based English-to-Urdu Translation MVP)
> **Critical Privacy Honesty Statement**: Because the MVP intentionally transmits selected message text to a cloud translation provider (and optionally a cloud speech provider), **end-to-end encryption (E2EE) does NOT protect message text after the host/user deliberately sends it to the cloud service**. Listen2Chat must communicate this honestly and enforce strict transient processing, per-message consent, and zero retention.

---

## 1. Protected Assets

| Asset ID | Asset | Sensitivity | Lifecycle & Retention Policy |
|---|---|---|---|
| **A1** | Selected English message plaintext | **Critical (Private Communication)** | Ephemeral RAM only on Android & stateless backend; discarded immediately after response/session end or screen `onStop`. |
| **A2** | Translated Urdu text | **Critical (Derived Private Communication)** | Ephemeral RAM only; displayed for inspection; discarded on stop/screen `onStop`. |
| **A3** | Synthesized Urdu speech audio | **Critical (Spoken Private Communication)** | Transient playback only (chunked local TTS or in-memory audio buffer); never saved to disk. |
| **A4** | Cloud provider API keys / service-account credentials | **Critical (Billing & Access Security)** | Strictly server-side in Cloud Secret Manager / IAM; **zero** credentials in Android APK. |
| **A5** | Correlation & idempotency IDs | **Medium (Linkability Risk)** | Random UUIDv4 per request; never derived from host `messageId`, `chatId`, or user identity. |

*(Note: Per Product Owner Decision #6, FR-15 per-chat preferences are deferred, so **zero chat identifiers** are stored in the feature.)*

---

## 2. Trust Boundaries & Verified Provider Privacy Distinctions

1. **TB-1 (Host App <-> Listen2Chat Feature `:listen-api`)**: In-process typed handoff. Feature receives minimum text + `HostPrivacyPolicy`; never accesses host storage or WhatsApp internals.
2. **TB-2 (Android App <-> Stateless Backend API — Public Internet / TLS)**: **Major Privacy Boundary.** Crossed only after explicit per-message user consent and `HostPrivacyPolicy.remoteProcessingAllowed == true`. Exits host E2EE.
3. **TB-3 (Stateless Backend API <-> External Cloud Translation / Speech Providers — TLS)**: Provider data-handling claims must distinguish **six separate dimensions** based on official documentation:
   - **No Persistent Storage**: Google Cloud Translation documents text is held briefly in-memory and not stored persistently; Google Cloud TTS is documented as *stateless and resourceless*; Azure AI Translator documents a *"No-Trace"* policy (no persistent storage).
   - **Temporary Processing**: All cloud providers necessarily hold message text in transient server memory while computing the translation or audio output. Never claim "data is never processed."
   - **Provider Operational / Audit Logs**: Cloud platforms generate operational/billing metadata (request counts, status codes, character counts) and optional audit logs (e.g., GCP Data Access audit logs are disabled by default).
   - **Our Own Backend Logs**: `backend/translation-proxy` on Cloud Run disables HTTP request/response body logging and emits only allowlisted non-content fields (`ADR-008`).
   - **Data Residency**: Google Cloud Translation's default global endpoint (`translate.googleapis.com`) routes globally; multi-regional endpoints (`translate-eu.googleapis.com`, `translate-us.googleapis.com`) restrict processing to EU or US (no Pakistan-local GCP/Azure residency endpoint exists).
   - **Model Training Policies**: Google Cloud Translation, Google Cloud TTS, and Azure AI Translator document by default that API payloads are **not** used to train models. *(Amazon Translate requires an explicit AWS Organizations AI opt-out policy.)*
4. **TB-4 (Android App <-> System / Third-Party Android TTS Engine — Binder IPC)**: Active when using local Android TTS. Plaintext Urdu crosses Binder IPC to the device's default TTS engine; must block undisclosed `isNetworkConnectionRequired == true` voices.
5. **TB-5 (Android App <-> OS UI, Audio & Lifecycle Services)**: `SavedStateHandle`, `Intent` extras, Recents thumbnails, Autofill/ContentCapture, clipboard, HTTP disk cache, and loudspeaker routing (`ACTION_AUDIO_BECOMING_NOISY`).
6. **TB-6 (Client & Backend Diagnostics <-> Logging / Telemetry / Crash Reporting)**: Must never contain A1, A2, A3, or raw exception messages embedding input text.

---

## 2.1 Backend Security & Demo-Host Authentication Model (Cloud Run)

- **Provider Credentials Strictly Server-Side**: Google/Azure API keys and service-account credentials live exclusively in **Cloud Secret Manager** accessed by a dedicated least-privilege Cloud Run **IAM Service Account**. **Zero permanent secrets or API keys may ever be compiled into the Android APK.**
- **Play Integrity Clarification**: **Google Play Integrity API is NOT user authentication.** It is an *app and device attestation signal* verifying that a request originates from an unmodified binary on a genuine Android device. It must never be described or relied upon as a substitute for user identity/authentication.
- **Simplest Defensible Approach for the Isolated `:demo-host` (No Unnecessary Identity Infrastructure)**:
  - Do **not** build user-account databases, OAuth servers, or Firebase Auth solely for `:demo-host`.
  - **During G3 & Developer Testing**: Protect the Cloud Run service via either (a) **Cloud Run IAM invoker authentication** (`gcloud auth print-identity-token`, non-public service) OR (b) a **rotatable, short-lived developer bearer token** entered at runtime in the demo host debug settings (never hardcoded in source/APK).
  - **If Distributed to External Testers**: Add **Play Integrity API strictly as an anti-abuse / app-attestation check** on top of per-client rate limiting. *(In a real native host integration, the host platform's existing authenticated session handles user auth at its own edge.)*
  - **Defense-in-Depth Abuse & Billing Controls**: Hard `4,000`-char request size limit, strict UTF-8 validation, per-IP / per-token token-bucket rate limiter, bounded timeouts (`3.0 s` upstream), single jittered retry, and **hard GCP/Azure daily/monthly quota caps + billing alerts**.

---

## 3. Consent Architecture: Local Speech vs. Cloud Speech

Per Prompt 02 §6 and Product Owner Decisions #3 & #4:

1. **Per-Message Consent (Initial MVP)**:
   - User selects an English message -> taps *Translate and listen*.
   - **Privacy & Consent Gate** displays a concise, TalkBack-accessible confirmation dialog before any network call.
2. **Single Consent Scope (Cloud Translation + Speech Path Differentiation)**:
   - **When Local Offline Android Urdu TTS is selected**: Disclosure explicitly states: *"Your selected message will be sent securely to a cloud translation service to translate it into Urdu. Speech will be played offline on your device. No message text is saved."*
   - **When Cloud Urdu TTS is explicitly selected**: A **single unified per-message consent** covers both cloud steps and explicitly discloses **both**: *"Your selected message will be sent securely to cloud services for English-to-Urdu translation and Urdu speech generation. No message text or audio is saved."*
   - **Why one unified consent (when Cloud TTS is active) rather than two consecutive popups**: Requiring two back-to-back modal confirmations for a single "Translate and listen" tap creates severe accessibility friction (especially for users with limited reading proficiency or TalkBack users) without adding meaningful privacy choice—provided the single dialog transparently discloses both cloud steps and allows switching to local offline speech.
   - **Exception (Fallback Escalation)**: If the user consented to *Cloud Translation + Local Offline Speech*, and local offline `ur-PK` voice turns out to be unavailable, Listen2Chat **must NOT silently invoke Cloud TTS**—it must display the translated Urdu text and ask for a separate explicit confirmation before sending the Urdu text to a Cloud TTS provider.

---

## 4. Threats, Attack Paths & Mitigations

| ID | Threat / Attack Path | Boundary | Severity | Mitigation | Residual Risk |
|---|---|---|---|---|---|
| **T-01** | **Unconsented Cloud Egress / E2EE Violation**: App sends message text before user confirms, or translates messages from restricted/disappearing chats. | TB-2 | **Critical** | Enforce `Privacy & Consent Gate` in `ListeningOrchestrator` before `TranslationProvider` can be invoked; require `HostPrivacyPolicy.remoteProcessingAllowed == true`; verify zero pre-consent egress via unit tests & `mitmproxy`. | Sender of an E2EE message is unaware the recipient chose cloud translation (inherent to any client-initiated cloud translation; must be evaluated by host platform before native adoption). |
| **T-02** | **Provider Credential Leakage in Android APK**: Embedding Google/Azure API keys in client code leads to extraction and billing abuse. | TB-2 / TB-3 | **Critical** | All translation & cloud TTS keys live strictly in Cloud Run Secret Manager accessed via least-privilege IAM. Zero permanent secrets in APK; enforce APK secret scanning in CI. | Abuse of the demo backend endpoint itself (mitigated by non-public Cloud Run IAM or runtime-entered rotatable demo token, per-client rate limits, optional Play Integrity app attestation for external builds, and hard billing caps). |
| **T-03** | **Backend Message / Audio Persistence or Request Logging**: Cloud Run ingress logs, HTTP middleware, or error trackers accidentally log JSON request bodies containing A1/A2 or cache A3 audio. | TB-2 / TB-6 | **Critical** | Zero database/storage buckets attached to backend; disable HTTP request/response body logging at ingress & framework layers; allowlist-only structured logs (`RedactedLogger`, ADR-008); automated canary-string test against backend logs. | Cloud platform network-level diagnostic errors (mitigated by TLS and GCP/Azure enterprise data-processing terms). |
| **T-04** | **Vendor Retention or Model Training on Private Messages**: Cloud provider logs or trains on user chat text. | TB-3 | **High** | Select providers with contractual default zero-retention & no-training terms (Google Cloud Translation / Azure AI Translator "No-Trace"); reject default Amazon Translate without explicit AWS AI opt-out; document provider DPA review as a pre-production gate. | Reliance on vendor compliance with published DPA/terms. |
| **T-05** | **Silent Cloud Egress via Android TTS "Network Voices"**: Local-only speech mode silently invokes a cloud-backed Android TTS voice (`isNetworkConnectionRequired == true`). | TB-4 | **High** | Hard-filter `LocalAndroidTtsProvider` to `!voice.isNetworkConnectionRequired && !voice.features.contains(KEY_FEATURE_NOT_INSTALLED)`. Cloud TTS is strictly a separate, explicitly disclosed `SpeechProvider`. | Third-party installed TTS app ignoring offline flag (mitigated by inspecting/warning on non-system `tts.defaultEngine`). |
| **T-06** | **Disk Persistence via Temp Audio, HTTP Cache, or `SavedStateHandle`**: `synthesizeToFile()`, `OkHttp` disk cache, `allowBackup`, or process-death bundles persist A1/A2/A3 on device storage. | TB-5 | **High** | Ban `synthesizeToFile()` (use in-memory chunking or in-memory `ByteArrayDataSource` for cloud audio); `OkHttp` `Cache(null)`; `android:allowBackup="false"`; never store text in `SavedStateHandle`/`Intent` extras; clear RAM buffers on `onStop`. | Active-session RAM dump on a rooted device. |
| **T-07** | **UI / Clipboard / Recents / Speaker Leakage**: Translated Urdu text appears in Recents thumbnails, ContentCapture, or broadcasts over loudspeaker when Bluetooth disconnects. | TB-5 | **Medium** | Apply `FLAG_SECURE` on listening UI; set `importantForAutofill = NO` & `importantForContentCapture = NO`; pause playback immediately on `ACTION_AUDIO_BECOMING_NOISY`. | Shoulder-surfing while screen is visible. |
| **T-08** | **Cost Amplification / Oversized Payload DoS**: Malicious/buggy client sends huge payloads or rapid-fire requests to exhaust cloud translation/TTS budget. | TB-1 / TB-2 | **High** | Hard `4,000`-char validation cap on client & backend; single-flight client `Job` cancellation + `Idempotency-Key`; backend per-client token-bucket rate limiter + hard cloud project quota/budget caps. | Distributed abuse across many devices if backend is publicly exposed without host auth. |
| **T-09** | **Unauthorized WhatsApp Access / Impersonation**: Hooking WhatsApp internals or using `AccessibilityService` to scrape chats. | TB-1 | **Critical (Policy)** | Strictly prohibited. Isolated `:demo-host` with synthetic test messages only; zero `AccessibilityService` in manifest. | None. |

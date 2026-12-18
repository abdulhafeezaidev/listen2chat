# ADR-003: Host-to-Feature Message Handoff Contract and Minimum Payload

- **Status**: `Proposed (Revised v2.0 — incorporates Product Owner Decisions #1, #5, #6)`
- **Date**: 2026-12-18 (v1.0 initial; v2.0 revised for Cloud En->Ur MVP)
- **Related Requirements**: FR-01, FR-02, FR-15, NFR-05, NFR-06, NFR-07

## Historical Baseline (v1.0)
v1.0 established the in-process `:listen-api` Kotlin contract (`ListenRequest`) with a `4,000`-char cap, zero `Intent` extra / `SavedStateHandle` text passing, and a recommendation to exclude `chatId`. **All core v1.0 boundary decisions remain valid and are retained.**

## v2.0 Revisions
1. **MVP Scope Alignment**: `ListenRequest` defaults to English -> Urdu (Pakistan) (`sourceLang = "en"`, `targetLang = "ur-PK"`) for the initial MVP while keeping typed language fields extensible for future phases.
2. **Zero Chat Identifiers (Product Owner Decision #6)**: Formally confirms deferring FR-15 (per-chat preferences) and prohibits including `chatId`, `messageId`, or `senderId` in `ListenRequest` or `PreferenceStore`.
3. **Android SDK Target Validated (Product Owner Decision #1)**:
   - `minSdk = 26` (provisional, Android 8.0).
   - `targetSdk = 36` (Android 16) — updated from v1.0's API 35 suggestion because Google Play mandated API 36 as of August 31, 2026 for new apps and updates (`android-36` confirmed installed in local SDK).
4. **Lifecycle Contract (Product Owner Decision #5)**: Playback survives configuration changes/rotation (`ViewModel`-scoped) and stops cleanly when the feature screen stops (`onStop`), clearing transient text and audio from RAM.

## Decision (v2.0)
Retain the in-process typed `:listen-api` contract (`ListenRequest(selectedText, sourceLang, targetLang, correlationId, idempotencyKey, hostPolicy)`), enforce the `4,000`-char cap and UTF-16 validation, exclude all host chat/message identifiers, and target `minSdk = 26` / `targetSdk = 36`.

## Consequences
- **Positive**: Clean compile-time separation between `:demo-host` and `:listen-feature`; zero OS task-state serialization of message plaintext; Play Store target-SDK compliant.
- **Negative**: No message persistence across OS process death (intentional privacy trade-off).

## Privacy & Security Implications
- Enforces strict data minimization at TB-1; `hostPolicy.remoteProcessingAllowed` allows a host platform to hard-block cloud translation for disappearing/restricted chats without exposing chat metadata.

## Conditions That Trigger Reconsideration
- Future promotion of FR-14 (multi-message sequential reading) or host-platform adoption requiring a cross-process IPC boundary.

# Listen2Chat

> **Accessible English-to-Urdu Chat Translation & Speech Playback for Android**

Listen2Chat is a privacy-first, modular assistive feature designed to let Android messaging users translate incoming English chat messages into natural Pakistani Urdu (`ur-PK`) and listen to them with clear speech playback — without persisting message content on device or in the cloud.

## Architecture Overview

Listen2Chat follows a 3-module Android client + thin stateless cloud proxy architecture documented in `docs/adr/` and `docs/architecture/`:

- **`android/listen-api`** — Minimal host-to-feature contract (`ADR-003`), session state machine, and provider interfaces (`ADR-006`, `ADR-007`).
- **`android/listen-feature`** — Per-message privacy consent gate, allowlist-only `RedactedLogger` (`ADR-008`), and Urdu utterance chunker (`ADR-001`).
- **`android/demo-host`** — Synthetic Pakistani-context chat host for integration, accessibility, and TalkBack verification.
- **`backend/translation-proxy`** — Stateless FastAPI service targeting Google Cloud Run (`ADR-002`, `ADR-004`, `ADR-005`) with zero persistence, `Server-Timing` instrumentation, sliding-window rate limiting, and optional explicitly disclosed Cloud Urdu TTS.
- **`experiments/`** — G3 feasibility spikes comparing English-to-Urdu cloud translation providers (`g3-spike1-translation`) and Urdu TTS synthesis/chunking (`g3-spike2-speech`).

## Privacy & Security Invariants

1. **Zero Content Persistence (`ADR-004`)**: Neither source English text, translated Urdu text, nor synthesized audio bytes are written to databases, caches, or disk.
2. **Allowlist-Only Telemetry (`ADR-008`)**: Both Android and Cloud Run backend emit strictly typed, non-content operational metrics verified by automated canary-string redaction tests.
3. **Explicit Per-Message Consent**: No chat text leaves the device until the user explicitly triggers and confirms the translation/speech action.
4. **No Undisclosed Network TTS (`ADR-007`)**: Offline Android `ur-PK` voices are preferred; Cloud Urdu TTS is only invoked when explicitly selected and disclosed.

## Quickstart

### Run All Python Test Suites (Backend + G3 Spikes)

```bash
pytest -v
```

### Run Backend Locally (Mock Provider Mode)

```bash
cd backend/translation-proxy
uvicorn app.main:app --reload --port 8080
```

## Documentation

- [Development Plan & Gated Roadmap](docs/roadmap/development-plan.md)
- [Architecture Decision Records (ADR-001 – ADR-008)](docs/adr/README.md)
- [Requirements Matrix](docs/requirements/requirements-matrix.md)
- [Privacy Threat Model](docs/privacy/threat-model.md)
- [Scalability & Reliability Plan](docs/architecture/scalability-and-reliability.md)

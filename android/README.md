# Listen2Chat Android Modules (`minSdk 26`, `targetSdk 36`)

Implements the 3-module reference architecture specified in `docs/roadmap/development-plan.md` and `ADR-003`:

- **`:listen-api`** — Host-to-feature message handoff contract, `ListenSessionState` state machine, and `TranslationProvider` / `SpeechProvider` interfaces.
- **`:listen-feature`** — Per-message privacy consent gate, allowlist-only `RedactedLogger` (`ADR-008`), and `UrduTextChunker` (`ADR-001`).
- **`:demo-host`** — Synthetic Pakistani-context chat message catalog for testing without personal conversations.

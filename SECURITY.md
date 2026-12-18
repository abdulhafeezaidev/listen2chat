# Security & Privacy Policy

Listen2Chat handles user-selected chat messages in transit and treats message confidentiality as a first-class engineering invariant.

## Core Privacy Guarantees

- **Zero Message Persistence (`ADR-004`)**: `backend/translation-proxy` is strictly stateless. It has no database, no persistent disk cache, and sets `Cache-Control: no-store` on all translation and speech responses.
- **Zero Content Logging (`ADR-008`)**: All structured logs pass through `RedactedLogger`, which drops any field outside the strict observability allowlist (`correlationId`, `status`, `errorCategory`, `charLengthBucket`, latency buckets, and provider metadata).
- **Canary-String CI Gate**: Automated tests inject unique canary tokens (e.g., `L2C_CANARY_*`) into translation, speech, validation, and error paths and assert **0 occurrences** across all captured logs, metrics, and HTTP error bodies.
- **No Embedded Provider Secrets**: Upstream translation/TTS credentials live exclusively in Google Cloud Secret Manager (or local `.env` files ignored by `.gitignore`) and are never embedded in the Android APK.

## Reporting a Vulnerability

If you discover a security issue or privacy regression (including any path where user text could leak into logs, crash reports, or caches):

1. **Do not** open a public issue with exploit details or real user message data.
2. Reproduce the issue using **synthetic test data only**.
3. Report the finding privately to the repository maintainer with steps to reproduce and affected module(s).

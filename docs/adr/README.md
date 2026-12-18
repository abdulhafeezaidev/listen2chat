# Listen2Chat — Architecture Decision Records (ADRs)

This directory tracks key engineering decisions for Listen2Chat. Per `Listen2Chat_System_Design_Architecture.pdf` §15, every ADR documents **Context**, **Options Considered**, **Decision**, **Consequences**, **Privacy & Security Implications**, and **Conditions That Trigger Reconsideration**.

**Historical Preservation Rule**: When a decision changes (such as the v2.0 Cloud-Based English-to-Urdu MVP pivot), prior reasoning is preserved and clearly marked as superseded rather than deleted.

## ADR Index (Revised v2.0)

| ADR | Title | Status | v2.0 Revision Note |
|---|---|---|---|
| [ADR-001](file:///D:/03_Projects/listen2chat/docs/adr/ADR-001-local-first-speech-vs-remote-tts.md) | Local-First Speech vs. Disclosed Cloud Urdu TTS (and Pause/Resume) | `Proposed (Revised v2.0)` | Retains local offline `ur-PK` + chunking; adds explicitly selected & disclosed Cloud Urdu TTS (`ur-PK` Azure / `ur-IN` GCP) for G3 Spike 2. |
| [ADR-002](file:///D:/03_Projects/listen2chat/docs/adr/ADR-002-local-vs-remote-translation.md) | Local vs. Cloud Translation (English-to-Urdu MVP) | `Proposed (Supersedes v1.0 Local-First)` | **Superseded v1.0 local-first default**: MVP now uses cloud-based En->Ur translation behind stateless backend. |
| [ADR-003](file:///D:/03_Projects/listen2chat/docs/adr/ADR-003-host-to-feature-message-handoff-contract.md) | Host-to-Feature Message Handoff Contract and Minimum Payload | `Proposed (Revised v2.0)` | Scoped to English->Urdu MVP; confirms zero `chatId` storage (PO Decision #6) & `targetSdk = 36`. |
| [ADR-004](file:///D:/03_Projects/listen2chat/docs/adr/ADR-004-message-content-retention-policy.md) | Message-Content Retention and Diagnostics Policy | `Proposed (Revised v2.0)` | Extended to enforce zero persistence across both Android client and stateless Cloud Run backend. |
| [ADR-005](file:///D:/03_Projects/listen2chat/docs/adr/ADR-005-sync-vs-async-translation.md) | Synchronous vs. Asynchronous Translation | `Proposed (Revised v2.0)` | Applies directly to MVP stateless Cloud Run translation proxy (synchronous HTTPS; zero queues/DB). |
| [ADR-006](file:///D:/03_Projects/listen2chat/docs/adr/ADR-006-translation-provider-abstraction.md) | Translation-Provider Abstraction and Fallback Behavior | `Proposed (Revised v2.0)` | Updated for cloud-primary En->Ur providers (GCP NMT v3, GCP LLM, Azure Translator) behind backend adapter. |
| [ADR-007](file:///D:/03_Projects/listen2chat/docs/adr/ADR-007-speech-provider-abstraction-and-capability-model.md) | Speech-Provider Abstraction and Urdu (`ur-PK`) Capability Model | `Proposed (Revised v2.0)` | Decouples local Android `ur-PK` TTS from disclosed Cloud Urdu TTS; blocks undisclosed Android network voices. |
| [ADR-008](file:///D:/03_Projects/listen2chat/docs/adr/ADR-008-logging-and-telemetry-redaction.md) | Logging, Observability Schema, and Telemetry Redaction Policy | `Proposed (Revised v2.0)` | Extended to cover Cloud Run backend ingress/application logging and 9 measurable performance metrics. |

## Related Research Documents
- [cost-model-validation.md](file:///D:/03_Projects/listen2chat/docs/research/cost-model-validation.md)
- [translation-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/translation-provider-evaluation.md)
- [urdu-speech-provider-evaluation.md](file:///D:/03_Projects/listen2chat/docs/research/urdu-speech-provider-evaluation.md)
- [architecture-change-log.md](file:///D:/03_Projects/listen2chat/docs/architecture/architecture-change-log.md)

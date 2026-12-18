# Listen2Chat Translation & Speech Proxy (`backend/translation-proxy`)

Stateless FastAPI proxy designed for Google Cloud Run (`ADR-002`, `ADR-004`, `ADR-005`, `ADR-008`).

## Endpoints

- `GET /healthz` — Liveness probe.
- `GET /readyz` — Readiness probe and active provider capabilities (non-PII).
- `POST /v1/translate` — Synchronous English-to-Urdu translation requiring `consentConfirmed: true`.
- `POST /v1/speech/synthesize` — Explicitly disclosed Cloud Urdu TTS requiring `cloudTtsConsentConfirmed: true`.

## Local Development

```bash
cd backend/translation-proxy
uvicorn app.main:app --reload --port 8080 --no-access-log
```

## Privacy Controls

- `--no-access-log` prevents raw HTTP request metadata from leaking into stdout.
- All responses set `Cache-Control: no-store`.
- `RedactedLogger` drops any field outside the ADR-008 observability allowlist.

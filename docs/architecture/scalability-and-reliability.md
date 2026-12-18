# Listen2Chat — Performance, Reliability & Scalability Methodology (Revised Cloud MVP)

> **Important Distinction**: Listen2Chat makes **no hypothetical billion-user claims**. All performance targets will be established from **measured baselines on real Android devices and real mobile networks** in G3 Spikes 1–4. Free-tier quotas are used strictly for G3 testing and are never assumed for production capacity.

---

## 1. Measurable Performance Metrics (Complete End-to-End Stage Breakdown)

Every benchmark run in G3 and G5 must instrument **8 separated latency stages** plus **4 aggregate/reliability metrics**, explicitly isolating model/provider inference from mobile network transfer, backend overhead, and Android audio startup. **No achieved performance results are invented**; all baselines are measured on real hardware in G3.

### A. Separated Latency Stages (Client & Backend Span Breakdown)

| Stage | Definition | Measurement Point |
|---|---|---|
| **1. Android Request Preparation** | User confirms consent → JSON payload validation, serialization, and HTTP request dispatch on device. | Client monotonic clock (`SystemClock.elapsedRealtime()`). |
| **2. Network Upload** | Client dispatch → Backend ingress receipt (includes TLS handshake on cold connections + cellular uplink). | Derived: `BackendIngress - ClientDispatch` (or OkHttp `EventListener` `requestHeadersEnd`/`requestBodyEnd`). |
| **3. Backend Processing (Non-Provider)** | Cloud Run ingress → auth check, 4,000-char validation, rate-limit check → upstream provider call dispatch (plus response formatting). | Backend high-resolution monotonic timer (`System.nanoTime()` / `perf_counter()`). |
| **4. Provider Translation Latency** | Isolated upstream translation API inference time (Google NMT / Google LLM / Azure Translator). | Backend timer wrapping strictly the upstream provider HTTP/gRPC call. |
| **5. Translation Response Transfer** | Backend response write → Android client receipt and JSON parsing of Urdu text. | OkHttp `EventListener` (`responseHeadersStart` → `responseBodyEnd`). |
| **6. Speech Synthesis Latency** | Urdu text ready → speech synthesis complete/first chunk ready (Local Android TTS engine init/synthesis OR Backend Cloud TTS upstream call). | Client `SpeechProvider` timer + Backend Cloud TTS upstream timer. |
| **7. Audio Download (Cloud TTS Only)** | Backend Cloud TTS audio response write → Android in-memory `ByteArrayDataSource` buffer ready (30–80 KB compressed MP3/Opus). *`0 ms` for Local Android TTS.* | OkHttp `EventListener` on `/v1/synthesize`. |
| **8. Audio Startup Latency** | Speech/buffer ready → `AudioFocusRequest` granted + first audible frame (`UtteranceProgressListener.onStart` or `ExoPlayer` `STATE_READY` + `isPlaying`). | Client monotonic clock. |

### B. Aggregate UX, Reliability & Unit-Cost Metrics

| Metric | Definition |
|---|---|
| **Time to First Audio (TTFA)** | Sum of Stages 1–8: elapsed time from **user confirming consent** → first audible Urdu speech frame. |
| **End-to-End Time** | Elapsed time from user tapping *Translate and listen* (tracking human consent-reading time separately) → playback start & completion. |
| **Error Rate & Provider Availability** | Failure percentage by category (`OFFLINE`, `TIMEOUT`, `RATE_LIMITED`, `PROVIDER_5XX`, `VOICE_UNAVAILABLE`, `CANCELLED`); availability = successful / non-cancelled requests. |
| **Cost per 1,000 Messages** | Verified Pay-As-You-Go API + Cloud Run cost computed from **measured** input/output char lengths ([cost-model-validation.md](file:///D:/03_Projects/listen2chat/docs/research/cost-model-validation.md)). |
| **Concurrent Request Behavior** | p50/p95/p99 latency, error rate, and Cloud Run cold-start (`min-instances=0` vs. `1`) under 1, 10, and 50 concurrent staging requests. |

### C. p50, p95, and p99 Measurement Methodology
- **Sample Size**:
  - *Interactive Device Benchmarks (G3 Spikes 1–3)*: Minimum **50 measured runs per condition** (after discarding or separately recording cold-start run #1) for stable **p50** and **p95** estimates; **>=200 runs** in automated backend/staging load tests (k6/Locust) before reporting **p99** (since p99 on <100 samples merely reflects the single worst outlier).
- **Percentile Calculation**: Compute exact nearest-rank / linear-interpolated percentiles on raw millisecond arrays (never average percentiles across buckets or devices).
- **Cold vs. Warm Separation**: Always report **cold-start** metrics separately from **warm** metrics for: (1) Android `TextToSpeech` `OnInitListener` cold init, (2) TLS cold handshake vs. HTTP/2 keep-alive, and (3) Cloud Run `min-instances=0` cold container start vs. warm container.
- **Clock Skew Prevention**: Never subtract raw wall-clock timestamps across Android and Cloud Run to measure network latency; use **client-side OkHttp `EventListener` milestones** combined with **server-reported `Server-Timing` durations** (non-content milliseconds only) to isolate upload/download from backend and provider time accurately.

---

## 2. Real-Device & Weak-Network Benchmark Plan

### Hardware & Environment Matrix
- **Device 1 (Primary Mid-Range)**: **Samsung Galaxy A52s** (also verifies Samsung TTS vs. Google Speech Services behavior).
- **Device 2 (Lower-End Baseline)**: At least one lower-end Android device (2–4 GB RAM, `minSdk 26+`) to catch memory pressure, cold TTS init stalls, and UI frame drops.
- **Network Conditions**:
  1. **Stable Wi-Fi** (baseline low RTT, high bandwidth).
  2. **Standard 4G/LTE mobile data** (real cellular jitter).
  3. **Weak Network Simulation** (throttled ~3G / high latency `300–600 ms` RTT, `250–500 kbps` downlink, 2–5% packet loss, plus mid-flight airplane-mode drop).
- **Key Weak-Network Comparison**: Measure how much TTFA degrades when downloading **30–80 KB Cloud Urdu TTS audio** vs. sending **<1 KB JSON translation** and speaking via **local offline Android `ur-PK` TTS**.

---

## 3. Reliability, Timeout, Retry & Rate-Limiting Policies

| Layer | Policy | Details |
|---|---|---|
| **Request Validation** | Hard bounds on both client & backend | Non-blank UTF-8 English text; max **`4,000` characters** (`4 KB`); strip invalid UTF-16 surrogates; reject oversized payloads with `400 Bad Request` before calling upstream providers. |
| **Client -> Backend Timeouts** | Bounded interactive limits | Connect timeout: `2.0 s`; read/total timeout: `5.0 s` for translation (and `6.0 s` for optional cloud audio synthesis on weak networks). |
| **Backend -> Provider Timeouts** | Strict upstream budget | Per-attempt timeout: `3.0 s` to Google/Azure Translation or TTS API. |
| **Retry Strategy** | Bounded, idempotent only | Client: max `1` automatic retry on transient socket reset / `502` / `503` / `504` with the same `Idempotency-Key`; never auto-retry `4xx`. Backend: max `1` retry with full jitter (`100–300 ms`) on `5xx` or `429` (only if `Retry-After <= 2 s`). |
| **Duplicate Request Handling** | Single-flight client + idempotency header | Client cancels active coroutine `Job` and increments monotonic `sessionId` on repeated taps; sends UUIDv4 `Idempotency-Key` so network retries do not double-charge upstream providers. |
| **Rate Limiting** | Abuse & billing protection | Per-client token bucket at backend ingress (e.g., burst `5`, sustained `10–15 req/min`) + project-level daily/monthly GCP/Azure budget alerts and hard quota caps returning structured `429`. |
| **Circuit Breaker / Outages** | Fail fast, preserve original text | Open circuit on sustained upstream failures (e.g., >25% over 30s); return structured `503` so client immediately displays readable fallback without hanging. |
| **Audio & Lifecycle Resilience** | Predictable Android behavior | Survive screen rotation (`ViewModel`); stop and release TTS/audio + clear RAM buffers on feature screen `onStop`; pause immediately on `AUDIOFOCUS_LOSS_TRANSIENT` or `ACTION_AUDIO_BECOMING_NOISY`. |

---

## 4. Simplest Secure Backend Scaling Strategy

- **MVP Deployment (Google Cloud Run — Single Stateless Service)**:
  - Autoscales stateless HTTP containers horizontally based on concurrency (e.g., 20–50 concurrent I/O-bound requests per lightweight container).
  - Configure `min-instances = 0` during G3 dev/testing to minimize cost, and measure cold-start latency vs. `min-instances = 1` for live demos/pilots.
  - **Explicitly Prohibited Without Measured Evidence**: Kubernetes, microservices, Redis, Kafka, message queues, or any SQL/NoSQL database.
- **Conditions to Revisit (Future Growth Only)**:
  - Upstream provider P95 consistently exceeds `5–10 s`, or regional bursts exceed provider RPM/CPS quotas by `>2x` for `>5 min`, or multi-provider failover is required due to measured SLA breaches.

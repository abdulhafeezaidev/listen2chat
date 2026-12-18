# Listen2Chat — English-to-Urdu Translation Provider Evaluation

> **Scope**: Cloud-based English (`en`) -> Urdu (Pakistan, `ur-PK` / `ur`) translation for the Listen2Chat MVP.
> **Method**: Based on official provider documentation, pricing pages, and model cards as of 2026. Documented facts are explicitly distinguished from architectural estimates. **No benchmark scores are invented**; all quality and latency hypotheses must be validated empirically in G3 Spike 1.
> **Free-Tier Disclaimer**: Free tiers are useful solely for G3 experimentation and prototyping; **no free tier is recommended as a production guarantee**.

---

## 1. Candidate Comparison Matrix

| Criterion | A. Google Cloud Translation NMT (v2/v3) | B. Google Cloud Translation LLM (v3 `translation-llm`) | C. Gemma-Based Self-Hosted Experiment | D. `Helsinki-NLP/opus-mt-en-ur` (Self-Hosted) | E1. Azure AI Translator (Credible Alternative) | E2. Amazon Translate (Credible Alternative) |
|---|---|---|---|---|---|---|
| **English -> Urdu Support (Documented)** | **Yes** (`en` -> `ur`, GA). | **Yes** (`en` -> `ur`, GA in Cloud Translation v3). | **General multilingual LLM** (not a dedicated En->Ur NMT service; Urdu quality varies by model size/prompting). | **Yes** (dedicated MarianMT `en` -> `ur` model trained on OPUS corpus). | **Yes** (`en` -> `ur`, GA). | **Yes** (`en` -> `ur`, GA). |
| **Informal Chat Quality (Estimate — Validate in G3)** | *Estimate*: Strong baseline for clean/semi-informal English; may translate idioms/slang literally. | *Estimate*: Likely better nuance, tone, and informal chat handling than NMT, but higher risk of verbosity/drift. | *Estimate*: Sensitive to model size (e.g., 4B–27B) and prompt engineering; risk of hallucinations or non-Urdu script drift on short chat messages. | *Estimate*: Trained largely on formal/web OPUS parallel corpora; likely weaker on modern slang, abbreviations, and informal chat. | *Estimate*: Competitive GA neural translation for `en` -> `ur`; worth head-to-head comparison in G3. | *Estimate*: Solid GA neural translation; comparable baseline to NMT. |
| **Latency Profile (Estimate — Measure in G3)** | *Estimate*: Dedicated NMT; typically lowest p50/p95 cloud latency (~150–400 ms server-side). | *Estimate*: Autoregressive LLM decoding; noticeably higher latency and tail variance than NMT. | *Estimate*: Dependent on self-hosted GPU tier, cold starts, and batching; poor cost/latency ratio at low MVP traffic. | *Estimate*: Small CPU/GPU footprint (~300 MB); fast per-sentence inference once warm, but self-hosted cold-start/ops overhead. | *Estimate*: Dedicated NMT; low p50/p95 latency (~150–400 ms server-side). | *Estimate*: Dedicated NMT; low p50/p95 latency (~150–400 ms server-side). |
| **Documented Pricing (Pay-As-You-Go)** | **$20.00 / 1M input chars** (Standard NMT v2/v3). | **$10.00 / 1M input + $10.00 / 1M output chars** (Adaptive Translation is $25 in + $25 out). | Infrastructure cost (GPU VM / managed endpoint); **$0 model royalty**, high idle GPU cost unless scaled. | Infrastructure cost (CPU/GPU container); **$0 model royalty**, ops & scaling overhead. | **$10.00 / 1M chars** (S1 Pay-As-You-Go; billed from char 1 on S1). | **$15.00 / 1M chars** (Standard real-time text). |
| **Documented Free Tier (Dev/Test Only)** | 500,000 chars/month ($10/mo recurring credit for NMT). | **Excluded** from standard NMT free-tier credit. | None for production hosting (*Colab is for experimentation only, never production*). | None for production hosting (*Colab is for experimentation only*). | 2,000,000 chars/month on separate **F0** resource (not combinable with S1). | 2,000,000 chars/month for first 12 months (AWS Free Tier). |
| **Deployment Complexity** | **Low** (managed REST/gRPC API behind thin stateless backend). | **Low** (same Cloud Translation v3 API, different model parameter). | **High** (GPU provisioning, model serving via vLLM/TGI, autoscaling, cold starts, prompt guardrails). | **Medium** (containerized PyTorch/ONNX/CTranslate2 inference, model packaging, autoscaling). | **Low** (managed REST API behind thin stateless backend). | **Low** (managed AWS SDK/REST API behind thin stateless backend). |
| **Availability & Reliability** | Managed GCP enterprise SLA. | Managed GCP enterprise SLA. | Self-managed (depends on your GPU infra & failover). | Self-managed (depends on your container infra). | Managed Azure enterprise SLA. | Managed AWS enterprise SLA. |
| **Licensing & Commercial Use** | Commercial cloud service (GCP ToS). | Commercial cloud service (GCP ToS). | **Gemma 4+**: Apache 2.0 (permissive commercial). **Gemma 2/3**: Gemma Terms of Use (commercial allowed with acceptable-use restrictions). | **Apache 2.0** (permissive commercial use; attribution required). | Commercial cloud service (Microsoft Product Terms). | Commercial cloud service (AWS Service Terms). |
| **Privacy & Data Retention (Documented)** | Transient processing; **not logged/persisted** by default; **not used** to train Google models; TLS + GDPR/SOC/HIPAA (with BAA). | Same GCP Cloud Translation data governance (no training, transient processing). | Full data control **only if self-hosted** on private infra (no third-party LLM vendor egress). | Full data control **if self-hosted** on private infra (no third-party translation vendor egress). | Strict **"No-Trace"** policy by default: in-memory only, zero logs/persistence, **never used** for model training. | Transient processing, **but AWS Terms allow storing a portion for service improvement unless explicitly opted out** via AWS Organizations AI opt-out policy. |
| **Quotas & Rate Limits (Documented)** | High default quotas (e.g., up to 6M chars/min per project on NMT; adjustable). | Subject to LLM backend throughput/project rate limits. | Strictly bounded by provisioned GPU count/VRAM. | Bounded by provisioned CPU/GPU containers. | Per-tier character/minute quotas (F0 throttled; S1 scalable). | Regional TPS/character quotas (adjustable). |

*(Note: Meta's `facebook/nllb-200` was also considered and **rejected** for commercial viability because its weights are licensed under **CC-BY-NC-4.0** (Non-Commercial).)*

---

## 2. Cost Assumptions (Corrected Pay-As-You-Go Math)

Full first-principles cost breakdown (including speech and Cloud Run hosting costs): [cost-model-validation.md](file:///D:/03_Projects/listen2chat/docs/research/cost-model-validation.md).

Assuming an average English chat message of **120 input characters** (`120,000` input chars = `0.12M` per 1,000 messages) and an estimated **~120 Urdu output characters** (actual Urdu output length varies and must be measured in G3 Spike 1) — **gross Pay-As-You-Go list rates, excluding free-tier credits**:

| Monthly Volume | Total Input Chars | Google NMT ($20/1M in) | Google Translation LLM ($10 in + $10 out / 1M) | Azure Translator S1 ($10/1M in) | Amazon Translate ($15/1M in) |
|---|---|---|---|---|---|
| **1,000 messages** | 120,000 (`0.12M`) | **$2.40** | **~$2.40** *(varies w/ output)* | **$1.20** | **$1.80** |
| **10,000 messages** | 1,200,000 (`1.20M`) | **$24.00** *(net $14.00 w/ 500k credit)* | **~$24.00** *(no NMT free credit)* | **$12.00** *(S1 bills from char 1)* | **$18.00** |
| **100,000 messages** | 12,000,000 (`12.00M`) | **$240.00** *(net $230.00 w/ credit)* | **~$240.00** | **$120.00** | **$180.00** |

*Key Cost Finding*: At 100,000 messages/month, managed translation API costs are **$120–$240/month** (with Azure Translator S1 at half the list price of Google NMT). Self-hosting Gemma on a dedicated GPU (~$360–$1,100+/month idle baseline) remains more expensive and operationally complex at MVP volumes, though the 2x price delta between Azure S1 ($1.20/1k) and Google NMT ($2.40/1k) makes head-to-head G3 Spike 1 evaluation commercially important.

---

## 3. Privacy, Operational Logs & Data Residency Implications

1. **E2EE Boundary**: Sending any message text to Google Cloud Translation, Azure AI Translator, or Amazon Translate **exits the host platform's end-to-end encryption boundary**. Listen2Chat must never claim E2EE covers cloud-translated text.
2. **Documented Vendor Data-Handling Distinctions**:
   - **Temporary Processing vs. Persistent Storage**: Google Cloud Translation documents that submitted text is held **briefly in-memory** solely to perform translation and return the result; Azure AI Translator documents a **"No-Trace"** policy where text translation is not written to persistent storage.
   - **Model Training**: Both Google Cloud Translation and Azure AI Translator document that customer API text is **not used to train or improve** their models. Amazon Translate's standard terms allow storing a portion of processed content for service improvement unless explicitly opted out via AWS Organizations AI opt-out policy.
   - **Provider Operational / Audit Logs**: Cloud platforms still emit operational/billing metadata and optional audit logs (e.g., GCP Admin Activity logs; GCP Data Access audit logs are disabled by default). Our own Cloud Run backend must explicitly disable request/response body logging.
   - **Data Residency**: Google Cloud Translation's default global endpoint (`translate.googleapis.com`) processes globally; multi-regional endpoints (`translate-eu.googleapis.com`, `translate-us.googleapis.com`) restrict processing to EU or US boundaries (note: no Pakistan-local GCP/Azure region exists for translation residency).
   - **Self-Hosted Models**: Gemma / `opus-mt-en-ur` keep data inside the project's own cloud VPC, but still exit device-local E2EE and require full infrastructure security management.

---

## 4. Recommendation

### Primary Candidate (Hypothesis to Validate in G3 Spike 1): **Google Cloud Translation NMT (v3)**
- **Why**: Dedicated real-time neural machine translation with GA `en` -> `ur` support, predictable low latency, simple stateless integration via Cloud Translation v3 (allowing seamless A/B testing against `translation-llm` via a single model-ID switch), default no-logging/no-training privacy terms, and zero GPU infrastructure overhead.
- **Trade-offs**: Twice the per-character list price of Azure AI Translator ($20/1M vs. $10/1M); NMT may handle informal English slang or conversational tone less naturally than `translation-llm`.

### Primary Comparator for G3 Spike 1: **Azure AI Translator (S1/F0)** and **Google Cloud Translation LLM (`translation-llm`)**
- Comparing **Google NMT** vs. **Google Translation LLM** vs. **Azure AI Translator** (plus an optional offline/Colab quality check of `Helsinki-NLP/opus-mt-en-ur` purely as an open-source baseline) gives empirical data on informal chat quality, latency, and cost before locking the production provider.
- **Reject for MVP**: Self-hosted **Gemma** (excessive GPU cost, latency variance, hallucination risk, operational complexity) and **`Helsinki-NLP/opus-mt-en-ur`** for production serving (unverified informal chat quality + container inference ops overhead without clear cost win at MVP volume).

---

## 5. Unresolved Risks
- **Urdu (Pakistan) Register & Vocabulary**: Providers expose a single `ur` target code (not `ur-PK` vs. `ur-IN`). Formal/archaic or Hindi-leaning lexical choices may sound unnatural when spoken to Pakistani Urdu listeners — must be evaluated by native Pakistani Urdu speakers in G3 Spike 1.
- **Informal English Chat Phenomena**: Abbreviations (`idk`, `brb`, `pls`), typos, emojis, URLs, proper nouns, and punctuation-free chat bursts can degrade NMT output.
- **Regional Network Latency**: Round-trip latency from Pakistan/South Asia to GCP/Azure regions (e.g., `asia-south1`, `asia-southeast1`, `uaenorth`) must be measured on real mobile networks, not estimated.

---

## 6. Practical Validation Experiment (G3 Spike 1)
- **Corpus**: 50 synthetic/volunteer English chat messages (zero private user conversations) across 5 strata: (1) short casual greetings/confirmations, (2) everyday logistics/time/numbers, (3) informal slang/abbreviations, (4) names/locations/emojis/URLs, (5) multi-sentence messages (200–600 chars).
- **Execution**: Run all 50 messages through Google Cloud Translation NMT, Google Cloud Translation LLM, and Azure AI Translator (optionally `opus-mt-en-ur` in Colab for open-source baseline only).
- **Evaluation**: Blind native Pakistani Urdu speaker scoring (1–5 adequacy, 1–5 naturalness for spoken listening, critical meaning-error count) + measured server-side inference latency (p50/p95/p99) and cost per 1,000 messages.

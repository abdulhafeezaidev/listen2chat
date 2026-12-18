# Listen2Chat — Validated Cost Model & Financial Assumptions

> **Correction Notice**: Prompt 02 contained a **1,000x arithmetic error** in per-1,000-message API cost estimates (e.g., reporting `$0.0024` instead of `$2.40` for 120,000 characters at `$20/1M`). All calculations below have been recomputed from first principles against verified 2026 official provider pricing.
> **Free-Tier Policy**: Monthly free allowances are documented for transparency and G3 experimentation only. **All primary cost projections below use gross Pay-As-You-Go list rates** because free tiers are not production guarantees and may change or carry strict rate limits.

---

## 1. Baseline Example Workload Assumptions

- **Messages per unit**: `1,000` messages
- **Average English input length**: `120` characters per message
- **Total input characters (1,000 messages)**: `1,000 × 120 = 120,000` characters (`0.12` million characters)
- **Estimated Urdu output length**: Assumed **`~120` characters per message (`120,000` characters / `0.12M` per 1,000 messages)** for initial estimation.
  - *Important caveat*: **Actual translated Urdu output character length varies** based on phrasing, Perso-Arabic spacing, punctuation, and SSML tags (if used for TTS). Actual input-to-output character ratio must be measured in **G3 Spike 1** before finalizing unit economics.

| Monthly Volume | Input Chars (English) | Estimated Output Chars (Urdu) |
|---|---|---|
| **1,000 messages** | `120,000` (`0.12M`) | `~120,000` (`0.12M`) |
| **10,000 messages** | `1,200,000` (`1.20M`) | `~1,200,000` (`1.20M`) |
| **100,000 messages** | `12,000,000` (`12.00M`) | `~12,000,000` (`12.00M`) |

---

## 2. Translation Provider Cost Calculations (Separated from Speech & Hosting)

| Provider | Billing Basis | Verified Unit Price (Pay-As-You-Go) | Billable Chars per 1k Msgs | Calculation (1k Msgs) | Cost / 1,000 Msgs (List) | Monthly @ 10,000 Msgs (List) | Monthly @ 100,000 Msgs (List) | Free Allowance & Limitations |
|---|---|---|---|---|---|---|---|---|
| **A. Google Cloud Translation NMT** (v2/v3) | **Input characters only** | **$20.00** / 1M input chars | `120,000` in (`0.12M`) | `0.12 × $20.00` | **$2.40** | **$24.00** *(net $14.00 w/ credit)* | **$240.00** *(net $230.00 w/ credit)* | First **500,000 chars/mo** free ($10/mo recurring credit on NMT). Not guaranteed indefinitely. |
| **B. Google Cloud Translation LLM** (`translation-llm`) | **Input + Output characters** | **$10.00** / 1M in + **$10.00** / 1M out | `120,000` in + `~120,000` out (`0.12M` each) | `(0.12 × $10) + (0.12 × $10)` | **~$2.40** *(varies w/ output length)* | **~$24.00** | **~$240.00** | Standard NMT 500k/mo free credit **does not apply**; billed from first character. |
| **C. Azure AI Translator (S1)** | **Input characters only** | **$10.00** / 1M input chars | `120,000` in (`0.12M`) | `0.12 × $10.00` | **$1.20** | **$12.00** | **$120.00** | Separate **F0** free resource offers **2M chars/mo** with lower rate limits; **cannot be combined with S1** (S1 bills from char 1). |

---

## 3. Urdu Speech Provider Cost Calculations (Separated from Translation & Hosting)

| Provider | Billing Basis | Verified Unit Price (Pay-As-You-Go) | Billable Chars per 1k Msgs | Calculation (1k Msgs) | Cost / 1,000 Msgs (List) | Monthly @ 10,000 Msgs (List) | Monthly @ 100,000 Msgs (List) | Free Allowance & Limitations |
|---|---|---|---|---|---|---|---|---|
| **Local Offline Android `ur-PK` TTS** | Device-local | **$0.00** | `0` cloud chars | `$0.00` | **$0.00** | **$0.00** | **$0.00** | No cloud fee; depends on device having offline `ur-PK` voice installed. |
| **D. Google Cloud WaveNet TTS** (`ur-IN` GA) | **Input Urdu chars** (incl. spaces, punctuation, SSML) | **$4.00** / 1M chars | `~120,000` Urdu chars (`0.12M`) | `0.12 × $4.00` | **~$0.48** | **~$4.80** *(net $0 w/ free tier)* | **~$48.00** *(net $32.00 w/ free tier)* | First **4,000,000 chars/mo** free (Standard/WaveNet pool). Note: GA WaveNet is **`ur-IN`**, not `ur-PK`. |
| **E. Azure AI Speech Neural TTS** (`ur-PK` GA: Asad/Uzma) | **Input Urdu chars** (incl. SSML) | **$15.00** / 1M chars (US East list; regional variance applies) | `~120,000` Urdu chars (`0.12M`) | `0.12 × $15.00` | **~$1.80** | **~$18.00** | **~$180.00** | Separate **F0** free resource offers **500,000 chars/mo**; Pay-As-You-Go S0 bills from char 1. |

---

## 4. Combined End-to-End API Cost Scenarios (Gross List Rates, Excluding Hosting/Network)

| Architecture Pairing | Translation / 1k | Speech / 1k | Combined / 1k Msgs | Monthly @ 10k Msgs | Monthly @ 100k Msgs |
|---|---|---|---|---|---|
| **Google NMT + Local Offline Android `ur-PK` TTS** | $2.40 | $0.00 | **$2.40** | **$24.00** | **$240.00** |
| **Azure Translator S1 + Local Offline Android `ur-PK` TTS** | $1.20 | $0.00 | **$1.20** | **$12.00** | **$120.00** |
| **Google NMT + Google WaveNet TTS (`ur-IN`)** | $2.40 | ~$0.48 | **~$2.88** | **~$28.80** | **~$288.00** |
| **Azure Translator S1 + Azure Neural TTS (`ur-PK`)** | $1.20 | ~$1.80 | **~$3.00** | **~$30.00** | **~$300.00** |
| **Google NMT + Azure Neural TTS (`ur-PK`)** | $2.40 | ~$1.80 | **~$4.20** | **~$42.00** | **~$420.00** |

*Financial Takeaway*: Unlike our erroneous Prompt 02 estimate, cloud translation + speech API costs at 100,000 messages/month are **$120–$420/month** (not pennies). This makes **local offline Android `ur-PK` TTS** (saving $48–$180/month at 100k messages) and **Azure AI Translator S1 vs. Google NMT** (50% translation cost difference: $120 vs. $240/month at 100k messages) financially significant decisions to validate in G3!

---

## 5. Backend Hosting & Network Egress Costs (Separate from API Fees)

These costs apply to `backend/translation-proxy` on **Google Cloud Run** and are tracked separately from translation/TTS API charges:
1. **Cloud Run Compute**:
   - Scale-to-zero (`min-instances = 0`, G3/dev): Minimal cost at low test volumes (billed per request, vCPU-second, and GiB-second; includes a modest monthly Cloud Run free tier, not assumed for production).
   - Always-warm (`min-instances = 1`, optional for low-latency demo/pilot): Fixed baseline cost for 1 small idle instance (e.g., 0.5–1 vCPU / 512 MiB RAM, roughly ~$10–$35/month depending on region and CPU allocation setting).
2. **Network Egress**:
   - *Translation-only JSON response* (~0.5–1 KB/msg): `100,000` messages ≈ `0.05–0.10 GB/month` (negligible egress cost).
   - *Proxied Cloud Urdu TTS audio* (~30–80 KB compressed MP3/Opus per 10s utterance): `100,000` messages ≈ `3–8 GB/month` (~$0.36–$0.96/month at standard ~$0.12/GB internet egress rates).
3. **Secret Manager & Cloud Logging**:
   - Secret Manager: ~$0.06 per active secret version/month + ~$0.03 per 10,000 access operations (secrets cached in container memory on startup -> negligible).
   - Cloud Logging: Redacted metadata-only logs kept small; set retention limits and exclude debug/body logs to avoid ingestion overages.
4. **Billing Protection Controls**:
   - Configure GCP/Azure **budget alerts** (e.g., 50% / 80% / 100% of monthly cap), **hard API quota limits** on Translation/TTS projects, and **per-client rate limiting** on Cloud Run to prevent runaway billing during G3/G4.

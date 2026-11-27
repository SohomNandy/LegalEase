# ANTIGRAVITY CLI DIRECTIONS — Multilingual Indian Legal Assistant (RAG)  ·  v1.4

> **v1.4 (checklist + consistency fixes).** (a) New **§0A — one-stop list of every API key / `.env` value and every file you must download** (with URLs and target folders). (b) Offline asset folders for the embedding model and Piper voices (`EMBEDDING_MODEL_DIR`, `PIPER_VOICE_DIR`) so the app can run with files you download by hand. (c) Fixes found on a full read-through: `httpx` is allowed in `app/compliance.py` too (S9 contradicted `safe_request()`); the case-law dataset is now **optional** (constitution-only mode instead of a hard failure); stale endpoint counts (47/22 → 56); missing env vars added to `docker-compose.yml`; the main screen now exposes the manual-download list and an *Upload dataset* button; non-English search without a key is specified; the Indian Kanoon wording no longer implies a feature that does not exist. Nothing from v1.0–v1.3 was removed.

> **v1.3 (data-acquisition change).** (a) The **AWS Open Data / S3 option is removed** everywhere (`ALLOW_AWS_OPEN_DATA`, `s3://…`, `*.amazonaws.com`). (b) The app may now **scrape PUBLIC sources**, under the guard-rails in §1.1, behind `ALLOW_PUBLIC_SCRAPING`. (c) New **manual fallback**: if a dataset can't be downloaded, §4.4 lists every dataset with its URL so you can download it yourself and feed it into the RAG (endpoints #52–#54). Everything else is unchanged.

> **v1.2 is strictly additive on v1.1.** It adds the **Wispr Flow × Scaler hackathon requirements** (§12): public GitHub repo, one-command Docker start, **boots and shows the main screen with zero secret keys**, a real main screen, and 4 new endpoints (#48–#51). Nothing from v1.0/v1.1 was removed.

> **v1.1 is strictly additive.** Everything in v1.0 is kept (endpoints #1–#22, selection logic, rules). New material is marked **NEW** or `[+v1.1]`.

## CHANGELOG v1.0 → v1.1
| # | Addition | Where |
|---|---|---|
| 1 | **Search & verify** for Constitution and case history; **no unverified legal text may reach the LLM or the user** | §1.3, §6.6, §7A |
| 2 | Languages **4 → 6**: v1.0 = English, Hindi, Bengali, Kannada; **+ Marathi, Malayalam** = English, Hindi, Bengali, Marathi, Kannada, Malayalam | §7B, §3, §8 |
| 3 | **Reply in the same language** as the user's input (text and voice) | §7B, #20 |
| 4 | **Voice input** (mandatory) and **spoken replies** | §7C, #13, #36–#39 |
| 5 | **Voice options** per language, saved per user | #32–#35, #40–#41 |
| 6 | **English metadata endpoint** for input in any language | §7D, #42–#44 |
| 7 | Endpoint audit → 25 new endpoints (#23–#47), each explained with its URL | §6 |
| 8 | **[v1.2]** Hackathon gate: public GitHub, `docker-compose.yml`, one-command start | §12.1–12.3 |
| 9 | **[v1.2]** App **starts and shows its main screen with no secret keys**; features that need a key return/show **"key not set"** (`KEY_NOT_SET`) instead of crashing | §12.4 |
| 10 | **[v1.2]** Real main screen (`GET /`): 6-language selector, mic button, voice picker, verified-sources panel, setup panel | §12.5, #48 |
| 11 | **[v1.2]** 4 new endpoints: `/` , `/setup/status`, `/setup/bootstrap`, `/setup/jobs/{job_id}` (#48–#51) | §6.10 |
| 12 | **[v1.2]** Originality / size rule: ≥ 300 hand-written lines (target ≥ 1,500), no starter template | §12.6 |
| 13 | **[v1.3]** AWS Open Data / S3 channel **removed** | §1.1 |
| 14 | **[v1.3]** **Public-source scraping** allowed (flag-gated, robots.txt/ToS-respecting, public pages only) | §1.1, #55–#56 |
| 15 | **[v1.3]** **Manual dataset list with URLs** + manual import / upload into the RAG | §4.4, #52–#54 |
| 16 | **[v1.4]** One-stop **keys + downloads** checklist, full `.env.example` | §0A |
| 17 | **[v1.4]** Offline assets: `EMBEDDING_MODEL_DIR`, `PIPER_VOICE_DIR`; `#52` also lists these assets | §0A.4, #52 |
| 18 | **[v1.4]** Case-law dataset optional (constitution-only mode); `httpx` allowed in `compliance.py`; count/env/UI consistency fixes | §1.1 S9, §4.2, §7A.4, §9, §10, §12 |


> **Audience:** Antigravity CLI (autonomous coding agent).
> **Source blueprint:** `BUILD_FOR_BHARAT.docx` (candidate models, datasets, stack).
> **Written:** 27 Nov 2026 (v1.1 same day). Facts about third-party model/dataset availability were checked on this date and **must be re-verified at runtime** (see §3 and §4). Never trust a hardcoded name without verifying it.

---

## 0A. [v1.4] KEYS & DOWNLOADS — one-stop checklist (read this first)

Everything you must **provide** (keys / `.env`) and everything you must **download** lives in this one section. Anything not listed here is installed or fetched automatically.

### 0A.1 API keys and `.env` values
| Variable | Needed? | Where to get it | Used for | If missing |
|---|---|---|---|---|
| `GROQ_API_KEY` | **Required for the full app** (the app still boots without it) | https://console.groq.com/keys (free tier exists; limits change) | LLM reasoning, translation, Whisper speech-to-text, English text-to-speech (Orpheus) | App runs in **degraded mode** (§12.4): search + verify + browser voice only. Orpheus may need its model terms accepted once in the Groq console — if `/tts/select` reports a terms error, do that |
| `HF_TOKEN` | Optional | https://huggingface.co/settings/tokens (read-only token) | Higher Hugging Face rate limits; gated repos | Public datasets/models still download anonymously |
| `KAGGLE_USERNAME`, `KAGGLE_KEY` | Optional — only for datasets **C3 / L3** | kaggle.com → *Settings → API → Create New Token* (`kaggle.json`) | Automatic Kaggle download | Kaggle datasets are skipped silently; use the manual list (§0A.3) |
| `QDRANT_URL`, `QDRANT_API_KEY` | Optional (off by default) | Your own Qdrant instance / Qdrant Cloud | Vector DB instead of local ChromaDB | ChromaDB at `./data/chroma` is used |

**Settings (not secrets):**
| Variable | Default | Meaning |
|---|---|---|
| `ALLOW_PUBLIC_SCRAPING` | `false` | Enables `POST /ingest/scrape` (§1.1) |
| `SCRAPE_ALLOWED_HOSTS` | *(empty)* | Comma list of registry hosts you approve, e.g. `legislative.gov.in` |
| `SCRAPE_DELAY_SECONDS` | `2` | Minimum delay between requests per host |
| `ALLOW_OUT_OF_LIST_MODELS` | `false` | Lets `openai/gpt-oss-120b` be considered if every §3.1 LLM is retired |
| `ALLOW_NONCOMMERCIAL_MODELS` | `false` | Enables the Kannada MMS voice (CC-BY-NC) |
| `ALLOW_UNLICENSED` | `false` | Accept datasets with no/unknown licence (not recommended) |
| `METADATA_RETENTION_DAYS` | `90` | Auto-expiry of stored metadata |
| `PUBLIC_BASE_URL` | *(empty)* | Base for absolute URLs when not on localhost |
| `EMBEDDING_BACKEND` | `sentence-transformers` | or `fastembed` (§12.2 rule 6) |
| `EMBEDDING_MODEL_DIR` | *(empty)* | **[v1.4]** Local folder holding a pre-downloaded embedding model (§0A.4). If set and valid, no Hugging Face call is made for it |
| `PIPER_VOICE_DIR` | `data/voices/piper` | **[v1.4]** Folder scanned for pre-downloaded Piper `.onnx` + `.onnx.json` files |
| `HF_HUB_OFFLINE` | `false` | `true` = never contact Hugging Face; use only local files |
| `INSTALL_TTS_EXTRAS` | `false` | Docker **build arg**: installs Piper/MMS extras |

**Not needed (do not add):** AWS credentials or any S3 access (removed in v1.3) · Indian Kanoon token · OpenAI/Google/Azure keys · any separate TTS or translation key.

**Ship this file as `.env.example`** (no real values):
```dotenv
GROQ_API_KEY=
HF_TOKEN=
KAGGLE_USERNAME=
KAGGLE_KEY=
QDRANT_URL=
QDRANT_API_KEY=
ALLOW_PUBLIC_SCRAPING=false
SCRAPE_ALLOWED_HOSTS=
SCRAPE_DELAY_SECONDS=2
ALLOW_OUT_OF_LIST_MODELS=false
ALLOW_NONCOMMERCIAL_MODELS=false
ALLOW_UNLICENSED=false
METADATA_RETENTION_DAYS=90
PUBLIC_BASE_URL=
EMBEDDING_BACKEND=sentence-transformers
EMBEDDING_MODEL_DIR=
PIPER_VOICE_DIR=data/voices/piper
HF_HUB_OFFLINE=false
INSTALL_TTS_EXTRAS=false
```

### 0A.2 Downloaded automatically (you do nothing)
| What | When / how |
|---|---|
| Python packages, `ffmpeg`, Noto fonts (Latin, Devanagari, Bengali, Kannada, Malayalam) | Docker build (`fonts-noto-core`, `pip`) |
| Language-detection models (`lingua`) | bundled in the pip package, offline |
| Embedding model `BAAI/bge-small-en-v1.5` (≈ 130 MB) | first use, from Hugging Face — skipped if `EMBEDDING_MODEL_DIR` is set |
| Datasets C1 / C2 / L1 / L2 (public Hugging Face) | `POST /setup/bootstrap` — no key needed |
| Piper voices, Kannada MMS voice | `POST /tts/select`, only when `INSTALL_TTS_EXTRAS=true` — skipped if the files are already in `PIPER_VOICE_DIR` |

### 0A.3 What you download yourself (only if auto-download fails, or you want to work offline)
Put every file in the folder shown, then call `POST /ingest/manual` (datasets) — the app lists all of this with live *present / missing* status at `GET /datasets/manual-manifest` (#52).

**Minimum set for a working demo = 2 downloads: one constitution source + L1.**
| # | ID | What | URL | Save into | Command / note |
|---|---|---|---|---|---|
| 1 | **X2** (recommended for the Constitution) | Official Constitution PDFs, Dept. of Legal Affairs | https://legislative.gov.in/constitution-of-india | `manual_data/X2/` | Download the English PDF (and Hindi/regional if wanted). Read https://legislative.gov.in/website-policy first. Most authoritative Article text |
| 2 | **L1** ⭐ (cases) | `vihaannnn/Chunked-Indian-Supreme-Court-Judgements` — **checked 27 Nov 2026: exists, MIT, English, 10K–100K `.txt` chunks** | https://huggingface.co/datasets/vihaannnn/Chunked-Indian-Supreme-Court-Judgements | `manual_data/L1/` | `huggingface-cli download --repo-type dataset vihaannnn/Chunked-Indian-Supreme-Court-Judgements --local-dir manual_data/L1` (newer CLI: `hf download …`) |
| 3 | C1 | `Sharathhebbar24/Indian-Constitution` (may be a Part→Article **index**, not full text — gates decide) | https://huggingface.co/datasets/Sharathhebbar24/Indian-Constitution | `manual_data/C1/` | CSV from the *Files* tab |
| 4 | C2 | `nisaar/Constitution_Of_India_Instruction_Set` (Q&A; check licence) | https://huggingface.co/datasets/nisaar/Constitution_Of_India_Instruction_Set | `manual_data/C2/` | parquet/CSV |
| 5 | X1 *(extra)* | `RaagulQB/Indian-Constitution-Instruct-test` — **checked 27 Nov 2026: exists**; `text` column = pocket-edition Constitution (as on 26 Nov 2021) | https://huggingface.co/datasets/RaagulQB/Indian-Constitution-Instruct-test | `manual_data/X1/` | ingest only `text`; ignore the generated Q&A |
| 6 | L2 | `KanoonGPT/indian-case-laws` (confirm a full-text column) | https://huggingface.co/datasets/KanoonGPT/indian-case-laws | `manual_data/L2/` | parquet |
| 7 | C3 / L3 *(Kaggle, optional)* | "Constitution of India FAQ Dataset" / "Indian Supreme Court Judgments" | https://www.kaggle.com/datasets (search by those titles) — **exact URLs not verified** | `manual_data/C3/`, `manual_data/L3/` | needs a Kaggle login; extract archives yourself |

### 0A.4 Optional assets for offline / faster start
| Asset | URL | Save into | Setting |
|---|---|---|---|
| Embedding model `BAAI/bge-small-en-v1.5` | https://huggingface.co/BAAI/bge-small-en-v1.5 | `models/bge-small-en-v1.5/` (`huggingface-cli download BAAI/bge-small-en-v1.5 --local-dir models/bge-small-en-v1.5`) | `EMBEDDING_MODEL_DIR=/app/models/bge-small-en-v1.5` (mount `./models:/app/models`) |
| Piper voices (hi, bn, mr, ml — see §7C for names) | https://huggingface.co/rhasspy/piper-voices | `data/voices/piper/` — two files per voice: `<voice_id>.onnx` and `<voice_id>.onnx.json` (repo path pattern `<lang>/<locale>/<speaker>/<quality>/` — verify on the repo; read each voice's MODEL_CARD licence) | `PIPER_VOICE_DIR` |
| Kannada MMS voice `facebook/mms-tts-kan` (**non-commercial**, CC-BY-NC-4.0) | https://huggingface.co/facebook/mms-tts-kan | `data/voices/mms/kan/` | also needs `ALLOW_NONCOMMERCIAL_MODELS=true` |

**Implementation rules for these assets (v1.4):** if a local file/folder is present the app uses it and makes **no** network call for it; `GET /datasets/manual-manifest` returns an `assets` array (`embedding_model`, `piper_voices`, `mms_kn`) with `status: present|missing` and the URL above; a missing optional asset never breaks start-up.

### 0A.5 Quick order of operations
1. `cp .env.example .env` → paste `GROQ_API_KEY` (optional `HF_TOKEN`) → `docker compose up --build` → open http://localhost:8000.
2. Click **Set up knowledge base**. If a step ends `needs_manual`, download only what that step names from §0A.3 into `manual_data/<ID>/` and click **Ingest manual files** (or use *Upload dataset*).
3. Turn on scraping **only** if you want it: `ALLOW_PUBLIC_SCRAPING=true`, `SCRAPE_ALLOWED_HOSTS=legislative.gov.in`.
4. The CLI's final report must paste the output of `GET /setup/status` and `GET /datasets/manual-manifest`.

---

## 0. Mission, in one paragraph

Build a FastAPI backend that (1) **automatically selects the best LLM / STT / embedding model** from the candidate list below, (2) **automatically selects the best constitution dataset and the best case-law dataset** from the candidate list below, (3) ingests them into ChromaDB, (4) runs a RAG pipeline: *speech → translate to English → constitutional check → precedent revalidation → translate to user language → PDF receipt*, and (5) exposes **every function as an HTTP endpoint that works from Postman at an explicit URL**. No model training. Data comes from official downloads, **manual imports**, or **controlled scraping of public sources** (§1.1) — never from private/paywalled sources. **[+v1.1]** The app works in **6 languages** (English, Hindi, Bengali, Marathi, Kannada, Malayalam), replies in the language the user used, accepts **voice input** and **speaks answers back** in a user-chosen voice, **verifies every legal citation against the ingested datasets before use**, and records **English metadata** for any-language input.

---

## 1. HARD RULES (non-negotiable — violating any = task failure)

### 1.1 Data acquisition policy — download first, manual import second, public scraping last  *(rewritten in v1.3)*

**Order of preference (the app must try them in this order):**
1. **Official download** through documented clients (Hugging Face Hub; Kaggle with the user's own credentials).
2. **Manual import** of files the user downloaded themselves from the list in §4.4 (`POST /ingest/manual`, `POST /ingest/upload`).
3. **Controlled scraping of public sources** (`POST /ingest/scrape`) — only when `ALLOW_PUBLIC_SCRAPING=true` (default **false**).

**Allowed outbound channels**
| Channel | How | Host(s) | Needs |
|---|---|---|---|
| Hugging Face Hub | `huggingface_hub` / `datasets`, or `GET https://huggingface.co/api/datasets/{repo_id}` | `huggingface.co`, `*.hf.co`, `cdn-lfs*.huggingface.co` | nothing (`HF_TOKEN` optional) |
| Groq API | official OpenAI-compatible REST | `api.groq.com` | `GROQ_API_KEY` |
| Kaggle (optional) | official `kaggle` CLI/API with the **user's own** `KAGGLE_USERNAME`/`KAGGLE_KEY`; skip silently if absent | `www.kaggle.com` (+ `storage.googleapis.com` only for the Kaggle download redirect — verify at run time) | user creds |
| Font files (build/first run only) | static Noto font files, §8 | `github.com`, `raw.githubusercontent.com` | nothing |
| Public-source scraping (optional) | `app/ingest/public_fetch.py` only | hosts in `config/scrape_sources.yaml` ∩ `SCRAPE_ALLOWED_HOSTS` | `ALLOW_PUBLIC_SCRAPING=true` |

> **Removed in v1.3:** the AWS Open Data public bucket (`s3://indian-supreme-court-judgments`, `ALLOW_AWS_OPEN_DATA`, `*.amazonaws.com`). Do **not** add `boto3`/`s3fs`/`aws` CLI or any S3 access.

**Scraping guard-rails (all mandatory; they apply only to pages that are public):**
- **S1 Public only.** Pages reachable by anyone without login, payment, API token, CAPTCHA or IP allow-listing. **Never** touch private, paywalled or login-gated sources (SCC Online, Manupatra, Westlaw, LexisNexis, any member area).
- **S2 robots.txt + terms.** Before the first request to a host, fetch `/robots.txt` (stdlib `urllib.robotparser`) and honour `Disallow` and `Crawl-delay`. Read the site's published terms/policy URL (recorded in `scrape_sources.yaml`); a source whose terms forbid automated access is `enabled:false`. If robots.txt can't be fetched → don't scrape that host.
- **S3 Polite.** Identifying `User-Agent` (`LegalAssistantBot/1.0 (+<repo URL>)`), ≥ `SCRAPE_DELAY_SECONDS` (default 2) between requests per host, concurrency 1, `max_pages` cap per job, on-disk cache so no page is fetched twice.
- **S4 Stop signals.** On HTTP 401/403/429, a CAPTCHA page, a login redirect or a block page → **stop that source**, mark the job step `blocked`, report. **Never** retry around it: no proxy rotation, no header spoofing, no CAPTCHA solving, no stealth/headless browsers.
- **S5 Static content only.** HTML and PDF via `httpx` (+ `beautifulsoup4`/`lxml` for HTML, `pypdf` or `pdfplumber` for PDF), always through `safe_request()`. No JavaScript rendering.
- **S6 Registry, not free-for-all.** Only hosts listed in `config/scrape_sources.yaml` **and** approved by the user in `SCRAPE_ALLOWED_HOSTS` may be fetched. The CLI must not invent new hosts. Starter registry (seen on 27 Nov 2026 — re-check at run time):
  | id | host | content | kind |
  |---|---|---|---|
  | `pub_constitution_legislative` | `legislative.gov.in` | Constitution of India PDFs (English, Hindi, and regional languages incl. Marathi, Kannada, Malayalam) — Dept. of Legal Affairs; has a *website policy* page: read it | constitution |
  | `pub_constitution_indiagov` | `www.india.gov.in` | "Constitution of India – full text" page (National Portal) | constitution |
  | `pub_constitution_mea` | `www.mea.gov.in` | Constitution part-wise PDFs | constitution |
  **No case-law host is pre-approved.** If the user wants case scraping they add a *specific public URL pattern* to the YAML and to `SCRAPE_ALLOWED_HOSTS`; S1–S5 still apply. Excluded by default: `scconline.com`, `manupatra.com` (private/paywalled), `indiankanoon.org` (has its own API terms; **not supported in this version** — if you have access, export the data yourself and import it via §4.4), court portals that require CAPTCHA.
- **S7 Provenance.** Every scraped record stores `source_kind:"scraped_public"`, `source_url`, `fetched_at`, `http_status`, `raw_sha256`, `robots_ok:true`, `terms_url`. Without these it is `UNVERIFIED` (§7A) and cannot be used as law.
- **S8 Same verification.** Scraped text enters the same SQLite record store and the same V1–V6 gates as downloaded text; identifiers (Article numbers, case titles/years) are extracted **from the page text by code, never by an LLM**. The Sources block shows the `source_url`.
- **S9 Where libraries may appear.** `bs4`, `lxml`, `pypdf`/`pdfplumber` are allowed **only inside `app/ingest/public_fetch.py`** (`pypdf` also in `app/ingest/manual.py`). `httpx` is allowed **only inside `app/compliance.py`** (the single `safe_request()` wrapper, used by Groq, downloads and scraping) and `public_fetch.py`. Banned everywhere: `selenium`, `playwright`, `pyppeteer`, `undetected_*`, `cloudscraper`, `scrapy`, `requests_html`, `boto3`, `s3fs`. CI grep enforces both.
- **S10 Off by default.** With the flag `false`, `scraping_allowed:false` and `POST /ingest/scrape` returns `403 SCRAPING_DISABLED`. The Docker demo must work with scraping off.

**Enforcement (must implement):** all outbound HTTP goes through one wrapper `app/compliance.py::safe_request()` that (a) checks the host against the *API allowlist* and, only if the flag is on, the *scrape allowlist*; (b) refuses otherwise with `HTTP 403 {"error":{"code":"HOST_NOT_ALLOWED"}}`; (c) for scrape hosts also enforces S2–S4; (d) appends `{host, path, method, ts, purpose, kind:"api|download|scrape"}` to an in-memory + file audit log. Endpoints `GET /compliance/allowlist` and `GET /compliance/report` expose this. Unit tests: with the flag off, a scrape host is blocked; with the flag on, `indiankanoon.org` and a robots-disallowed path are still blocked; any `amazonaws.com` host is blocked in all modes.
- CI-style grep check: **no import** of `selenium`, `playwright`, `pyppeteer`, `scrapy`, `requests_html`, `cloudscraper`, `boto3`, `s3fs` anywhere; `bs4`/`lxml`/`pypdf`/`pdfplumber` imports only in `app/ingest/public_fetch.py` (and `pypdf` also in `app/ingest/manual.py` for PDF uploads); `httpx` imports only in `app/compliance.py` and `app/ingest/public_fetch.py`.

### 1.2 Other rules
- **Secrets:** `GROQ_API_KEY` (and optional `HF_TOKEN`, `KAGGLE_*`, `QDRANT_*`) come from `.env`. Never log, echo, or commit them. Ship `.env.example`.
- **Grounding:** the legal-reasoning step may cite **only** Articles/cases present in the retrieved context. Post-validate citations in code (§7.5) — don't rely on the prompt alone.
- **Disclaimer** on every analysis and PDF: *"AI-generated informational summary, not formal legal counsel."*
- **Privacy:** user queries leave the machine only to `api.groq.com`. Don't store raw audio after transcription. Don't log full query text at INFO level.
- **Licenses:** record each dataset's license in the selection result; refuse datasets with no license or a non-commercial/ND license unless `ALLOW_UNLICENSED=true`.

### 1.3 [+v1.1] Zero-hallucination law (non-negotiable)
- **V1 — Verified context only.** Constitution text and case text may reach the LLM, the PDF or the user **only** if the record is `VERIFIED` or `CORROBORATED` (§7A). Never from model memory.
- **V2 — Verify the output too.** Every Article, case, year and quote in an LLM answer is re-checked in code against the records; unsupported items are removed (§7A.5).
- **V3 — Refuse rather than guess.** No verified relevant Article → `NO_VERIFIED_CONTEXT`, a fixed localized refusal (§7.6), no LLM-written legal content.
- **V4 — Show the source.** The Sources block (verbatim excerpts + `source_repo@revision`) is generated by code and always shown.
- **V5 — Say how fresh it is.** Responses carry `dataset_as_of` and a `currency_notice`.
- **V6 — Fixed safety strings.** Refusal and disclaimer sentences are pre-written in all 6 languages, not LLM-generated.

---

## 2. Stack (fixed by the blueprint)

| Concern | Choice |
|---|---|
| API | FastAPI + Uvicorn, base URL `http://127.0.0.1:8000` |
| LLM / translation / STT | Groq Cloud (`https://api.groq.com/openai/v1`) |
| Embeddings | local `sentence-transformers` on CPU |
| Vector DB | ChromaDB persistent at `./data/chroma` (Qdrant only if `QDRANT_URL` is set) |
| Orchestration | direct SDK calls; `langchain-text-splitters` allowed for chunking |
| PDF | `fpdf2` + Noto Sans fonts (Devanagari, Bengali, Kannada, Latin) |
| Tests | `pytest` + Postman collection run with `newman` |
| **[+v1.1] Record store / lexical search** | SQLite (stdlib) with **FTS5** at `data/legal.sqlite` |
| **[+v1.1] Language detection** | `lingua-language-detector` (offline, restricted to the 6 languages) + Unicode-script rules |
| **[+v1.1] TTS** | English: Groq Orpheus · Hindi/Bengali/Marathi/Malayalam: Piper (HF `rhasspy/piper-voices`) · Kannada: Meta MMS-TTS (non-commercial gate) — see §7C |
| **[+v1.1] Audio** | `ffmpeg` (speed change, format conversion), `pydub` optional |
| **[+v1.2] Frontend** | Static **vanilla HTML/CSS/JS** served by FastAPI at `/` (no npm build, **no CDN** so it renders offline) |
| **[+v1.2] Packaging** | `Dockerfile` + `docker-compose.yml`; one command: `docker compose up --build` |

Python ≥ 3.10. Pin versions in `requirements.txt`.

### 2.1 Project layout
```
legal-assistant/
├─ app/
│  ├─ main.py                 # FastAPI app, router wiring, error handler
│  ├─ config.py               # env loading, paths
│  ├─ compliance.py           # safe_request(), allowlist, audit log
│  ├─ groq_client.py          # chat(), transcribe(), list_models() via safe_request
│  ├─ selection/
│  │   ├─ model_selector.py
│  │   ├─ dataset_selector.py
│  │   └─ golden/             # golden_translation.json, golden_legal.json, golden_retrieval.json
│  ├─ ingest/{constitution.py,cases.py,manual.py,public_fetch.py}   # [+v1.3] manual import + public scraper
│  ├─ rag/{embed.py,retrieve.py,prompts.py,validate.py}
│  ├─ receipts/{pdf.py}
│  ├─ verify/{records.py,search.py,verifier.py}   # [+v1.1] §7A
│  ├─ lang/{detect.py}                            # [+v1.1] §7B
│  ├─ voice/{tts.py,tts_selector.py,commands.json,commands.py}  # [+v1.1] §7C
│  ├─ metadata/{record.py,redact.py}              # [+v1.1] §7D
│  ├─ i18n/strings.json                           # [+v1.1] §7.6
│  ├─ setup/{bootstrap.py,status.py}              # [+v1.2] #49–#51
│  ├─ static/{index.html,app.js,styles.css}       # [+v1.2] main screen served at GET /
│  └─ routers/*.py            # one router per endpoint group in §6
├─ config/selected.json       # written by the selectors (models + datasets)
├─ config/scrape_sources.yaml # [+v1.3] public-source registry (§1.1 S6)
├─ manual_data/               # [+v1.3] drop manually downloaded datasets here (git-ignored) → /app/data/manual
├─ fonts/                     # Noto Sans files (see §8)
├─ data/{chroma,receipts,analyses,audio,legal.sqlite}   # [+v1.1] audio, legal.sqlite
├─ postman/{legal_assistant.postman_collection.json,legal_assistant_nokey.postman_collection.json,local.postman_environment.json}
├─ tests/                     # incl. no_key_smoke.sh  [+v1.2]
├─ scripts/check_fonts.py     # [+v1.2] fails the Docker build if a script font is missing
├─ Dockerfile                 # [+v1.2]
├─ docker-compose.yml         # [+v1.2] REQUIRED by the hackathon, repo root
├─ README.md  LICENSE  .gitignore  .dockerignore   # [+v1.2]
├─ .env.example
├─ requirements.txt           # core (must install fast)
└─ requirements-tts.txt       # [+v1.2] optional heavy TTS extras (Piper / MMS)
```

---

## 3. MODEL SELECTION (must be automatic, evidence-based, re-runnable)

### 3.1 Candidates — ONLY these families may be chosen (from the blueprint)
| Role | Candidates (in blueprint order) |
|---|---|
| **LLM (translation + reasoning)** | Llama 3.3 70B → `llama-3.3-70b-versatile`; Qwen 3 family → `qwen/qwen3-32b`, `qwen/qwen3.6-27b` (successor in same family) |
| **STT** | Whisper Large v3 → `whisper-large-v3`; `whisper-large-v3-turbo` (same family, fallback) |
| **Embedding** | `BAAI/bge-small-en-v1.5`, `sentence-transformers/all-MiniLM-L6-v2` |

### 3.2 ⚠️ Known staleness — handle it, don't assume
Groq's deprecation page (checked 27 Nov 2026) lists **`llama-3.3-70b-versatile` shut down 08/16/2026** and **`qwen/qwen3-32b` shut down 07/17/2026**; Groq's suggested replacements are `openai/gpt-oss-120b` and `qwen/qwen3.6-27b`. Whisper large v3 / v3-turbo were still listed as production.
Therefore:
1. **Never hardcode a model ID as final.** Discover live IDs with `GET https://api.groq.com/openai/v1/models` (Bearer `GROQ_API_KEY`) and intersect with §3.1.
2. If, after intersection, **no LLM candidate remains**, return `HTTP 409 {"error":{"code":"NO_ELIGIBLE_LLM", "message":"...", "suggestion":"Set ALLOW_OUT_OF_LIST_MODELS=true to permit openai/gpt-oss-120b"}}`. Only with `ALLOW_OUT_OF_LIST_MODELS=true` (default `false`) may `openai/gpt-oss-120b` be added as a candidate, and the response must flag `"out_of_list": true`.
3. The embedding models are local — no deprecation risk.

### 3.3 Selection algorithm (`POST /models/select`)
**Step A — availability filter.** Keep only candidates whose ID appears in the live `/models` response.

**Step B — benchmark each eligible LLM** on small golden sets you author into `app/selection/golden/` (≈12 items each; **write them yourself from the constitution text/dataset you ingest — do not scrape**; Articles 14, 19, 21, 22, 32 etc. are fine as seeds):
| Metric | Test | Weight |
|---|---|---|
| **Grounded citation** | Given 6 queries + provided context, model must return JSON with `articles_cited`; score = fraction of cited Articles ⊆ provided context AND zero invented Articles/cases | **0.45** |
| **Translation fidelity** | 4 sentences each in hi/bn/**mr**/kn/**ml** → English → back to source language; score = cosine similarity (selected embedding model) between the original English reference and the English translation, averaged | **0.35** |
| **JSON validity** | % of responses that parse against the schema in §7.5 without repair | **0.10** |
| **Latency** | median seconds, min-max normalised across candidates (lower is better) | **0.10** |

Use `temperature=0.1`. For Qwen outputs, strip any `<think>…</think>` block before parsing. Winner = highest weighted score; ties → lower latency. Save the runner-up as `fallback`.

**Step C — STT.** Default `whisper-large-v3` (best accuracy for bn/kn/ml/mr; ISO codes `en, hi, bn, mr, kn, ml`). Use `whisper-large-v3-turbo` only if (i) large-v3 is absent from `/models`, or (ii) a call returns HTTP 429/5xx after 2 retries. Record this rule in the result; no benchmark needed.

**Step D — Embedding.** Compute **hit@3** on `golden_retrieval.json` (≥15 query → expected-Article pairs) over the already-ingested `constitution_db`. If DB is empty, default to `BAAI/bge-small-en-v1.5` and mark `"provisional": true`; re-run after ingestion (`POST /models/select` with `force_refresh=true`). For bge use the query prefix `"Represent this sentence for searching relevant passages: "`; for MiniLM no prefix. Switching embedding model **requires re-ingesting** both collections — the endpoint must say so and refuse to switch silently.

**Step E — persist** to `config/selected.json` under key `"models"`; every pipeline function reads from there.

**[+v1.1] Step F — per-language translator.** From the Step-B translation scores, also record the best eligible LLM per language in `selected.translation_model_by_lang` (hi, bn, mr, kn, ml). Translation calls use it; legal reasoning always uses the single `llm` winner.

### 3.4 Response contract of `POST /models/select` (200)
```json
{
  "selected": {
    "llm":       {"model_id": "…", "score": 0.0, "fallback_model_id": "…", "out_of_list": false},
    "stt":       {"model_id": "whisper-large-v3", "fallback_model_id": "whisper-large-v3-turbo"},
    "embedding": {"model_id": "BAAI/bge-small-en-v1.5", "hit_at_3": 0.0, "provisional": false}
  },
  "evaluated": [{"model_id": "…", "available": true, "scores": {"grounding":0,"translation":0,"json":0,"latency_s":0}, "total":0}],
  "unavailable": [{"model_id": "llama-3.3-70b-versatile", "reason": "not in live /models (deprecated 2026-08-16)"}],
  "selected_at": "ISO-8601"
}
```

---

## 4. DATASET SELECTION (must be automatic, evidence-based, re-runnable)

### 4.1 Candidates — ONLY these (from the blueprint)
**Constitution (Step-1 retrieval)**
| ID | Source | Access |
|---|---|---|
| C1 | `Sharathhebbar24/Indian-Constitution` | HF Hub |
| C2 | `nisaar/Constitution_of_India` — *the repo may be named `nisaar/Constitution_Of_India_Instruction_Set`; resolve via `GET https://huggingface.co/api/datasets?author=nisaar&search=Constitution`* | HF Hub |
| C3 | Kaggle "Constitution of India FAQ Dataset" | Kaggle API, user creds only |

**Case law (Step-2 revalidation)**
| ID | Source | Access |
|---|---|---|
| L1 | `vihaannnn/Indian-Supreme-Court-Judgements-Chunked` — *live repo is named **`vihaannnn/Chunked-Indian-Supreme-Court-Judgements`** (English, MIT, 10K–100K chunks stored as `.txt` files such as `Recursive-Chunker-34.txt`). Resolve both names; use whichever exists.* | HF Hub (`snapshot_download`, parse `.txt`) |
| L2 | `KanoonGPT/indian-case-laws` | HF Hub (card describes *structured metadata* — **verify a full-text column exists**) |
| L3 | Kaggle "Indian Supreme Court Judgments" (Pradeep Vanga) | Kaggle API, user creds only |

> **Heads-up from pre-checks (27 Nov 2026):** a public commit view of C1 shows columns like *"Parts of the Indian Constitution / Subject Mentioned in the Part / Articles in Indian Constitution"* — i.e. it may be an **index of Parts→Articles, not full article text**. The blueprint's claim "450+ Articles, ideal for chunking" must be **verified by the gates below, not assumed**. If C1 fails, the selector must fall to C2/C3 automatically.

### 4.2 Selection algorithm (`POST /datasets/select`)
Run **separately** for the constitution group and the case group.

**Step A — Hard gates (fail any = disqualified; record reason).**
| Gate | Constitution | Cases |
|---|---|---|
| G1 Obtainable by an allowed route: official API download, **manual file (§4.4)**, or a registry-approved public scrape (§1.1) | ✔ required | ✔ required |
| G2 License present and not non-commercial/ND | ✔ | ✔ |
| G3 Has a free-text column/file; **median ≥ 40 words** per row/chunk (sample ≤ 500 rows) | ✔ | median ≥ 120 words |
| G4 **Citable identifier extractable**: for constitution, regex `\bArticle\s+(\d+[A-Z]?)` or an explicit article column hits **≥ 60 %** of sampled rows; for cases, a case title/party names/year recoverable from text/metadata for **≥ 50 %** of sampled chunks | ✔ | ✔ |
| G5 Language is English | ✔ | ✔ |

**Step B — Score survivors (0–100).**
| Criterion | Weight | How |
|---|---|---|
| Retrieval quality | 40 | hit@3 on `golden_retrieval.json` (constitution) / on 10 issue→case queries whose expected case you can confirm *inside the dataset itself* (cases). Ingest ≤ 2,000 sampled rows into a **temporary** Chroma collection for scoring, then delete it |
| Citation completeness | 25 | % rows with identifier (G4 rate) |
| Text richness | 15 | normalised median words |
| Ingest cost (rows × avg length) | 10 | smaller is better, but never below a 400-chunk floor for cases |
| License clarity | 10 | explicit permissive = 10, custom/unknown = 0 |

**Step C — Choose** the top score in each group. **[v1.4] Constitution is required; cases are optional.** If every case dataset fails the gates, `selected.cases` is `null` with a `warnings` entry and the app runs in **constitution-only mode** (§7A.4: `precedent.cases_cited=[]`). **Blueprint tie-break:** if L1 is within 5 points of the top case dataset, choose **L1** (the blueprint's hackathon recommendation: pre-chunked, MIT).

**Step D — Persist** to `config/selected.json` under `"datasets": {"constitution": {...}, "cases": {...}}` with `repo_id`, `revision` (HF commit SHA), `license`, `rows_sampled`, `scores`, `rejected` (with reasons).

### 4.3 Response contract of `POST /datasets/select` (200)
```json
{
  "selected": {
    "constitution": {"id":"C?","repo_id":"…","revision":"<sha>","license":"…","total_score":0},
    "cases":        {"id":"L?","repo_id":"…","revision":"<sha>","license":"MIT","total_score":0}
  },
  "evaluated": [{"id":"C1","repo_id":"…","passed_gates":false,"failed":["G3"],"scores":null}],
  "selected_at": "ISO-8601"
}
```

---

### 4.4 [+v1.3] Manual dataset list (download yourself, then feed the RAG)

Use this when a download fails (network, rate limit, gated repo) or you simply prefer to fetch files by hand. The app shows this same list at `GET /datasets/manual-manifest` (#52) with a live *present / missing* status.

**How:** download the file(s) → put them in `manual_data/<ID>/` (e.g. `manual_data/L1/`; mounted at `/app/data/manual/L1/` in Docker) → call `POST /ingest/manual` (#53), **or** upload through `POST /ingest/upload` (#54) / the main screen's *Upload dataset* button. Every manual import must declare `source_url` and `licence` (provenance is required — records without it are `UNVERIFIED`).

**Blueprint datasets**
| ID | Kind | What | URL | Format to get | Notes |
|---|---|---|---|---|---|
| **C1** | constitution | `Sharathhebbar24/Indian-Constitution` | https://huggingface.co/datasets/Sharathhebbar24/Indian-Constitution | CSV | ⚠ a public commit view shows columns *Part / Subject / Articles* → may be an **index, not full text**. The G3/G4 gates will tell you; if it fails, use C2, X1 or X2 |
| **C2** | constitution | `nisaar` constitution Q&A set (blueprint name `Constitution_of_India`) | https://huggingface.co/datasets/nisaar/Constitution_Of_India_Instruction_Set | parquet/CSV (Files tab) | the live repo name differs from the blueprint — verify; Q&A pairs, check licence |
| **C3** | constitution | Kaggle "Constitution of India FAQ Dataset" | https://www.kaggle.com/datasets — search *Constitution of India FAQ* | CSV | **exact URL not verified** (couldn't confirm it); needs a Kaggle login to download |
| **L1** ⭐ | cases | `vihaannnn` Chunked Indian Supreme Court Judgements (blueprint name `…-Judgements-Chunked`) | https://huggingface.co/datasets/vihaannnn/Chunked-Indian-Supreme-Court-Judgements | `.txt` chunk files (e.g. `Recursive-Chunker-34.txt`) | English, MIT, ~10K–100K chunks; blueprint's hackathon pick. Download the whole repo (Files and versions tab, or `huggingface-cli download --repo-type dataset vihaannnn/Chunked-Indian-Supreme-Court-Judgements`) |
| **L2** | cases | `KanoonGPT/indian-case-laws` | https://huggingface.co/datasets/KanoonGPT/indian-case-laws | parquet | card describes *structured metadata* — confirm a **full-text column** exists; licence not verified |
| **L3** | cases | Kaggle "Indian Supreme Court Judgments" (Pradeep Vanga) | https://www.kaggle.com/datasets — search *Indian Supreme Court Judgments* (publisher Pradeep Vanga) | archive (CSV/JSON/PDF) | **exact URL not verified**; large; needs a Kaggle login |

**Optional extras (not in the blueprint — opt-in, `"extra":true` in the manifest)**
| ID | Kind | What | URL | Notes |
|---|---|---|---|---|
| **X1** | constitution | `RaagulQB/Indian-Constitution-Instruct-test` | https://huggingface.co/datasets/RaagulQB/Indian-Constitution-Instruct-test | search snippet shows `text` pages of the full pocket-edition Constitution ("as on 26 Nov 2021", through the 105th Amendment) + generated Q&A. **Licence not checked; Q&A parts are machine-generated — ignore them, ingest only the `text` column** |
| **X2** | constitution | **Official** Constitution PDFs, Dept. of Legal Affairs | https://legislative.gov.in/constitution-of-india (English, Hindi, regional languages; also https://legislative.gov.in/document-category/constitution-of-india) | the most authoritative text; PDF ingest uses article segmentation by regex. Read https://legislative.gov.in/website-policy before reuse. This is also the default *scrape* source `pub_constitution_legislative` |

**Constitution is the verification backbone:** if C1/C2/C3 all fail the gates, **X2 (official PDF) is the recommended fallback** because it carries the real Article text and numbers.

**File handling rules (apply to every manual/uploaded file):**
- Accepted: `.csv .json .jsonl .parquet .txt .pdf` (≤ 200 MB per upload). Archives (`.zip/.tar`) are **listed, not auto-extracted** (zip-slip risk) — extract them yourself into `manual_data/<ID>/`.
- Text column auto-detected (longest text field); override with `text_column`. Constitution identifiers come from an `article_no` column or the regex `\bArticle\s+(\d+[A-Z]?)`; case metadata from columns or the first lines of the chunk (`X v. Y`, year).
- Files pass the same gates G3–G5 (text length, citable identifier ≥ threshold, English) and then the §7A record store. `source_kind:"manual_import"`, `source_url` + `licence` (as you declare them), `sha256` of the file.
- Re-importing the same file is idempotent.

## 5. Ingestion (after both selectors have run)

- `constitution_db` ← chosen constitution dataset. Chunk ≤ 350 tokens, overlap 40, **never split an Article across its identifier**. Metadata: `{article_no, title, part, source_repo, revision}`.
- `cases_db` ← chosen case dataset (cap with `max_chunks`, default 5,000 for hackathon speed). Metadata: `{case_title, year, court, chunk_id, source_repo, revision}`.
- Embed with the selected embedding model, batch 64, normalised vectors, cosine space.
- **[+v1.1]** Every chunk is **also** written verbatim into the SQLite record store (§7A.1) with `sha256`, `source_repo`, `revision`, `row_ref`; the Chroma id equals the SQLite id. Ingestion fails loudly if a chunk has no text or no provenance. Record `dataset_as_of` (HF commit date).
- Ingestion is **idempotent** (deterministic IDs = sha1 of `source|chunk_id`); re-running must not duplicate.
- All downloads go through `safe_request()` or the official `huggingface_hub` client with the host allowlist enforced.

---

## 6. API CONTRACT — every function has an endpoint (56 endpoints)

**Base URL (local):** `http://127.0.0.1:8000` · **Interactive docs:** `http://127.0.0.1:8000/docs`
**Content-Type:** `application/json` unless an endpoint says `multipart/form-data`.
**Errors (all endpoints):** `{"error":{"code":"…","message":"…"}}` with the correct HTTP status. **Every response carries `X-Request-ID`.**
**Language codes (6):** `en`, `hi`, `bn`, `mr`, `kn`, `ml`. Where an endpoint says `auto`, the language is detected (§7B). Any other language → `422 UNSUPPORTED_LANGUAGE` (response lists the 6 supported codes).
**Voice IDs** are URL-safe strings: `groq-troy`, `piper-hi_IN-pratham-medium`, `mms-kn` (no colons or slashes).
Endpoints **#1–#22 are unchanged from v1.0** except for the **additive** fields marked `[+v1.1]`. Endpoints **#23–#47 are new**.

### 6.1 Endpoint index

| # | Method | Explicit URL | Function (one line) | Since |
|---|---|---|---|---|
| 1 | GET | `http://127.0.0.1:8000/health` | Liveness + readiness (keys, DB, SQLite integrity, fonts, TTS) | v1.0 |
| 2 | GET | `http://127.0.0.1:8000/compliance/allowlist` | Permitted outbound hosts + whether public scraping is enabled | v1.0 |
| 3 | GET | `http://127.0.0.1:8000/compliance/report` | Audit log of every outbound call + violations | v1.0 |
| 4 | GET | `http://127.0.0.1:8000/models/available` | Live Groq model IDs ∩ blueprint candidates | v1.0 |
| 5 | POST | `http://127.0.0.1:8000/models/select` | Benchmark + choose LLM / STT / embedding | v1.0 |
| 6 | GET | `http://127.0.0.1:8000/models/selected` | Read the persisted model choice | v1.0 |
| 7 | GET | `http://127.0.0.1:8000/datasets/candidates` | List candidate datasets with gate pre-checks | v1.0 |
| 8 | POST | `http://127.0.0.1:8000/datasets/select` | Gate + score + choose constitution & case datasets | v1.0 |
| 9 | GET | `http://127.0.0.1:8000/datasets/selected` | Read the persisted dataset choice | v1.0 |
| 10 | POST | `http://127.0.0.1:8000/ingest/constitution` | Build `constitution_db` + verbatim record store | v1.0 |
| 11 | POST | `http://127.0.0.1:8000/ingest/cases` | Build `cases_db` + verbatim record store | v1.0 |
| 12 | GET | `http://127.0.0.1:8000/ingest/status` | Row/vector counts per collection | v1.0 |
| 13 | POST | `http://127.0.0.1:8000/transcribe` | Audio → text (6 languages, auto-detect) | v1.0 |
| 14 | POST | `http://127.0.0.1:8000/translate/to-english` | Any supported language → English | v1.0 |
| 15 | POST | `http://127.0.0.1:8000/retrieve/constitution` | Raw vector retrieval of Articles (internal-style, unverified view) | v1.0 |
| 16 | POST | `http://127.0.0.1:8000/retrieve/cases` | Raw vector retrieval of judgments (internal-style, unverified view) | v1.0 |
| 17 | POST | `http://127.0.0.1:8000/validate/constitutional` | Step-1 validation against **verified** Articles | v1.0 |
| 18 | POST | `http://127.0.0.1:8000/validate/precedent` | Step-2 revalidation against **verified** cases | v1.0 |
| 19 | POST | `http://127.0.0.1:8000/translate/from-english` | English → any supported language | v1.0 |
| 20 | POST | `http://127.0.0.1:8000/analyze-issue` | Full text pipeline, replies in the user's language | v1.0 |
| 21 | POST | `http://127.0.0.1:8000/receipt` | Build the PDF receipt for an analysis | v1.0 |
| 22 | GET | `http://127.0.0.1:8000/receipt/{receipt_id}/download` | Download the PDF | v1.0 |
| 23 | GET | `http://127.0.0.1:8000/languages` | List the 6 supported languages + capabilities | **NEW** |
| 24 | POST | `http://127.0.0.1:8000/language/detect` | Detect language/script of a text | **NEW** |
| 25 | POST | `http://127.0.0.1:8000/search/constitution` | **Search + verify** constitutional provisions | **NEW** |
| 26 | POST | `http://127.0.0.1:8000/search/cases` | **Search + verify** case history | **NEW** |
| 27 | GET | `http://127.0.0.1:8000/constitution/articles/{article_no}` | Exact, verified lookup of one Article | **NEW** |
| 28 | GET | `http://127.0.0.1:8000/cases/{record_id}` | Exact, verified lookup of one case record | **NEW** |
| 29 | POST | `http://127.0.0.1:8000/verify/article` | Does this Article exist? Is this quote verbatim? | **NEW** |
| 30 | POST | `http://127.0.0.1:8000/verify/case` | Does this case exist in the dataset? | **NEW** |
| 31 | POST | `http://127.0.0.1:8000/verify/citations` | Batch-verify any Articles/cases/quotes/free text | **NEW** |
| 32 | GET | `http://127.0.0.1:8000/voices` | List selectable voices (filter by language) | **NEW** |
| 33 | GET | `http://127.0.0.1:8000/voices/{voice_id}/sample` | Audio preview of one voice | **NEW** |
| 34 | GET | `http://127.0.0.1:8000/users/{user_id}/preferences` | Read a user's voice/language preferences | **NEW** |
| 35 | PUT | `http://127.0.0.1:8000/users/{user_id}/preferences` | Save voice/language preferences | **NEW** |
| 36 | POST | `http://127.0.0.1:8000/tts` | Text → speech in a chosen voice | **NEW** |
| 37 | GET | `http://127.0.0.1:8000/audio/{audio_id}` | Fetch generated speech audio | **NEW** |
| 38 | POST | `http://127.0.0.1:8000/voice/command` | Understand spoken control commands | **NEW** |
| 39 | POST | `http://127.0.0.1:8000/voice/analyze` | Voice in → legal answer → voice out (one call) | **NEW** |
| 40 | POST | `http://127.0.0.1:8000/tts/select` | Test + choose TTS engine/voices per language | **NEW** |
| 41 | GET | `http://127.0.0.1:8000/tts/selected` | Read persisted TTS choice | **NEW** |
| 42 | POST | `http://127.0.0.1:8000/metadata/record` | Record English-language metadata for any-language input | **NEW** |
| 43 | GET | `http://127.0.0.1:8000/metadata/{metadata_id}` | Read one metadata record | **NEW** |
| 44 | GET | `http://127.0.0.1:8000/metadata?user_id=…` | List metadata records | **NEW** |
| 45 | GET | `http://127.0.0.1:8000/analyses/{analysis_id}` | Read a stored analysis | **NEW** |
| 46 | POST | `http://127.0.0.1:8000/ingest/reset` | Wipe a collection (needed when embedding model changes) | **NEW** |
| 47 | DELETE | `http://127.0.0.1:8000/users/{user_id}/data` | Erase everything stored for a user | **NEW** |
| 48 | GET | `http://127.0.0.1:8000/` | **Main screen** (HTML UI) — must render with no keys | **NEW v1.2** |
| 49 | GET | `http://127.0.0.1:8000/setup/status` | Which keys are set (booleans only), which features are available/degraded, knowledge-base readiness | **NEW v1.2** |
| 50 | POST | `http://127.0.0.1:8000/setup/bootstrap` | One click first-run: select datasets → ingest → (if key set) select models + TTS | **NEW v1.2** |
| 51 | GET | `http://127.0.0.1:8000/setup/jobs/{job_id}` | Progress of a bootstrap / scrape job | **NEW v1.2** |
| 52 | GET | `http://127.0.0.1:8000/datasets/manual-manifest` | The manual dataset list (§4.4) with URLs and live present/missing status | **NEW v1.3** |
| 53 | POST | `http://127.0.0.1:8000/ingest/manual` | Ingest files you placed in `manual_data/<ID>/` | **NEW v1.3** |
| 54 | POST | `http://127.0.0.1:8000/ingest/upload` | Upload a dataset file and ingest it | **NEW v1.3** |
| 55 | GET | `http://127.0.0.1:8000/scrape/sources` | Public-source registry + robots.txt/terms status + whether scraping is enabled | **NEW v1.3** |
| 56 | POST | `http://127.0.0.1:8000/ingest/scrape` | Scrape an approved public source into the knowledge base (flag-gated) | **NEW v1.3** |

**Fastest first-time run (v1.2):** `48 → 49 → 50 → 51 (poll until done) → 25/26 → rest`. Equivalent long form below.

**If a download fails (v1.3/1.4):** `52 → (download files) → 53 or 54 → 12`. **Optional scraping:** `55 → 56 → 51`.

**First-time run order:** `1 → 2 → 4 → 5 → 7 → 8 → 10 → 11 → 12 → 5 (force_refresh) → 6 → 9 → 40 → 41 → 23 → 24 → 13…22 → 25…31 → 32…39 → 42…45 → 47 → 3`.

---

### 6.2 Group A — Health & compliance

#### #1 · GET `http://127.0.0.1:8000/health`
**Function:** Tells you whether the server is alive and ready to serve. Call first after start-up and before any demo. It checks the Groq key exists (never returns it), the embedding model is loaded, vector counts, SQLite record-store integrity, whether fonts for all 6 scripts are present, and whether TTS is ready.
**200:**
```json
{"status":"ok","version":"1.1.0","groq_key_present":true,"embedding_loaded":true,
 "collections":{"constitution_db":0,"cases_db":0},
 "record_store":{"ok":true,"constitution_records":0,"case_records":0},
 "fonts_present":{"latin":true,"devanagari":true,"bengali":true,"kannada":true,"malayalam":true},
 "tts_ready":{"en":true,"hi":true,"bn":true,"mr":true,"kn":false,"ml":true}}
```

#### #2 · GET `http://127.0.0.1:8000/compliance/allowlist`
**Function:** Shows the only hosts the server may contact and whether public-source scraping is enabled. `scraping_allowed` mirrors `ALLOW_PUBLIC_SCRAPING` (default `false`); when `false`, `scrape_hosts` is empty. There is no AWS/S3 host in any mode.
**200:** `{"scraping_allowed":false,"allowed_hosts":["api.groq.com","huggingface.co","*.hf.co","*.huggingface.co","www.kaggle.com"],"scrape_hosts":[],"scraping_flag":"ALLOW_PUBLIC_SCRAPING","font_hosts":["github.com","raw.githubusercontent.com"]}`

#### #3 · GET `http://127.0.0.1:8000/compliance/report`
**Function:** Audit log of every outbound request made since start-up (host, path, method, time, purpose). `violations` must be `[]` after any full run.
**200:** `{"total_calls":0,"calls":[{"host":"api.groq.com","path":"/openai/v1/models","method":"GET","ts":"…","purpose":"model discovery"}],"violations":[]}`

---

### 6.3 Group B — Model & dataset selection

#### #4 · GET `http://127.0.0.1:8000/models/available`
**Function:** Calls Groq's `GET https://api.groq.com/openai/v1/models` and shows which blueprint candidates are actually live today, and which are gone (e.g. deprecated).
**200:** `{"source":"https://api.groq.com/openai/v1/models","eligible":[{"model_id":"…","role":"llm|stt"}],"ineligible_candidates":[{"model_id":"…","reason":"…"}]}`

#### #5 · POST `http://127.0.0.1:8000/models/select`
**Function:** Runs the evidence-based model selection of §3 (availability → benchmark on all 6 languages → pick LLM, STT, embedding) and saves it. Re-run with `force_refresh:true` after ingestion to finalise the embedding choice.
**Request:** `{"force_refresh":false,"allow_out_of_list":false,"benchmark_size":"small"}`
**200:** per §3.4, **plus `[+v1.1]`** `selected.translation_model_by_lang` (best translator per language, e.g. `{"ml":"…","mr":"…"}`) and `languages_benchmarked:["hi","bn","mr","kn","ml"]`.
**Errors:** `409 NO_ELIGIBLE_LLM` · `502` Groq unreachable.

#### #6 · GET `http://127.0.0.1:8000/models/selected`
**Function:** Returns the persisted model choice that every pipeline function uses. **200:** the `selected` object. **404 `NOT_SELECTED`** if #5 never ran.

#### #7 · GET `http://127.0.0.1:8000/datasets/candidates`
**Function:** Lists the 6 blueprint datasets (C1–C3, L1–L3) with a quick pre-check (reachable? licence? has text? median words?) — no ingestion.
**200:** `{"constitution":[{"id":"C1","repo_id":"…","reachable":true,"license":"…","precheck":{"has_text":true,"median_words":0}}],"cases":[…]}`

#### #8 · POST `http://127.0.0.1:8000/datasets/select`
**Function:** Applies the hard gates and scoring of §4 and persists the winning constitution dataset and case dataset (with HF commit SHA and licence).
**Request:** `{"force_refresh":false}` · **200:** per §4.3 (`cases` may be `null` + `warnings` [v1.4]) · **409 `NO_ELIGIBLE_DATASET`** only when **no constitution** dataset passes (lists per-candidate failures).

#### #9 · GET `http://127.0.0.1:8000/datasets/selected`
**Function:** Returns the persisted dataset choice. **404 `NOT_SELECTED`** if #8 never ran.

---

### 6.4 Group C — Ingestion

#### #10 · POST `http://127.0.0.1:8000/ingest/constitution`
**Function:** Downloads the selected constitution dataset (official Hub client only), chunks it, stores each chunk **verbatim with a SHA-256 hash in the SQLite record store (`data/legal.sqlite`, with FTS5 index)**, and stores its embedding in `constitution_db`. Idempotent.
**Request:** `{"max_rows":null}` · **200:** `{"collection":"constitution_db","chunks_added":0,"records_added":0,"source_repo":"…","revision":"…","embedding_model":"…","dataset_as_of":"YYYY-MM-DD"}` · **412 `DATASET_NOT_SELECTED`**.

#### #11 · POST `http://127.0.0.1:8000/ingest/cases`
**Function:** Same as #10 for the case-law dataset into `cases_db` + SQLite `case_records`.
**Request:** `{"max_chunks":5000}` · **200:** same shape, `"collection":"cases_db"` · **412** as above.

#### #12 · GET `http://127.0.0.1:8000/ingest/status`
**Function:** Shows how many records/vectors exist per collection and verifies they match (every vector id must exist in SQLite).
**200:** `{"constitution_db":{"count":0,"records":0,"source_repo":"…","consistent":true},"cases_db":{"count":0,"records":0,"source_repo":"…","consistent":true},"embedding_model":"…"}`

#### #46 · POST `http://127.0.0.1:8000/ingest/reset` — **NEW**
**Function:** Deletes a collection and its SQLite records so you can re-ingest (mandatory after changing the embedding model, and useful if a dataset is re-selected).
**Request:** `{"collection":"constitution_db|cases_db|all","confirm":true}` · **200:** `{"reset":["constitution_db"],"remaining":{"constitution_db":0,"cases_db":0}}` · **422** if `confirm` is not `true`.

---

### 6.5 Group D — Language handling (NEW)

#### #23 · GET `http://127.0.0.1:8000/languages`
**Function:** Lists the languages the app supports and what each supports (speech-to-text, text-to-speech, PDF font). Clients use it to build the language/voice UI.
**200:**
```json
{"count":6,"languages":[
 {"code":"en","name":"English","native_name":"English","script":"Latin","stt":true,"tts":true,"pdf_font":"NotoSans"},
 {"code":"hi","name":"Hindi","native_name":"हिन्दी","script":"Devanagari","stt":true,"tts":true,"pdf_font":"NotoSansDevanagari"},
 {"code":"bn","name":"Bengali","native_name":"বাংলা","script":"Bengali","stt":true,"tts":true,"pdf_font":"NotoSansBengali"},
 {"code":"mr","name":"Marathi","native_name":"मराठी","script":"Devanagari","stt":true,"tts":true,"pdf_font":"NotoSansDevanagari"},
 {"code":"kn","name":"Kannada","native_name":"ಕನ್ನಡ","script":"Kannada","stt":true,"tts":"conditional","pdf_font":"NotoSansKannada"},
 {"code":"ml","name":"Malayalam","native_name":"മലയാളം","script":"Malayalam","stt":true,"tts":true,"pdf_font":"NotoSansMalayalam"}]}
```
(`tts:"conditional"` for Kannada = depends on the non-commercial MMS model flag, §7C.)

#### #24 · POST `http://127.0.0.1:8000/language/detect`
**Function:** Detects which of the 6 languages a text is written in (and its script), so the app can reply in the same language. Used internally by #20 and #39; exposed for clients and tests.
**Request:** `{"text":"माझी जमीन जबरदस्तीने घेतली आहे"}`
**200:** `{"language":"mr","confidence":0.97,"script":"Devanagari","method":"lingua|script|whisper","romanized":false,"alternatives":[{"language":"hi","confidence":0.02}]}`
**Errors:** `422 UNSUPPORTED_LANGUAGE` (e.g. Tamil text) · `422 LANGUAGE_UNDETECTED` if confidence < 0.60 and text < 4 words.

---

### 6.6 Group E — Search & verification (NEW) — the anti-hallucination API

Every result below is re-read from the SQLite record store by id, its SHA-256 re-checked, and its provenance (`source_repo`, `revision`, `row_ref`) attached **before it is returned**. Details of the rules are in §7A.

#### #25 · POST `http://127.0.0.1:8000/search/constitution`
**Function:** Searches the Constitution dataset (exact / lexical / semantic / hybrid) and returns only provisions that pass verification. The query may be in any of the 6 languages; it is translated to English first.
**Request:**
```json
{"query":"police detained me without telling the reason","lang":"auto","mode":"hybrid","top_k":5,"min_score":0.45,"verified_only":true}
```
`mode`: `exact` (Article number), `lexical` (FTS5/BM25), `semantic` (Chroma), `hybrid` (default, reciprocal-rank fusion).
**200:**
```json
{"query_en":"…","mode":"hybrid","dataset_as_of":"YYYY-MM-DD",
 "results":[{"record_id":"con_…","article_no":"22","title":"…","part":"III","text":"<verbatim>","score":0.0,
   "verification":{"status":"VERIFIED","integrity_ok":true,
     "provenance":{"source_repo":"…","revision":"<sha>","row_ref":"…"},"corroborated_by":[]}}],
 "dropped_unverified":0}
```
**Errors:** `412 COLLECTION_EMPTY` · `422` bad mode/language.

#### #26 · POST `http://127.0.0.1:8000/search/cases`
**Function:** Same as #25 for case history. Results carry the case title/year/court **as stored in the dataset record** (never LLM-generated).
**Request:** `{"query":"illegal detention without grounds","lang":"auto","mode":"hybrid","top_k":5,"articles":["21","22"],"min_score":0.45,"verified_only":true}`
**200:** `{"query_en":"…","results":[{"record_id":"case_…","case_title":"…","year":0,"court":"…","text":"<verbatim chunk>","score":0.0,"verification":{…same as #25…}}],"dropped_unverified":0,"dataset_as_of":"…"}`

#### #27 · GET `http://127.0.0.1:8000/constitution/articles/{article_no}`
**Function:** Exact, verified lookup of one Article, e.g. `http://127.0.0.1:8000/constitution/articles/21`. No fuzzy matching: `21` and `21A` are different Articles.
**200:** `{"article_no":"21","records":[{"record_id":"con_…","title":"…","text":"<verbatim>","verification":{…}}],"dataset_as_of":"…"}`
**404 `ARTICLE_NOT_FOUND`** if the dataset has no such Article (this is the correct answer for e.g. `9999`).

#### #28 · GET `http://127.0.0.1:8000/cases/{record_id}`
**Function:** Exact, verified lookup of one case chunk by its record id (as returned by #26). **200:** one result object as in #26. **404 `CASE_RECORD_NOT_FOUND`**.

#### #29 · POST `http://127.0.0.1:8000/verify/article`
**Function:** Answers two questions: (a) does this Article exist in the verified dataset? (b) if a quote is supplied, is it **verbatim** (whitespace/case/quote-mark normalised) from that Article's record? Use to fact-check any statement before showing it.
**Request:** `{"article_no":"21","claimed_text":"No person shall be deprived of his life or personal liberty except according to procedure established by law."}` (`claimed_text` optional)
**200:** `{"exists":true,"status":"VERIFIED","record_id":"con_…","quote_match":{"checked":true,"verbatim":true,"similarity":1.0,"closest_text":null},"provenance":{…}}`
When the quote is not verbatim: `verbatim:false`, `similarity` < 1, `closest_text` = the real text. When the Article does not exist: `{"exists":false,"status":"UNVERIFIED"}` (HTTP 200).

#### #30 · POST `http://127.0.0.1:8000/verify/case`
**Function:** Checks whether a named case exists in the verified case dataset (case-insensitive, fuzzy ≥ 0.95 on title, and year must match if given). Never "confirms" a case that is not in the dataset, even if it is a real famous case — the answer is *"not found in the verified dataset"*.
**Request:** `{"case_title":"…","year":1978,"claimed_text":null}`
**200:** `{"exists":true,"status":"VERIFIED","matches":[{"record_id":"case_…","case_title":"…","year":0,"similarity":0.98}],"quote_match":{"checked":false}}`

#### #31 · POST `http://127.0.0.1:8000/verify/citations`
**Function:** Batch verifier used by the pipeline and available to clients. Give it any mix of Articles, cases, quotes, and/or free text; free text is scanned for `Article <n>` mentions, which are all verified.
**Request:**
```json
{"articles":["21","22"],"cases":[{"case_title":"…","year":1978}],
 "quotes":[{"record_id":"con_…","quote":"…"}],"text":"Under Article 999 you may…"}
```
**200:** `{"all_verified":false,"articles":[{"article_no":"21","status":"VERIFIED"}],"cases":[{"case_title":"…","status":"UNVERIFIED"}],"quotes":[{"record_id":"con_…","verbatim":true}],"unverified_mentions":["Article 999"]}`

---

### 6.7 Group F — Pipeline (existing, extended)

#### #13 · POST `http://127.0.0.1:8000/transcribe`
**Function:** Speech → text using Groq Whisper (`POST https://api.groq.com/openai/v1/audio/transcriptions`). **Voice input is mandatory in the app.** Works for all 6 languages; language is auto-detected if omitted. Flags low-confidence transcripts so the user can confirm before any legal analysis runs (a wrong transcript = wrong law).
**Request:** `multipart/form-data` — `audio` (mp3/wav/m4a/webm/ogg, ≤ 25 MB), `language` (`en|hi|bn|mr|kn|ml`, optional).
**200:**
```json
{"transcript_id":"tr_…","text":"…","detected_language":"mr","stt_model":"whisper-large-v3","duration_s":0,
 "avg_logprob":-0.3,"needs_confirmation":false}
```
`needs_confirmation:true` when `avg_logprob` < −0.8 or `no_speech_prob` > 0.6 (expected more often for `kn`/`ml`). **Errors:** `415`, `413`, `422 UNSUPPORTED_LANGUAGE`.

#### #14 · POST `http://127.0.0.1:8000/translate/to-english`
**Function:** Translates a user's text to English so it matches the English legal datasets. `input_lang:"auto"` is allowed `[+v1.1]`. If already English → returned unchanged, no LLM call. Uses `translation_model_by_lang` when available.
**Request:** `{"text":"আমার জমি জোর করে নেওয়া হয়েছে","input_lang":"bn"}` · **200:** `{"english_text":"…","input_lang":"bn","llm_model":"…"}` · **422** for unsupported language (e.g. `fr`).

#### #15 · POST `http://127.0.0.1:8000/retrieve/constitution`
**Function:** Low-level vector retrieval of Articles for an English query (the raw building block). Prefer #25 for anything user-facing, because #25 verifies.
**Request:** `{"query_en":"police detained me without telling the reason","top_k":3}` · **200:** `{"results":[{"article_no":"22","title":"…","text":"…","score":0.0,"id":"…"}],"top_k":3}`
`[+v1.1]` each result also has `record_id` and `verification.status`; unverified hits are dropped.

#### #16 · POST `http://127.0.0.1:8000/retrieve/cases`
**Function:** Low-level vector retrieval of judgments, biased by identified Articles. Prefer #26 user-facing.
**Request:** `{"query_en":"illegal detention without grounds","articles":["21","22"],"top_k":3}` · **200:** `{"results":[{"case_title":"…","year":0,"court":"…","text":"…","score":0.0,"id":"…"}],"top_k":3}` (+ `record_id`, `verification.status` `[+v1.1]`). Query text = issue + `" Articles " + join(articles)`.

#### #17 · POST `http://127.0.0.1:8000/validate/constitutional`
**Function:** Step 1. Checks the user's issue against **verified** Articles only and returns Schema A (§7.5). `[+v1.1]` Every statement carries `supported_by` record ids and verbatim `evidence_quotes`; the result is passed through the verifier (§7A) and returns `verification_report`.
**Request:** `{"query_en":"…","articles":null}` (`null` → search internally via #25 logic) · **200:** Schema A · **200 with `status:"NO_VERIFIED_CONTEXT"`** and no analysis if nothing verified/relevant was found.

#### #18 · POST `http://127.0.0.1:8000/validate/precedent`
**Function:** Step 2. Re-validates the Step-1 conclusion against **verified** case records and returns Schema B. If no verified case is found it says so and returns `cases_cited:[]` — it never invents a precedent.
**Request:** `{"query_en":"…","constitutional_findings":{},"cases":null}` (empty/`null` → computed) · **200:** Schema B + `verification_report`.

#### #19 · POST `http://127.0.0.1:8000/translate/from-english`
**Function:** Translates English guidance into any of the 6 languages. Article numbers (ASCII digits) and case names stay in Latin form. `[+v1.1]` Post-translation check confirms every Article number/case name survived (§7.5).
**Request:** `{"text":"…","output_lang":"ml"}` · **200:** `{"translated_text":"…","output_lang":"ml","llm_model":"…","post_check":{"articles_preserved":true,"cases_preserved":true}}`

#### #20 · POST `http://127.0.0.1:8000/analyze-issue`
**Function:** The full text pipeline (§7.1). **The reply is always written in the same language as the user's input** (§7B). All legal content passes the verification gate (§7A) before and after the LLM. Also auto-records English metadata (§7D).
**Request (`[+v1.1]` fields optional):**
```json
{"user_id":"u_123","text":"माझी जमीन जबरदस्तीने घेतली आहे","input_lang":"auto","output_lang":"same",
 "transcript_id":null,"consent_to_store":true}
```
Provide `text` **or** `transcript_id`. `output_lang` defaults to `"same"`; a different value is rejected with `422 REPLY_LANG_MISMATCH` unless `"force_output_lang":true` is also sent.
**200:**
```json
{"analysis_id":"an_…","status":"OK","timestamp":"ISO-8601","user_id":"u_123",
 "input_lang":"mr","output_lang":"mr","reply_lang":"mr",
 "lang_detection":{"language":"mr","confidence":0.97,"method":"lingua"},
 "original_text":"…","english_text":"…",
 "constitutional":{…Schema A…},"precedent":{…Schema B…},
 "final_guidance_en":"…","final_guidance_localized":"…",
 "sources":[{"kind":"article","record_id":"con_…","article_no":"21","title":"…","excerpt":"<verbatim ≤600 chars>","source_repo":"…","revision":"…"}],
 "verification_report":{"all_verified":true,"dropped_items":0,"unverified_mentions":[]},
 "currency_notice":"Source datasets are snapshots dated YYYY-MM-DD; later amendments or judgments may not be reflected.",
 "models_used":{"llm":"…","stt":null,"embedding":"…"},
 "datasets_used":{"constitution":"…","cases":"…"},
 "disclaimer":"AI-generated informational summary, not formal legal counsel.",
 "disclaimer_localized":"…","metadata_id":"md_…",
 "timings_ms":{"translate_in":0,"search":0,"validate1":0,"validate2":0,"verify":0,"translate_out":0}}
```
`status:"NO_VERIFIED_CONTEXT"` (HTTP 200): `constitutional` and `precedent` are `null`, and `final_guidance_localized` is the fixed refusal string of §7.6 in the user's language.
**Errors:** `422` missing text/transcript or unsupported language · `412 NOT_READY` (models/datasets not selected or collections empty).

#### #21 · POST `http://127.0.0.1:8000/receipt`
**Function:** Generates the downloadable PDF receipt for a stored analysis, in the reply language, using the right Noto font. `[+v1.1]` Includes the verbatim **Sources** block and verification status, and works for `NO_VERIFIED_CONTEXT` analyses too (receipt states that no guidance was given).
**Request:** `{"analysis_id":"an_…"}` · **201:** `{"receipt_id":"rc_…","download_url":"http://127.0.0.1:8000/receipt/rc_…/download","created_at":"…"}` · **404** unknown analysis.

#### #22 · GET `http://127.0.0.1:8000/receipt/{receipt_id}/download`
**Function:** Downloads the PDF. **200** `application/pdf`, `Content-Disposition: attachment; filename="receipt_rc_….pdf"`, body starts `%PDF-`, no □ glyphs for any of the 6 scripts. **404** if unknown.

#### #45 · GET `http://127.0.0.1:8000/analyses/{analysis_id}` — **NEW**
**Function:** Returns a stored analysis (the same object #20 returned) so clients can re-open results, re-speak them (#36) or build a receipt later. **200:** analysis object · **404 `ANALYSIS_NOT_FOUND`**.

---

### 6.8 Group G — Voice (NEW)

Voice **input** = #13, #38, #39 (Groq Whisper). Voice **output** = #36, #39 (Groq Orpheus for English; Piper / MMS for Indic — see §7C for why).

#### #40 · POST `http://127.0.0.1:8000/tts/select`
**Function:** Tests every candidate TTS voice per language (downloads from the official Hub, synthesises a fixed test sentence, checks the WAV is non-silent, ≥ 0.5 s, and measures latency), then saves the default voice per language and the list of working voices. Run once after set-up and whenever voices change.
**Request:** `{"force_refresh":false,"allow_noncommercial":false}` (`allow_noncommercial:true` is needed to enable the Kannada MMS voice; also needs env `ALLOW_NONCOMMERCIAL_MODELS=true`).
**200:** `{"selected":{"en":{"default_voice_id":"groq-troy","working":["groq-autumn","groq-diana","groq-hannah","groq-austin","groq-daniel","groq-troy"]},"hi":{…},"bn":{…},"mr":{…},"kn":{"default_voice_id":null,"working":[],"client_tts_required":true},"ml":{…}},"failed":[{"voice_id":"…","reason":"…"}],"selected_at":"…"}`

#### #41 · GET `http://127.0.0.1:8000/tts/selected`
**Function:** Returns the persisted TTS choice. **404 `NOT_SELECTED`** if #40 never ran.

#### #32 · GET `http://127.0.0.1:8000/voices`
**Function:** Lists the voices a user can choose from, optionally filtered by language: `http://127.0.0.1:8000/voices?lang=hi`. Only voices that passed #40 are `available:true`.
**200:**
```json
{"count":0,"voices":[{"voice_id":"piper-hi_IN-priyamvada-medium","lang":"hi","name":"Priyamvada","gender":"female",
  "engine":"piper","license":"…","commercial_ok":true,"available":true,
  "sample_url":"http://127.0.0.1:8000/voices/piper-hi_IN-priyamvada-medium/sample"}]}
```

#### #33 · GET `http://127.0.0.1:8000/voices/{voice_id}/sample`
**Function:** Plays a short sample of that voice, spoken in the voice's own language (fixed, non-legal sentence). **200** `audio/wav`. **404 `VOICE_NOT_FOUND`**.

#### #34 · GET `http://127.0.0.1:8000/users/{user_id}/preferences`
**Function:** Reads the user's saved voice and language preferences (defaults returned if none saved).
**200:** `{"user_id":"u_123","voice_by_lang":{"hi":"piper-hi_IN-priyamvada-medium","en":"groq-troy"},"speaking_rate":1.0,"voice_output_enabled":true,"auto_play":true,"default_lang":"en","consent_to_store":true,"store_original_text":false}`

#### #35 · PUT `http://127.0.0.1:8000/users/{user_id}/preferences`
**Function:** Saves which voice the user wants per language, speaking speed, whether the app speaks answers automatically, a fallback language, and privacy choices. The voice must belong to that language.
**Request:** same shape as #34's response (all fields optional; `speaking_rate` 0.8–1.25, applied with ffmpeg `atempo` since Orpheus has no speed setting).
**200:** the saved object · **422 `VOICE_LANG_MISMATCH`** (e.g. a Hindi voice set for `ml`) · **404 `VOICE_NOT_FOUND`**.

#### #36 · POST `http://127.0.0.1:8000/tts`
**Function:** Converts text to speech in the chosen voice. Voice resolution order: request `voice_id` → user preference for that language → `tts/selected` default. Long text is split by sentence (≤ 1,500 chars total).
**Request:** `{"text":"…","lang":"hi","voice_id":null,"user_id":"u_123","format":"wav","speaking_rate":1.0}`
**200:** `{"audio_id":"au_…","audio_url":"http://127.0.0.1:8000/audio/au_…","voice_id":"…","engine":"piper","lang":"hi","duration_s":0,"format":"wav"}`
**Errors:** `404 VOICE_NOT_FOUND` · `422 VOICE_LANG_MISMATCH` · `503 TTS_UNAVAILABLE_FOR_LANG` (body includes `"client_tts_required":true` — the client should use the device's speech synthesis).

#### #37 · GET `http://127.0.0.1:8000/audio/{audio_id}`
**Function:** Returns the generated audio bytes (`audio/wav`). Files expire after 24 h and are deleted by #47. **404 `AUDIO_NOT_FOUND`**.

#### #38 · POST `http://127.0.0.1:8000/voice/command`
**Function:** Understands short spoken **control commands** in any of the 6 languages and performs them. Closed intent set: `READ_AGAIN`, `STOP`, `SLOWER`, `FASTER`, `CHANGE_VOICE` (slot: `gender` or `name`), `GENERATE_RECEIPT`, `NEW_QUESTION`, `HELP`. A legal question is **not** a command: it returns `intent:"LEGAL_QUERY"` and, if `auto_route=true`, forwards to #39.
**Request:** `multipart/form-data` — `audio` (file) **or** `text` (string, for tests); `user_id`; `auto_route` (bool, default false).
**200:** `{"transcript":"…","detected_language":"hi","intent":"SLOWER","slots":{},"action_result":{"speaking_rate":0.9},"spoken_ack_text":"…","spoken_ack_audio_url":"http://127.0.0.1:8000/audio/au_…","metadata_id":"md_…"}`
Intent classification: keyword seeds per language first, then an LLM call constrained to the closed enum (`temperature 0`); anything uncertain → `UNKNOWN`. Acknowledgements are spoken in the user's language.

#### #39 · POST `http://127.0.0.1:8000/voice/analyze`
**Function:** The full **voice-in → legal answer → voice-out** call: transcribe → detect language → confirm if low-confidence → analyze (same pipeline as #20) → speak the answer in the same language with the user's chosen voice → record metadata.
**Request:** `multipart/form-data` — `audio` (file), `user_id`, `voice_id` (optional), `confirm_low_confidence` (bool, default `true`), `speak` (bool, default `true`).
**200 (OK):** everything in #20's response **plus**
```json
{"transcript":"…","stt":{"model":"…","needs_confirmation":false},
 "spoken":{"audio_id":"au_…","audio_url":"http://127.0.0.1:8000/audio/au_…","voice_id":"…","lang":"mr"}}
```
**200 (`status:"NEEDS_CONFIRMATION"`):** returned instead of an analysis when the transcript is low-confidence and `confirm_low_confidence=true`; body has `transcript`, `transcript_id`, `detected_language`. The client shows/reads the transcript back; once confirmed it calls #20 with `transcript_id`.
What is spoken: `final_guidance_localized` + `disclaimer_localized` (not the verbatim Sources block). For `NO_VERIFIED_CONTEXT`, the localized refusal is spoken.
**Errors:** `415`, `413`, `412 NOT_READY`, `503 TTS_UNAVAILABLE_FOR_LANG` (answer still returned as text with `spoken:null`, `client_tts_required:true`).

---

### 6.9 Group H — Metadata (NEW)

**Rule:** metadata is stored **in English, whatever language the user spoke or wrote.** The original-language text is **not** stored unless the user opted in (`store_original_text:true`).

#### #42 · POST `http://127.0.0.1:8000/metadata/record`
**Function:** Creates an English-language metadata record for an input in any of the 6 languages (voice or text): detects language, transcribes if audio, translates to English, redacts personal identifiers, summarises, classifies the topic, and stores. (#20, #38, #39 call this automatically and return `metadata_id`; this endpoint lets clients record metadata on its own.)
**Request:** `multipart/form-data` — `user_id` (required), `audio` (file, optional) **or** `text` (optional; one of the two is required), `source_endpoint` (optional string), `consent_to_store` (**must be `true`**).
**201:**
```json
{"metadata_id":"md_…","user_id":"u_123","recorded_at":"ISO-8601","input_mode":"voice",
 "detected_language":"mr","detected_language_name_en":"Marathi","script":"Devanagari",
 "english_transcript":"My land was forcibly taken","english_summary":"User reports forcible taking of land.",
 "topic_category":"property_land","intent":"legal_query",
 "entities_en":{"places":[],"dates":[],"amounts":[]},
 "audio":{"duration_s":0,"stt_model":"…"},"reply_language":"mr",
 "models_used":{"llm":"…","stt":"…"},"request_id":"…","transcript_original":null}
```
`topic_category` ∈ `property_land, arrest_detention, police_conduct, employment_labour, family_matrimonial, consumer, discrimination_equality, freedom_of_expression, education, domestic_violence, cyber_crime, other`. `intent` ∈ `legal_query, voice_command, other`.
Redaction before storage: 12-digit Aadhaar-like numbers, 10-digit phone numbers, PAN, e-mail → `[REDACTED_ID]`, `[REDACTED_PHONE]`, `[REDACTED_PAN]`, `[REDACTED_EMAIL]`.
**Errors:** `422 CONSENT_REQUIRED` · `422` neither audio nor text · `422 UNSUPPORTED_LANGUAGE`.

#### #43 · GET `http://127.0.0.1:8000/metadata/{metadata_id}`
**Function:** Reads one record. **200:** the object above · **404 `METADATA_NOT_FOUND`**.

#### #44 · GET `http://127.0.0.1:8000/metadata?user_id=u_123&limit=20`
**Function:** Lists a user's metadata records, newest first. Optional filters: `language=mr`, `topic_category=…`, `from=ISO-8601`, `to=ISO-8601`. **200:** `{"count":0,"records":[…]}`. `user_id` is required (`422` otherwise) — no endpoint may list other users' data.

#### #47 · DELETE `http://127.0.0.1:8000/users/{user_id}/data`
**Function:** Erases everything stored for a user: metadata, analyses, receipts, generated audio, preferences. **200:** `{"deleted":{"metadata":0,"analyses":0,"receipts":0,"audio":0,"preferences":1}}`. Metadata also auto-expires after `METADATA_RETENTION_DAYS` (default 90).


---

### 6.10 Group I — Setup & main screen (NEW in v1.2)

These exist so a judge or a new user can start the app with **no keys**, see a real screen, and get a working knowledge base with one click.

#### #48 · GET `http://127.0.0.1:8000/`
**Function:** Serves the **main screen** (`app/static/index.html`). It must return `200 text/html` within 15 s of container start **with no environment variables set**, and the HTML must contain `<div id="app-root">`. It never calls Groq or any remote host while rendering. What the screen contains is specified in §12.5.

#### #49 · GET `http://127.0.0.1:8000/setup/status`
**Function:** A cheap, always-available readiness report used by the main screen to show *"key not set"* banners and by judges to confirm key-free start-up. Never returns a key value — only `set` / `not_set`.
**200:**
```json
{"version":"1.2.0",
 "keys":{"GROQ_API_KEY":"not_set","HF_TOKEN":"not_set","KAGGLE":"not_set"},
 "features":{
   "voice_input_server":{"available":false,"reason":"KEY_NOT_SET","needs":"GROQ_API_KEY"},
   "voice_input_browser":{"available":"client_side"},
   "legal_reasoning":{"available":false,"reason":"KEY_NOT_SET","needs":"GROQ_API_KEY"},
   "translation":{"available":false,"reason":"KEY_NOT_SET","needs":"GROQ_API_KEY"},
   "search_verify":{"available":false,"reason":"KB_EMPTY","mode":"lexical"},
   "tts_server":{"available":false,"reason":"KEY_NOT_SET","needs":"GROQ_API_KEY"},
   "tts_client":{"available":"client_side"},
   "metadata":{"available":"partial","reason":"KEY_NOT_SET","needs":"GROQ_API_KEY"}},
 "kb":{"ready":false,"constitution_records":0,"case_records":0},
 "selection":{"models":false,"datasets":false,"tts":false},
 "languages":["en","hi","bn","mr","kn","ml"]}
```
`search_verify.mode` is `"hybrid"` when embeddings are loaded, `"lexical"` (SQLite FTS5 only) when they are not — search + verify must work in lexical mode so the key-free demo is useful.

#### #50 · POST `http://127.0.0.1:8000/setup/bootstrap`
**Function:** One-click first-run. Runs, in order: `datasets/select` → `ingest/constitution` → `ingest/cases` (capped) → *if `GROQ_API_KEY` is set:* `models/select` → `tts/select`. It needs **no key** for the dataset steps (public Hugging Face downloads through the allowlisted client; `HF_TOKEN` optional). Steps that need a missing key are marked `skipped` with `reason:"KEY_NOT_SET"`, never failed. Idempotent: re-running does not duplicate records. **[v1.3]** If a dataset cannot be downloaded, that step ends `needs_manual` (not `failed`) with `detail` pointing at `GET /datasets/manual-manifest`, so the UI can show *"Download these files and upload them"*.
**Body:** `{"max_case_chunks":2000,"max_constitution_rows":null,"select_models":"auto"}`
**202:** `{"job_id":"job_ab12cd34","status":"queued","poll_url":"<base>/setup/jobs/job_ab12cd34"}`
**Errors:** `422` if `max_case_chunks < 1`; `409 JOB_RUNNING` if a bootstrap is already running (return the running `job_id` in the error body).

#### #51 · GET `http://127.0.0.1:8000/setup/jobs/{job_id}`
**Function:** Progress of a bootstrap job (the UI polls this every 2 s and draws a progress bar).
**200:** `{"job_id":"…","status":"queued|running|succeeded|partial|failed","percent":100,"steps":[{"name":"datasets_select","status":"succeeded","detail":"…","started_at":"…","ended_at":"…"},{"name":"models_select","status":"skipped","reason":"KEY_NOT_SET"}]}`
`partial` = every non-skippable step succeeded but some steps were skipped for a missing key. **404 `JOB_NOT_FOUND`** for an unknown id.

---

### 6.11 Group J — Manual datasets & public-source scraping (NEW in v1.3)

#### #52 · GET `http://127.0.0.1:8000/datasets/manual-manifest`
**Function:** Returns the manual dataset list from §4.4 (ID, kind, name, **URL**, expected format, licence note, `extra` flag) and checks `data/manual/<ID>/` to say what is present. Use it to know exactly what to download and where to put it. No key needed. **[v1.4]** Also returns `assets` (embedding model, Piper voices, MMS-kn — §0A.4) with `status` and URL.
**200:**
```json
{"manual_dir":"/app/data/manual",
 "datasets":[
  {"id":"L1","kind":"cases","name":"vihaannnn Chunked Indian Supreme Court Judgements","url":"https://huggingface.co/datasets/vihaannnn/Chunked-Indian-Supreme-Court-Judgements",
   "expected_format":"txt chunks","extra":false,"licence_note":"MIT (verify on the repo)","folder":"manual_data/L1",
   "status":"missing","files_found":0,"next_action":"Download the repo files into manual_data/L1/ then POST /ingest/manual"},
  {"id":"X2","kind":"constitution","name":"Official Constitution PDFs (legislative.gov.in)","url":"https://legislative.gov.in/constitution-of-india","extra":true,"status":"present","files_found":1}
 ]}
```

#### #53 · POST `http://127.0.0.1:8000/ingest/manual`
**Function:** Reads the files in `data/manual/<dataset_id>/`, applies the gates G3–G5, chunks, embeds (if an embedding backend is loaded) and writes them to the SQLite record store + vector DB as `source_kind:"manual_import"`. Needs no key.
**Body:** `{"dataset_id":"L1","kind":"cases","source_url":"https://huggingface.co/datasets/vihaannnn/Chunked-Indian-Supreme-Court-Judgements","licence":"MIT","text_column":null,"max_chunks":5000}`
**200:** `{"collection":"cases_db","chunks_added":0,"rejected":{"too_short":0,"no_identifier":0},"source_kind":"manual_import","source_repo":"manual:L1","source_url":"…","embedding_model":"…|null"}`
**Errors:** `404 MANUAL_FILES_NOT_FOUND` (message lists the folder and the dataset URL); `422 PROVENANCE_REQUIRED` (missing `source_url`/`licence`); `422 DATASET_FAILED_GATES` (with per-gate reasons); `422 UNKNOWN_DATASET_ID`.

#### #54 · POST `http://127.0.0.1:8000/ingest/upload`
**Function:** Same as #53 but you upload the file instead of placing it in a folder (works in Docker without bind mounts and from the main screen). The file is stored under `data/manual/<dataset_id>/` and then ingested.
**Request:** `multipart/form-data` — `file`, `dataset_id`, `kind` (`constitution|cases`), `source_url`, `licence`, optional `text_column`, `max_chunks`.
**200:** same shape as #53. **Errors:** `413` > 200 MB; `415` unsupported type (archives, executables); `422 PROVENANCE_REQUIRED`.

#### #55 · GET `http://127.0.0.1:8000/scrape/sources`
**Function:** Lists the public-source registry (§1.1 S6) with each source's host, content kind, `terms_url`, last `robots.txt` check, and whether it is `enabled`. Works when scraping is off (shows `scraping_enabled:false` and every source `enabled:false`). Fetches nothing while the flag is off.
**200:** `{"scraping_enabled":false,"flag":"ALLOW_PUBLIC_SCRAPING","delay_seconds":2,"sources":[{"id":"pub_constitution_legislative","host":"legislative.gov.in","kind":"constitution","terms_url":"https://legislative.gov.in/website-policy","approved_by_user":false,"robots":"not_checked","enabled":false}]}`

#### #56 · POST `http://127.0.0.1:8000/ingest/scrape`
**Function:** Runs a background job that, for one approved public source, checks robots.txt/terms, fetches the public pages/PDFs politely (S3), extracts text and identifiers in code (S8), and ingests them with `source_kind:"scraped_public"` and full provenance (S7). Poll with #51.
**Body:** `{"source_id":"pub_constitution_legislative","kind":"constitution","max_pages":50}`
**202:** `{"job_id":"job_…","status":"queued","poll_url":"<base>/setup/jobs/job_…"}`
**Errors:** `403 SCRAPING_DISABLED` (flag off — default); `403 SOURCE_NOT_APPROVED` (host not in `SCRAPE_ALLOWED_HOSTS`); `404 UNKNOWN_SOURCE`; `409 JOB_RUNNING`. Job step statuses: `succeeded | blocked` (robots/401/403/429/CAPTCHA — see S4) `| failed`.

---

## 7. Pipeline internals

### 7.1 Order of operations in `/analyze-issue` (and `/voice/analyze`)
```
(voice path: transcribe → [confirm if low-confidence])
→ detect language (#24 logic) → translate/to-english
→ search/constitution (hybrid, verified_only, min_score)            ── §7A
→ GATE 1: ≥1 verified & relevant Article? else NO_VERIFIED_CONTEXT (stop; no LLM legal text)
→ validate/constitutional → verify/citations (drop unsupported items)
→ search/cases (uses verified Article numbers) → validate/precedent → verify/citations
→ compose final_guidance_en (only from verified items)
→ translate/from-english (reply language = input language, §7B) → post-translation check
→ build Sources block IN CODE from verified records (not LLM)
→ persist analysis → record English metadata (§7D)
→ (voice path) TTS in reply language with the user's voice (§7C)
```
Each stage is the **same function** its endpoint calls (no duplicated logic).

### 7.2 Prompt 1 — translation (to English)
System: *"You are a precise legal translator. Translate the user's text from {input_lang} to English. Preserve legal intent, names, dates, amounts, and places. Output ONLY the translation."* `temperature=0.1`.

### 7.3 Prompt 2 — legal reasoning (strict)
System: *"You are an Indian legal assistant. Analyze the user's issue strictly using the provided Constitutional Articles and Past Cases (each has a record_id). Cite exact Article numbers and Case names. Do not hallucinate laws outside the provided context. Every statement must list the record_ids that support it in `supported_by`, and include a short verbatim `evidence_quotes` entry (≤ 40 words) copied exactly from those records. If the context is insufficient, say so in `limitations` and set `confidence` to `low`. Respond with JSON only."* `temperature=0`.

### 7.4 Prompt 3 — output translation
System: *"Translate to {output_lang}. Keep Article numbers (ASCII digits), case names, and statute names in their original Latin form. Keep structure and numbering. Output ONLY the translation."*

### 7.5 JSON schemas
**Schema A (constitutional)**
```json
{"issue_summary":"…","applicable_articles":[{"article_no":"21","relevance":"…","supports_user":true,
   "supported_by":["con_…"],"evidence_quotes":[{"record_id":"con_…","quote":"…"}]}],
 "rights_analysis":"…","limitations":"…","confidence":"high|medium|low"}
```
**Schema B (precedent)**
```json
{"cases_cited":[{"case_title":"…","year":0,"holding":"…","relevance":"…",
   "supported_by":["case_…"],"evidence_quotes":[{"record_id":"case_…","quote":"…"}]}],
 "revalidated_conclusion":"…","suggested_next_steps":["…"],"limitations":"…","confidence":"high|medium|low"}
```
Parse failures: one repair retry, then `502 LLM_BAD_OUTPUT`. Qwen-family outputs: strip `<think>…</think>` first.
**Post-translation check:** every Article number and case name present in `final_guidance_en` must appear unchanged in the localized text; if not → re-translate once with a stricter prompt; if still failing, keep the localized text but the Sources block (built by code, Latin script) is mandatory and `post_check` reports `false`.

---

### 7A. SEARCH & VERIFICATION ENGINE (the anti-hallucination core)

**Principle:** the LLM is never a source of law. Law text comes **only** from verbatim dataset records that have been verified. The LLM may only select, explain and translate what the records say, and its output is verified again.

#### 7A.1 Record store (source of truth)
SQLite file `data/legal.sqlite` (stdlib `sqlite3`, FTS5 enabled):
- `constitution_records(id TEXT PK, article_no TEXT, title TEXT, part TEXT, text TEXT, sha256 TEXT, source_repo TEXT, revision TEXT, row_ref TEXT, ingested_at TEXT)` + FTS5 table over `title, text`.
- `case_records(id TEXT PK, case_title TEXT, year INT, court TEXT, text TEXT, sha256 TEXT, source_repo TEXT, revision TEXT, row_ref TEXT, chunk_idx INT, ingested_at TEXT)` + FTS5 over `case_title, text`.
- `article_no` / `case_title` / `year` are extracted **from the dataset row itself** (column or regex over the row text), never from an LLM. A record with no extractable identifier is stored but marked `citable=false` and can never be cited.
- ChromaDB stores only vectors + the same `id`. A vector whose id is missing from SQLite is invalid.

#### 7A.2 Verification statuses
| Status | Meaning | May reach LLM / user as law? |
|---|---|---|
| `VERIFIED` | Record exists in SQLite · `sha256(text)` matches stored hash · provenance complete (`source_repo`, `revision`, `row_ref`) · identifier extracted from the record · `citable=true` | **Yes** |
| `CORROBORATED` | `VERIFIED` **and** the same Article/case identifier is also found in a second candidate dataset that passed the gates (best-effort) | **Yes** (flagged stronger) |
| `UNVERIFIED` | anything else | **Never** |

#### 7A.3 Search modes (endpoints #25, #26)
`exact` (Article number / record id) · `lexical` (FTS5 BM25) · `semantic` (Chroma, cosine) · `hybrid` (default: reciprocal-rank fusion, k = 60, of lexical + semantic). Non-English queries are translated to English first. **Every hit is re-read from SQLite by id and integrity-checked before being returned**; failures are dropped and counted in `dropped_unverified`. Results below `min_score` (default cosine ≥ 0.45 for bge; calibrate on the golden set) are not used as context even if verified — verified-but-irrelevant text is not evidence.

#### 7A.4 Pre-LLM gate
- Constitution: ≥ 1 verified, relevant Article is required. Otherwise → `status:"NO_VERIFIED_CONTEXT"`, **no LLM call that produces legal content**, fixed localized refusal (§7.6).
- `412 NOT_READY` requires only a non-empty `constitution_db` **[v1.4]**; an empty/unselected case collection is *not* an error — the pipeline runs constitution-only.
- Cases: if 0 verified relevant cases, continue with the constitutional part only; `precedent.cases_cited=[]`, and `limitations` states *"No verified precedent was found in the dataset."* Never fill the gap from model memory.

#### 7A.5 Post-LLM verification (same logic as endpoint #31)
For every LLM output, in code:
1. every `article_no` ∈ the verified set given to the model;
2. every `case_title` matches a verified record (fuzzy ≥ 0.95) and `year` matches the record;
3. every `evidence_quotes[].quote` is a **verbatim substring** of the cited record's text after normalising whitespace, case and quote marks; ≥ 0.98 similarity is *not* enough — it must be a substring;
4. every year, section number, or Article number mentioned in free text appears in the source records;
5. any sentence in `rights_analysis` / `holding` / `relevance` without a valid `supported_by` is **removed**;
6. free-text regex scan `Article\s+\d+[A-Z]?` — any mention not in the verified set is stripped and logged in `unverified_mentions`.
If more than half of the items fail → retry once with `fallback_model_id`; if still failing → return only the Sources block with `confidence:"low"` and `limitations` explaining.

#### 7A.6 Sources block (built by code, never by LLM)
For every cited record: kind, `record_id`, `article_no` or `case_title`+`year`, verbatim `excerpt` (first 600 chars), `source_repo@revision`. This block is what the PDF and UI show as the authoritative text.

#### 7A.7 Currency
`dataset_as_of` = the dataset revision's commit date. Every response includes `currency_notice` (see #20). The datasets can lag behind amendments or new judgments, and the app must say so.

#### 7A.8 Tests (must exist)
- `verify/article` with Article `9999` → `exists:false`; with a deliberately altered quote → `verbatim:false`.
- Corrupt one SQLite row's text → the record is dropped from search and `/health.record_store.ok=false`.
- Prompt the pipeline with a gibberish/off-topic query → `NO_VERIFIED_CONTEXT`.
- Inject a fake LLM output citing `Article 999` and a made-up case → both stripped, listed in `verification_report`.

---

### 7B. LANGUAGE POLICY — reply in the user's language

Supported (6): **English, Hindi, Bengali, Marathi, Kannada, Malayalam.** (v1.0 had 4: English, Hindi, Bengali, Kannada. Marathi and Malayalam are the 2 added in v1.1.)

| Rule | Behaviour |
|---|---|
| **R1 Same-language reply** | `reply_lang` = detected input language, always. Text in → text in the same language. Voice in → speech in the same language. |
| **R2 Detection** | Voice: Whisper's detected language (mapped to `en/hi/bn/mr/kn/ml`). Text: Unicode script first — Bengali, Kannada, Malayalam scripts are unambiguous; **Devanagari is shared by Hindi and Marathi** so it is resolved with an offline detector (`lingua-language-detector`, restricted to the 6 languages; no network). Latin script → English unless the detector says romanised Hindi/Marathi etc. (`romanized:true`) in which case reply in that language's **native script**. |
| **R3 Mixed input** | Dominant language by token count wins. |
| **R4 Low confidence** | < 0.60 → use `preferences.default_lang` (else `en`), set `lang_fallback:true`. |
| **R5 Unsupported language** | `422 UNSUPPORTED_LANGUAGE` listing the 6 codes. |
| **R6 Override** | `output_lang` defaults to `"same"`. A different value is refused (`422 REPLY_LANG_MISMATCH`) unless `force_output_lang:true`. |
| **R7 Numbers** | Article numbers stay ASCII digits in every language so they remain verifiable. |

Models: benchmark Marathi and Malayalam like the others (§3.3), choose the best translator per language (`translation_model_by_lang`). Whisper supports all 6 (`en, hi, bn, mr, kn, ml`), but expect higher error rates for Kannada and Malayalam → that is why `needs_confirmation` exists.

---

### 7C. VOICE INPUT & OUTPUT

**Voice input (mandatory):** `POST /transcribe`, `/voice/command`, `/voice/analyze` use Groq Whisper (`whisper-large-v3`, turbo as fallback). Accept browser `MediaRecorder` output (`webm/ogg`) and wav/mp3/m4a. Delete raw audio right after transcription.

**Voice output — engine plan** (the blueprint listed no TTS; the following was researched on 27 Nov 2026 and **must be re-verified at run time by `POST /tts/select`**):

| Lang | Engine | Voices (expected — discover & verify live) | Licence note |
|---|---|---|---|
| `en` | **Groq Orpheus** `canopylabs/orpheus-v1-english` via `POST https://api.groq.com/openai/v1/audio/speech` | `autumn`, `diana`, `hannah` (F) · `austin`, `daniel`, `troy` (M) | Groq terms. **Groq's TTS is English-only** (the other Groq model is Saudi-Arabic). Fallback: a Piper English voice |
| `hi` | **Piper** (`rhasspy/piper-voices` on Hugging Face) | `hi_IN-priyamvada-medium` (F) · `hi_IN-pratham-medium` (M) · `hi_IN-rohan-medium` (M) | repo is MIT; **each voice has its own dataset licence in its MODEL_CARD — read it** |
| `bn` | Piper | `bn_BD-google-medium` (gender unspecified) | per MODEL_CARD |
| `mr` | Piper | `mr_IN-google-medium` | per MODEL_CARD |
| `ml` | Piper | `ml_IN-meera-medium` (F) · `ml_IN-arjun-medium` (M) | per MODEL_CARD |
| `kn` | **Meta MMS-TTS** `facebook/mms-tts-kan` (VITS, via `transformers`) — no Piper Kannada voice was found | `mms-kn` (1 voice) | **CC-BY-NC-4.0 = non-commercial only.** Enabled only if `ALLOW_NONCOMMERCIAL_MODELS=true`; otherwise `client_tts_required:true` and the client uses the device's built-in speech synthesis |

Consequences to tell the user: the **number of voices differs per language** (English has 6, Hindi 3, Malayalam 2, Bengali/Marathi/Kannada 1 each). Voice IDs: `groq-<name>`, `piper-<voice>`, `mms-kn`.
**Forbidden TTS sources (they are scraping-equivalent / unofficial):** `gTTS`, `edge-tts`, any undocumented web endpoint, any host outside the allowlist. Piper voice files come only from `huggingface.co/rhasspy/piper-voices` via the official hub client; check the licence of the `piper-tts` Python package version you install (newer releases may be GPL) and record it.
**Implementation notes:** sentence-split long text; synthesise per chunk and concatenate; `speaking_rate` via ffmpeg `atempo` (0.8–1.25); output wav (mp3 optional); cache by `sha1(text|voice|rate)`; audio TTL 24 h; lazy-load models; never read the verbatim Sources block aloud — speak `final_guidance_localized` + `disclaimer_localized`.
**Voice commands** (#38): closed intents `READ_AGAIN, STOP, SLOWER, FASTER, CHANGE_VOICE, GENERATE_RECEIPT, NEW_QUESTION, HELP`. Seed keyword lists per language in `app/voice/commands.json` (write them with the i18n strings); LLM classifier restricted to the enum at `temperature 0`; otherwise `UNKNOWN`.

---

### 7D. METADATA (always English)
- Auto-recorded on every `/analyze-issue`, `/voice/analyze`, `/voice/command` (if `preferences.consent_to_store` is true; the UI must show a notice — consider consent obligations such as India's DPDP Act 2023) and on demand via `POST /metadata/record`.
- Pipeline: detect language → (transcribe) → translate to English → **redact identifiers** (Aadhaar-like 12 digits, phone, PAN, e-mail) → summarise (≤ 40 words) → classify `topic_category` from the closed English enum → store in SQLite `metadata`.
- All stored values are English. Original-language text only if `store_original_text:true`.
- Retention: `METADATA_RETENTION_DAYS` (default 90); erase on demand with `DELETE /users/{user_id}/data`.
- `GET /metadata` requires `user_id` and returns only that user's records.

---

### 7.6 Fixed localized strings (`app/i18n/strings.json`) — **have a native speaker review before release**
Used for the refusal message and disclaimer so that the most safety-critical sentences are never LLM-generated.

| Lang | `no_verified_context` | `disclaimer` |
|---|---|---|
| en | No verified legal source was found for this issue, so no legal guidance is given. Please consult a qualified lawyer. | AI-generated informational summary, not formal legal counsel. |
| hi | इस मामले के लिए कोई सत्यापित कानूनी स्रोत नहीं मिला, इसलिए कोई कानूनी मार्गदर्शन नहीं दिया जा रहा है। कृपया किसी योग्य वकील से सलाह लें। | यह AI द्वारा बनाया गया सूचनात्मक सारांश है, औपचारिक कानूनी सलाह नहीं। |
| bn | এই বিষয়ের জন্য কোনো যাচাইকৃত আইনি উৎস পাওয়া যায়নি, তাই কোনো আইনি নির্দেশনা দেওয়া হচ্ছে না। অনুগ্রহ করে একজন যোগ্য আইনজীবীর পরামর্শ নিন। | এটি AI-নির্মিত তথ্যমূলক সারসংক্ষেপ, আনুষ্ঠানিক আইনি পরামর্শ নয়। |
| mr | या प्रकरणासाठी कोणताही पडताळलेला कायदेशीर स्रोत सापडला नाही, त्यामुळे कोणतेही कायदेशीर मार्गदर्शन दिले जात नाही. कृपया पात्र वकिलाचा सल्ला घ्या. | हा AI ने तयार केलेला माहितीपूर्ण सारांश आहे, औपचारिक कायदेशीर सल्ला नाही. |
| kn | ಈ ವಿಷಯಕ್ಕೆ ಯಾವುದೇ ಪರಿಶೀಲಿತ ಕಾನೂನು ಮೂಲ ಸಿಗಲಿಲ್ಲ, ಆದ್ದರಿಂದ ಯಾವುದೇ ಕಾನೂನು ಮಾರ್ಗದರ್ಶನ ನೀಡಲಾಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಅರ್ಹ ವಕೀಲರ ಸಲಹೆ ಪಡೆಯಿರಿ. | ಇದು AI ರಚಿಸಿದ ಮಾಹಿತಿ ಸಾರಾಂಶ, ಔಪಚಾರಿಕ ಕಾನೂನು ಸಲಹೆಯಲ್ಲ. |
| ml | ഈ വിഷയത്തിന് സ്ഥിരീകരിച്ച നിയമ സ്രോതസ്സൊന്നും കണ്ടെത്താനായില്ല, അതിനാൽ നിയമപരമായ മാർഗ്ഗനിർദ്ദേശം നൽകുന്നില്ല. ദയവായി യോഗ്യതയുള്ള ഒരു അഭിഭാഷകനെ സമീപിക്കുക. | ഇത് AI തയ്യാറാക്കിയ വിവര സംഗ്രഹമാണ്, ഔപചാരിക നിയമോപദേശമല്ല. |

Also add `currency_notice`, `voice_ack_*` and the voice-command acknowledgements for all 6 languages to the same file (same review requirement).


---

## 8. Receipt PDF (`fpdf2`)

- Download **Noto Sans** families **from the official Google Fonts GitHub repo** (`https://github.com/notofonts/…` / `google/fonts` releases, via `github.com`/`raw.githubusercontent.com` — static font files only) into `./fonts/`: `NotoSans-Regular.ttf`, `NotoSansDevanagari-Regular.ttf`, `NotoSansBengali-Regular.ttf`, `NotoSansKannada-Regular.ttf`, **`NotoSansMalayalam-Regular.ttf` [+v1.1]** (+ Bold if available). Marathi uses the Devanagari font. Add these two hosts to the allowlist **solely** for font file downloads and log them in the audit.
- Register fonts with `pdf.add_font(...)`; pick font by `output_lang`; use fallback chain so Latin Article numbers render in Noto Sans.
- Contents in order: Receipt ID & date/time (IST) · User ID · Original query · English query · Applicable Articles · Revalidated precedents · Final guidance (reply language) · **[+v1.1] Sources block (verbatim excerpts, `source_repo@revision`) · verification status · `currency_notice`** · Models & datasets used (with revisions) · Disclaimer (localized). For `NO_VERIFIED_CONTEXT` the receipt states that no guidance was given.
- Verify in a test: PDF bytes start with `%PDF-`, size > 5 KB, and `pdffonts`/`pypdf` shows embedded Noto font(s).

---

## 9. Postman — required deliverables and test procedure

> **Ready-made files are supplied alongside this document:** `postman/legal_assistant.postman_collection.json`, `postman/local.postman_environment.json`, and `postman/sample_bn.wav` (3-second test tone, copy to `tests/sample_bn.wav`; with real Groq Whisper expect an empty or garbage transcript, so replace it with a spoken sample for a meaningful test). They were validated with `newman` against a contract stub that implements §6 (**v1.1: 68 requests covering all 47 endpoints + 15 negative tests, 189 assertions, 0 failures**; v1.0 had 27 requests / 76 assertions — those requests are unchanged apart from stronger assertions on #20). **Use them as the base; do not weaken the assertions.** Your implementation must make the same collection pass against the real server. The collection also expects `tests/not_audio.txt` for negative test N5 (create it containing the text `hello`).

> **v1.2 test status:** the collection now has **74 requests / 205 assertions** (adds folder *0b Bootstrap & Main screen* = #48–#51, plus negatives N16, N17) and a second collection `postman/legal_assistant_nokey.postman_collection.json` with **19 requests / 57 assertions** that proves §12.4 (run it against a server started with **no** keys). Both passed with `newman` against a contract stub (key mode and no-key mode). **This proves the contract and the Postman files, not your implementation** — nothing here was run against real Groq or Hugging Face.

> **v1.3 test status:** the collection adds folder *0c Manual data & scraping* (#52–#56 + negatives). See the numbers in the delivery note; as before this proves the contract and Postman files against a stub, not your implementation.

> **Stub vs real server — assertions that depend on the real environment (don't "fix" them by editing the tests; fix the app or the environment):**
> - **#39** posts `tests/sample_bn.wav` (a tone). Against real Whisper, replace it with a short *spoken* Bengali clip recorded offline/with `espeak-ng`; `confirm_low_confidence=false` is already set so the call proceeds.
> - **#40** asserts Kannada has `client_tts_required:true`, which holds while the non-commercial MMS voice is **not** enabled. If you enable it (`ALLOW_NONCOMMERCIAL_MODELS=true`), update that one assertion.
> - **#27 / #29** assume Article 21 exists in the **selected** constitution dataset. If the selector picked a dataset without Article 21 text, that is a dataset-selection bug, not a test bug.
> - **#20d** uses a nonsense query (`xyzzy plugh quantum banana`) to prove the refusal path; it must return `NO_VERIFIED_CONTEXT` on the real server too.
> - **#46** (reset) runs near the end and empties the collections; re-ingest before running the collection again.

Create `postman/legal_assistant.postman_collection.json` (Collection v2.1) and `postman/local.postman_environment.json` with `base_url = http://127.0.0.1:8000`. **Every request in §6.1 (all 56) gets one request in the collection using the explicit URL `{{base_url}}/…`**, plus Postman test scripts asserting status code, `Content-Type`, and the key fields listed in §6.2–§6.9. Chain variables with `pm.environment.set` (`transcript_id`, `analysis_id`, `receipt_id`).

### 9.1 Manual test in Postman (what a human will do)
1. Import both files. Select environment **Legal Assistant – Local**.
2. Run the folder **"0 Setup"** (#1, 2, 4, 5, 7, 8, 10, 11, 12, **40, 41**) — all green.
3. Run **"1 Pipeline"** (#13–22). For #13 attach any short `.wav/.mp3` (any of the 6 languages).
4. Run **"2 Languages"** (#23, 24) → 6 languages listed; Marathi and Malayalam text detected correctly.
5. Run **"3 Search & Verification"** (#25–31) → every result `VERIFIED`; fake Article 999 / 9999 / altered quote are rejected.
6. Run **"4 Voice"** (#32–39) → pick a voice, save it, hear it in `/tts`; `/voice/analyze` returns text **and** an `audio_url` in the same language as the input.
7. Run **"5 Reply language & refusal"** (#20 variants) → Marathi in = Marathi out, Malayalam in = Malayalam out, nonsense = `NO_VERIFIED_CONTEXT`.
8. Run **"6 Metadata"** (#42–44) → record for Malayalam input is **English**, phone number redacted.
9. Run **"7 Housekeeping"** (#45, 47, 46), **"8 Compliance"** (#3 → `violations` must be `[]`), **"9 Negative"**.

### 9.2 Headless test (what you, Antigravity, must run and show output of)
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 &
npx newman run postman/legal_assistant.postman_collection.json \
  -e postman/local.postman_environment.json --reporters cli,json \
  --reporter-json-export tests/newman_report.json
```
For #13 in headless mode, use a bundled 3-second sample audio generated offline (e.g. `espeak-ng`/`pyttsx3` output) — never download audio from a website.

### 9.3 Explicit curl equivalents (smoke script `tests/smoke.sh`)
```bash
B=http://127.0.0.1:8000
curl -s  $B/health
curl -s  $B/compliance/allowlist
curl -s  $B/models/available
curl -s -X POST $B/models/select    -H 'Content-Type: application/json' -d '{"force_refresh":false,"allow_out_of_list":false,"benchmark_size":"small"}'
curl -s  $B/models/selected
curl -s  $B/datasets/candidates
curl -s -X POST $B/datasets/select  -H 'Content-Type: application/json' -d '{"force_refresh":false}'
curl -s  $B/datasets/selected
curl -s -X POST $B/ingest/constitution -H 'Content-Type: application/json' -d '{"max_rows":null}'
curl -s -X POST $B/ingest/cases        -H 'Content-Type: application/json' -d '{"max_chunks":5000}'
curl -s  $B/ingest/status
curl -s -X POST $B/transcribe -F "audio=@tests/sample_bn.wav" -F "language=bn"
curl -s -X POST $B/translate/to-english -H 'Content-Type: application/json' -d '{"text":"আমার জমি জোর করে নেওয়া হয়েছে","input_lang":"bn"}'
curl -s -X POST $B/retrieve/constitution -H 'Content-Type: application/json' -d '{"query_en":"police detained me without telling the reason","top_k":3}'
curl -s -X POST $B/retrieve/cases -H 'Content-Type: application/json' -d '{"query_en":"illegal detention without grounds","articles":["21","22"],"top_k":3}'
curl -s -X POST $B/validate/constitutional -H 'Content-Type: application/json' -d '{"query_en":"police detained me without telling the reason","articles":null}'
curl -s -X POST $B/validate/precedent -H 'Content-Type: application/json' -d '{"query_en":"police detained me without telling the reason","constitutional_findings":{},"cases":null}'
curl -s -X POST $B/translate/from-english -H 'Content-Type: application/json' -d '{"text":"You have the right to be informed of the grounds of arrest (Article 22).","output_lang":"hi"}'
curl -s -X POST $B/analyze-issue -H 'Content-Type: application/json' -d '{"user_id":"u_123","text":"আমার জমি জোর করে নেওয়া হয়েছে","input_lang":"bn","output_lang":"bn"}'
curl -s -X POST $B/receipt -H 'Content-Type: application/json' -d '{"analysis_id":"<from analyze-issue>"}'
curl -s -o receipt.pdf $B/receipt/<receipt_id>/download && head -c 5 receipt.pdf   # %PDF-
curl -s  $B/compliance/report

# ---- v1.1 additions ----
curl -s -X POST $B/tts/select -H 'Content-Type: application/json' -d '{"force_refresh":false,"allow_noncommercial":false}'
curl -s  $B/tts/selected
curl -s  $B/languages
curl -s -X POST $B/language/detect -H 'Content-Type: application/json' -d '{"text":"माझी जमीन जबरदस्तीने घेतली आहे"}'
curl -s -X POST $B/search/constitution -H 'Content-Type: application/json' -d '{"query":"police detained me without telling the reason","lang":"auto","mode":"hybrid","top_k":5,"min_score":0.45,"verified_only":true}'
curl -s -X POST $B/search/cases -H 'Content-Type: application/json' -d '{"query":"illegal detention without grounds","lang":"auto","mode":"hybrid","top_k":5,"articles":["21","22"],"min_score":0.45,"verified_only":true}'
curl -s  $B/constitution/articles/21
curl -s  $B/cases/<record_id_from_search_cases>
curl -s -X POST $B/verify/article -H 'Content-Type: application/json' -d '{"article_no":"21","claimed_text":"No person shall be deprived of his life or personal liberty except according to procedure established by law."}'
curl -s -X POST $B/verify/case -H 'Content-Type: application/json' -d '{"case_title":"Totally Invented v. Union of Nowhere","year":1999}'
curl -s -X POST $B/verify/citations -H 'Content-Type: application/json' -d '{"articles":["21"],"cases":[],"quotes":[],"text":"Under Article 999 you may do anything."}'
curl -s  "$B/voices?lang=hi"
curl -s -o sample.wav $B/voices/piper-hi_IN-priyamvada-medium/sample
curl -s -X PUT $B/users/u_123/preferences -H 'Content-Type: application/json' -d '{"voice_by_lang":{"hi":"piper-hi_IN-priyamvada-medium","en":"groq-troy"},"speaking_rate":1.0,"voice_output_enabled":true,"auto_play":true,"default_lang":"hi","consent_to_store":true}'
curl -s  $B/users/u_123/preferences
curl -s -X POST $B/tts -H 'Content-Type: application/json' -d '{"text":"आपके पास गिरफ्तारी के कारण जानने का अधिकार है।","lang":"hi","voice_id":null,"user_id":"u_123","format":"wav","speaking_rate":1.0}'
curl -s -o out.wav $B/audio/<audio_id>
curl -s -X POST $B/voice/command -F "text=थोड़ा धीरे बोलिए" -F "user_id=u_123"
curl -s -X POST $B/voice/analyze -F "audio=@tests/sample_bn.wav" -F "user_id=u_123" -F "confirm_low_confidence=false" -F "speak=true"
curl -s -X POST $B/analyze-issue -H 'Content-Type: application/json' -d '{"user_id":"u_123","text":"माझी जमीन जबरदस्तीने घेतली आहे","input_lang":"auto","output_lang":"same"}'
curl -s -X POST $B/analyze-issue -H 'Content-Type: application/json' -d '{"user_id":"u_123","text":"എന്റെ ഭൂമി ബലമായി എടുത്തു","input_lang":"auto"}'
curl -s -X POST $B/metadata/record -F "user_id=u_123" -F "text=എന്റെ ഭൂമി ബലമായി എടുത്തു" -F "consent_to_store=true"
curl -s  $B/metadata/<metadata_id>
curl -s  "$B/metadata?user_id=u_123&limit=20"
curl -s  $B/analyses/<analysis_id>
curl -s -X DELETE $B/users/u_123/data
curl -s -X POST $B/ingest/reset -H 'Content-Type: application/json' -d '{"collection":"all","confirm":true}'
```
(For #18 with `"constitutional_findings":{}` the server must derive findings itself rather than fail — treat empty/`null` as "compute".)

### 9.4 Negative tests (include in collection + pytest)
| Request | Expect |
|---|---|
| `POST /translate/to-english` with `input_lang:"fr"` | 422 |
| `POST /analyze-issue` with no text and no transcript | 422 |
| `POST /ingest/cases` before `/datasets/select` | 412 |
| `POST /receipt` with unknown `analysis_id` | 404 |
| `GET /receipt/rc_nope/download` | 404 |
| `POST /transcribe` with a `.txt` file | 415 |
| unit test: `safe_request("https://indiankanoon.org/")` | blocked, 403 `HOST_NOT_ALLOWED` |
| **[+v1.1]** `PUT /users/{id}/preferences` with a Hindi voice for `ml` | 422 `VOICE_LANG_MISMATCH` |
| `POST /language/detect` with Tamil text | 422 `UNSUPPORTED_LANGUAGE` |
| `POST /metadata/record` with `consent_to_store=false` | 422 `CONSENT_REQUIRED` |
| `GET /constitution/articles/9999` | 404 `ARTICLE_NOT_FOUND` |
| `POST /tts` with unknown `voice_id` | 404 `VOICE_NOT_FOUND` |
| `POST /analyze-issue` Marathi text with `output_lang:"en"` (no force flag) | 422 `REPLY_LANG_MISMATCH` |
| `GET /metadata` without `user_id` | 422 |
| `POST /ingest/reset` with `confirm:false` | 422 |
| `GET /voices/nope-voice/sample` | 404 |
| `GET /metadata/md_nope` | 404 |
| `POST /verify/article` `9999` | 200 `exists:false` |
| `POST /verify/citations` text mentioning `Article 999` | `all_verified:false`, `unverified_mentions:["Article 999"]` |
| `POST /analyze-issue` nonsense text | 200 `status:"NO_VERIFIED_CONTEXT"`, `constitutional:null` |

---

## 10. Definition of Done (report each with evidence)

- [ ] `config/selected.json` exists with chosen LLM, STT, embedding, constitution dataset, case dataset — each with scores and rejected-candidate reasons.
- [ ] The report states plainly **which model was chosen and why**, including that deprecated IDs were detected (or not) live.
- [ ] The report states plainly **whether C1 passed or failed G3/G4**, and which constitution dataset was used instead if it failed.
- [ ] All 56 endpoints return the specified status codes via Postman/newman; `tests/newman_report.json` shows 0 failures.
- [ ] `GET /compliance/report` → `violations: []`; grep check (§1.1) finds no headless/stealth/S3 libraries and scraping libraries **only** in `app/ingest/public_fetch.py`. **[v1.3]** No AWS/S3 code or host anywhere.
- [ ] **[v1.3]** `GET /datasets/manual-manifest` lists every dataset in §4.4 with its URL; importing one real file via `POST /ingest/manual` (or `/ingest/upload`) produces `source_kind:"manual_import"` records that pass verification; with `ALLOW_PUBLIC_SCRAPING=false` `POST /ingest/scrape` returns `403 SCRAPING_DISABLED`; with it `true`, a registry source scrapes only after robots.txt/terms checks.
- [ ] A Bengali, Hindi, **Marathi, Kannada and Malayalam** query (and an English one) each produce an answer **in the same language as the input** + a PDF that opens with no □ glyphs.
- [ ] Every Article/case in any answer exists in the retrieved context (citation guard test passes).
- [ ] **[+v1.1] Verification:** corrupting one SQLite row drops it from search; a fake `Article 999`, a made-up case and an altered quote are all rejected; a nonsense query returns `NO_VERIFIED_CONTEXT` (tests from §7A.8 pass).
- [ ] **[+v1.1] Voice:** spoken input in each of the 6 languages is transcribed; a spoken reply is returned in the same language with the user's saved voice; `GET /voices?lang=…` shows the real number of voices per language; the report states which TTS engine each language uses and the **Kannada licence decision** (MMS is non-commercial).
- [ ] **[+v1.1] Metadata:** inputs in Hindi, Bengali, Marathi, Kannada and Malayalam each produce an **English** metadata record with identifiers redacted; `GET /metadata` is per-user only; `DELETE /users/{id}/data` erases it.
- [ ] **[+v1.1]** `i18n/strings.json` contains the refusal + disclaimer for all 6 languages, marked *pending native-speaker review*.
- [ ] **[v1.4]** `.env.example` matches §0A.1 exactly; `GET /setup/status` and `GET /datasets/manual-manifest` output pasted in the report; missing optional assets never block start-up.
- [ ] README with setup commands and `.env.example` (no secrets; include `ALLOW_NONCOMMERCIAL_MODELS`, `METADATA_RETENTION_DAYS`).

- [ ] **[v1.2] Hackathon gate (all must be true, with evidence):** see §12.7 — fresh clone, **no `.env`**, `docker compose up --build` succeeds, `GET /` returns the main screen, `/setup/status` shows keys `not_set`, `legal_assistant_nokey` collection passes, repo is public, ≥ 300 hand-written lines.

## 11. If you are blocked
Do not bypass a block (login, paywall, CAPTCHA, robots.txt, rate limit) and do not add hosts the user has not approved. If a dataset cannot be fetched, fall back to the manual list in §4.4 and tell the user exactly which files to download. Stop and report: the endpoint/step, the exact error, and which `.env` value or user action (e.g. `GROQ_API_KEY`, `HF_TOKEN`, Kaggle credentials) would unblock it.

---

## 12. [v1.2] HACKATHON REQUIREMENTS — Wispr Flow × Scaler

The organisers will clone the repo and start it themselves. **If it does not start, the build cannot move ahead.** These rules outrank convenience.

### 12.1 Repository (GitHub)
- Repo is **public** (organisers must be able to open it without login). Verify by opening the URL in a private window.
- Root contains: `README.md`, `docker-compose.yml`, `Dockerfile`, `.env.example`, `.gitignore`, `.dockerignore`, `LICENSE`, `requirements.txt`.
- `README.md` first screen = **Quick start**: `docker compose up --build` → open `http://localhost:8000`. Then: what the app does, the 6 languages, the "no key needed to start" statement, the list in §12.4, how to add a key (`GROQ_API_KEY`), and a link to `/docs`.
- **No secrets in git, ever.** `.gitignore` must exclude `.env`, `data/`, `manual_data/`, `*.sqlite`, `__pycache__/`. Before pushing run `git ls-files | grep -E '(^|/)\.env$'` (must print nothing) and a secret scan (`gitleaks detect` or `grep -rEn 'gsk_[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,}'`).
- Commit as you build (meaningful history over the hackathon window). No fork of a template; no copied project.

### 12.2 Start-up rules (the app must boot with **zero** environment variables)
1. **No network, no model download, no key check that can fail at import or start-up.** Heavy things (embedding model, lingua models, TTS engines, Whisper calls) are **lazy-loaded on first use**.
2. `GET /` and `GET /health` answer **within 15 s** of container start, with an empty `data/` dir and no `.env`.
3. A missing key is **never an exception at boot**. Wherever a feature needs a key, the endpoint returns the structured error below and the UI shows a **"key not set"** message.
4. Server binds `0.0.0.0:8000` inside the container; compose maps `8000:8000`.
5. Absolute URLs in responses (`download_url`, `audio_url`, `poll_url`) are built from `PUBLIC_BASE_URL` if set, else from the **incoming request's** base URL — **never hard-coded `127.0.0.1`** (this breaks inside Docker/remote hosts). Postman tests on localhost are unaffected.
6. Optional embeddings backend: `EMBEDDING_BACKEND=fastembed` (ONNX, no PyTorch → much lighter image) is allowed **only for a model in the §3.1 list** and only if fastembed supports that model; otherwise use `sentence-transformers`. If neither is loaded, search falls back to **lexical (FTS5)** and says so (`mode_effective:"lexical"`).

### 12.3 Docker files (reference — adapt, don't weaken)
**`docker-compose.yml`** (must work with **no `.env` file**; every variable defaults to empty):
```yaml
services:
  app:
    build:
      context: .
      args:
        INSTALL_TTS_EXTRAS: ${INSTALL_TTS_EXTRAS:-false}
    ports:
      - "8000:8000"
    environment:
      GROQ_API_KEY: ${GROQ_API_KEY:-}
      HF_TOKEN: ${HF_TOKEN:-}
      ALLOW_OUT_OF_LIST_MODELS: ${ALLOW_OUT_OF_LIST_MODELS:-false}
      ALLOW_NONCOMMERCIAL_MODELS: ${ALLOW_NONCOMMERCIAL_MODELS:-false}
      METADATA_RETENTION_DAYS: ${METADATA_RETENTION_DAYS:-90}
      PUBLIC_BASE_URL: ${PUBLIC_BASE_URL:-}
      ALLOW_PUBLIC_SCRAPING: ${ALLOW_PUBLIC_SCRAPING:-false}
      SCRAPE_ALLOWED_HOSTS: ${SCRAPE_ALLOWED_HOSTS:-}
      SCRAPE_DELAY_SECONDS: ${SCRAPE_DELAY_SECONDS:-2}
      ALLOW_UNLICENSED: ${ALLOW_UNLICENSED:-false}
      KAGGLE_USERNAME: ${KAGGLE_USERNAME:-}
      KAGGLE_KEY: ${KAGGLE_KEY:-}
      QDRANT_URL: ${QDRANT_URL:-}
      QDRANT_API_KEY: ${QDRANT_API_KEY:-}
      EMBEDDING_BACKEND: ${EMBEDDING_BACKEND:-sentence-transformers}
      EMBEDDING_MODEL_DIR: ${EMBEDDING_MODEL_DIR:-}
      PIPER_VOICE_DIR: ${PIPER_VOICE_DIR:-/app/data/voices/piper}
      HF_HUB_OFFLINE: ${HF_HUB_OFFLINE:-false}
    volumes:
      - app_data:/app/data
      - ./manual_data:/app/data/manual
      - ./models:/app/models          # optional pre-downloaded embedding model (§0A.4)
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health', timeout=4)"]
      interval: 15s
      timeout: 5s
      retries: 5
      start_period: 20s
    restart: unless-stopped
volumes:
  app_data:
```
**`Dockerfile`** (outline):
```dockerfile
FROM python:3.11-slim
ARG INSTALL_TTS_EXTRAS=false
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends fonts-noto-core ffmpeg \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt requirements-tts.txt ./
RUN pip install -r requirements.txt \
    && if [ "$INSTALL_TTS_EXTRAS" = "true" ]; then pip install -r requirements-tts.txt; fi
COPY . .
RUN python scripts/check_fonts.py        # build FAILS if Latin/Devanagari/Bengali/Kannada/Malayalam fonts are missing
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
- `scripts/check_fonts.py` locates the five Noto Sans families (`find /usr/share/fonts -name 'NotoSans*Regular.ttf'`); if `fonts-noto-core` does not provide one, download **only that font file** from the allowlisted font hosts at build time, otherwise exit non-zero. Set `FONT_DIR` so `fpdf2` finds them.
- **Default build excludes heavy TTS extras** (Piper/MMS) so the judges' build is fast; without them every non-English language uses **browser speech synthesis** (`client_tts_required:true`). Voice quality build: `INSTALL_TTS_EXTRAS=true docker compose up --build`.
- Build-time package hosts (Debian mirror, PyPI) are **not** part of the runtime allowlist and are not scraping; runtime outbound calls still obey §1.1.

### 12.4 "Key not set" behaviour (required, per endpoint)
**Structured error (HTTP 503):**
```json
{"error":{"code":"KEY_NOT_SET","message":"GROQ_API_KEY is not set","needs":"GROQ_API_KEY"}}
```
| Works with **no key** | Needs `GROQ_API_KEY` | Behaviour without the key |
|---|---|---|
| `GET /`, `/health`, `/setup/status`, `/languages`, `/language/detect` (offline), `/compliance/*` | `POST /transcribe` (#13) | `503 KEY_NOT_SET` |
| `/datasets/*` (incl. `/datasets/manual-manifest`), `/ingest/*` (manual, upload, scrape), `/scrape/sources`, `/setup/bootstrap` (public HF data) | `POST /translate/to-english`, `/translate/from-english` (#14, #19) | `503 KEY_NOT_SET` |
| `/search/*`, `/verify/*`, `/constitution/articles/{n}`, `/cases/{id}` (lexical mode if no embeddings) | `POST /validate/constitutional`, `/validate/precedent` (#17, #18) | `503 KEY_NOT_SET` |
| `/voices`, `/users/{id}/preferences`, `/voice/command` (keyword lexicon only), `/metadata` GET/DELETE, `/analyses/{id}` | `POST /models/select`, `GET /models/available` (#4, #5) | `503 KEY_NOT_SET` |
| `/receipt`, `/receipt/{id}/download` (for an existing analysis) | `POST /tts` (#36), `/voice/analyze` (#39) | `503 KEY_NOT_SET` **plus** `"fallback":"client_tts"` for `/tts` so the UI speaks with the browser voice |
| | `POST /analyze-issue` (#20) | **`200` degraded:** `status:"LLM_KEY_NOT_SET"`, `reply_lang` = input language, `message_localized` (below), `constitutional:null`, `precedent:null`, and a verified `sources` list from search — **no LLM-written legal content, no guessing** |
| | `POST /metadata/record` (#42) | records what it can (language, script, mode, redacted text); `english_text:null`, `translation_status:"KEY_NOT_SET"` |

**`message_localized` strings** (add `key_not_set` to `app/i18n/strings.json`; **pending native-speaker review**, like §7.6):
| Lang | `key_not_set` |
|---|---|
| en | This feature needs the GROQ_API_KEY, which is not set. Showing verified legal sources only. |
| hi | इस सुविधा के लिए GROQ_API_KEY आवश्यक है, जो सेट नहीं है। केवल सत्यापित कानूनी स्रोत दिखाए जा रहे हैं। |
| bn | এই সুবিধার জন্য GROQ_API_KEY প্রয়োজন, যা সেট করা নেই। শুধুমাত্র যাচাইকৃত আইনি উৎস দেখানো হচ্ছে। |
| mr | या सुविधेसाठी GROQ_API_KEY आवश्यक आहे, जी सेट केलेली नाही. फक्त पडताळलेले कायदेशीर स्रोत दाखवले जात आहेत. |
| kn | ಈ ಸೌಲಭ್ಯಕ್ಕೆ GROQ_API_KEY ಅಗತ್ಯವಿದೆ, ಅದನ್ನು ಹೊಂದಿಸಲಾಗಿಲ್ಲ. ಪರಿಶೀಲಿತ ಕಾನೂನು ಮೂಲಗಳನ್ನು ಮಾತ್ರ ತೋರಿಸಲಾಗುತ್ತಿದೆ. |
| ml | ഈ സൗകര്യത്തിന് GROQ_API_KEY ആവശ്യമാണ്, അത് സജ്ജമാക്കിയിട്ടില്ല. സ്ഥിരീകരിച്ച നിയമ സ്രോതസ്സുകൾ മാത്രം കാണിക്കുന്നു. |

**[v1.4] Search without a key:** English queries work in lexical (FTS5) mode. A **non-English** query needs translation, so `/search/*` returns `503 KEY_NOT_SET` for it with `"hint":"Write the query in English or set GROQ_API_KEY"`; the UI shows that hint instead of an empty result.

Keep the §1.3 zero-hallucination law in the degraded path: the `sources` there are the same verified verbatim records as always.

### 12.5 Main screen (`GET /`) — what must be on it
Vanilla JS, no framework build, no external CDN/fonts (use the system font stack incl. `"Noto Sans Devanagari","Noto Sans Bengali","Noto Sans Kannada","Noto Sans Malayalam"`). Set `lang="…"` on each reply block so screen readers and fonts pick the right script.
1. **Status bar** from `#49`: chips for *Groq key (set / not set)*, *Knowledge base (ready / empty)*, *Voice*. A **yellow banner** per missing capability, e.g. *"Key not set — server transcription and legal reasoning are off. Voice typing in your browser and verified-source search still work."*
2. **Setup panel:** a **"Set up knowledge base"** button → `#50`, progress bar polling `#51` every 2 s. Shows the final step list (skipped steps shown as "needs key"). **[v1.4]** When a step is `needs_manual`, the panel shows the list from `#52` (name, **clickable URL**, target folder, present/missing) plus an **Ingest manual files** button (`#53`) and an **Upload dataset** button (`#54`, asks for `source_url` + `licence`). A *Public scraping* toggle is shown read-only (it reflects `ALLOW_PUBLIC_SCRAPING`).
3. **Language row:** 6 chips (English, हिन्दी, বাংলা, मराठी, ಕನ್ನಡ, മലയാളം) + **Auto**. Copy under it: *"Replies come back in the language you write or speak."* (rule R1, §7B).
4. **Input:** textarea + a large **mic button** (tap to start/stop). Mode A (key set): `MediaRecorder` → `#39 /voice/analyze` or `#13` then confirm transcript. Mode B (no key / user toggle): browser `SpeechRecognition` if available, labelled *"Uses your browser's speech service."* Show the transcript for **edit/confirm** before analysing when `needs_confirmation` is true.
5. **Voice options:** dropdown from `#32 /voices?lang=<reply lang>` with **Preview** (`#33`) and **Save** (`#35`); when `client_tts_required` is true, list `speechSynthesis.getVoices()` for that locale instead, and say plainly *"No voice installed for Marathi on this device"* if none. Speed slider.
6. **Answer area:** `final_guidance_localized`, **Sources panel** (verbatim excerpts, `VERIFIED` badge, `source_repo@revision`, `dataset_as_of`, `currency_notice`), disclaimer, buttons **Read aloud / Stop**, **Download receipt** (`#21`→`#22`).
7. **Search tab:** query box → `#25` (Constitution) / `#26` (cases) with `verified_only` on; every hit shows its verification badge; a **Verify a citation** form → `#29` / `#30`.
8. **Voice commands toggle:** short utterances go to `#38` (read again, stop, slower, faster, change voice, receipt, new question, help).
9. **Privacy strip:** consent checkbox for metadata storage (`consent_to_store`), "Delete my data" → `#47`.
10. Keyboard-operable, visible focus, `aria-live` region for results/errors, works at 360 px width.

### 12.6 Originality and size
- The grader requires **≥ 300 lines of code you wrote during the hackathon**. Target ≥ **1,500 lines of Python + ≥ 400 lines of UI JS/HTML/CSS** — this spec already needs far more. Count with `git ls-files '*.py' '*.js' '*.html' '*.css' | xargs wc -l` and report the total (exclude vendored/generated files).
- Don't start from a template or a cloned project. Libraries are fine; list them in `NOTICE`/README. The postman files and `tests/` are supporting material, not the code that counts.

### 12.7 Pre-submission check (run it, paste the output into the final report)
```bash
# 1. clean clone, NO .env, NO exported keys
rm -rf /tmp/submit && git clone <PUBLIC_REPO_URL> /tmp/submit && cd /tmp/submit
env -u GROQ_API_KEY -u HF_TOKEN docker compose up --build -d
# 2. wait for health (<= 60 s after build)
for i in $(seq 1 30); do curl -sf http://localhost:8000/health && break; sleep 2; done
# 3. main screen + key-free status
curl -s  http://localhost:8000/ | grep -c 'id="app-root"'          # expect 1
curl -s  http://localhost:8000/setup/status                          # keys all "not_set"
# 4. key-free Postman proof
npx newman run postman/legal_assistant_nokey.postman_collection.json -e postman/local.postman_environment.json
# 5. repo hygiene
git ls-files | grep -E '(^|/)\.env$' ; git ls-files '*.py' '*.js' '*.html' '*.css' | xargs wc -l | tail -1
docker compose down
```
If any step fails, the build is not ready — fix before reporting done.

### 12.8 Honest limits to state in the README (don't hide these)
- Verification checks citations **against the ingested dataset snapshot only**; it cannot detect amendments or overruled judgments after that snapshot (`currency_notice`).
- Indian-language voices vary by device/browser; server voices exist for fewer languages than the UI supports (§7C).
- Marathi/Malayalam/Kannada speech recognition and translation are weaker than Hindi/English; that is why transcript confirmation exists.
- Fixed refusal/disclaimer strings in 5 non-English languages need native-speaker review.
- Not legal advice.

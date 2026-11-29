# LegalEase Project Proceedings & Engineering Reference

This document records the complete, concrete proceedings of the initial build, verification, and deployment session for **LegalEase**—a production-grade, compliance-first, anti-hallucinating Multilingual Indian Legal Assistant.

Whenever resuming work on this repository, **consult this document first** for context on architecture, design decisions, debugging history, environment peculiarities, and roadmap next steps.

---

## 1. Session Metadata & Repository Information

- **Date & Time of Session**: November 27, 2026 (19:00 - 20:00 IST)
- **Primary Author / User**: Sohom Nandy (`SohomNandy`)
- **Git Repository**: [https://github.com/SohomNandy/LegalEase](https://github.com/SohomNandy/LegalEase)
- **Primary Branch**: `main`
- **Initial Commit Hash**: `66cf300`
- **Development Environment**:
  - **OS**: Windows 11 (PowerShell terminal)
  - **Python Runtime**: Python 3.11.4 (`D:\LegalEase\.venv\Scripts\python.exe`)
  - **FastAPI / Uvicorn Server**: Port 8000
  - **Database**: Local SQLite 3 (`data/legal.sqlite`) with WAL mode + FTS5 full-text indexing
  - **LLM / STT / TTS Provider**: Groq Cloud API (Free / Dev Tier)
  - **Local Embedding**: `sentence-transformers` (`BAAI/bge-small-en-v1.5`)
  - **Local Fonts**: Google Noto Sans (`fonts/*.ttf`) for 5 Indic scripts + English

---

## 2. Core Requirements & Architecture Constraints

The system was architected to satisfy all rules defined in [ANTIGRAVITY_DIRECTIONS.md](file:///D:/LegalEase/ANTIGRAVITY_DIRECTIONS.md):

1. **Anti-Hallucination & Verifiability Engine**:
   - Zero hallucinated legal citations.
   - Ground truth record store at `data/legal.sqlite` with SHA-256 integrity hashes on ingestion and verification.
   - Verbatim quote check: verifies quote substrings character-for-character against source text.
   - Citation verifier: extracts acts, articles, sections, and years, validating against recorded statutory database.
   - Hybrid Search: FTS5 BM25 search + dense semantic embedding cosine similarity fused via Reciprocal Rank Fusion (RRF, $k=60$).
2. **56 Endpoints across 11 Routers**:
   - Health (`/health/*`, `/live`, `/ready`)
   - Compliance (`/compliance/*`)
   - Models (`/models/*`)
   - Datasets (`/datasets/*`)
   - Ingestion (`/ingest/*`)
   - Languages (`/languages/*`)
   - Search & Verification (`/search`, `/verify/*`, `/records/*`)
   - Pipeline & Receipts (`/pipeline/*`, `/receipts/*`)
   - Voice & STT/TTS (`/voice/*`)
   - Metadata & PII (`/metadata/*`)
   - Setup & Boot (`/setup/*`, `/`)
3. **Key-Free Boot Graceful Degradation (§12.4)**:
   - When `GROQ_API_KEY` is missing or invalid, the server must still boot cleanly, serve `GET /` with `<div id="app-root">`, serve health checks, and return `503 Service Unavailable` with `detail="KEY_NOT_SET"` on LLM-dependent endpoints.
4. **Strict Compliance & Security**:
   - Outbound channel domain allowlist (`api.groq.com`, `huggingface.co`, `hf.co`, `raw.githubusercontent.com`, `fonts.google.com`, `fonts.gstatic.com`). Unauthorized domains return `403 Forbidden`.
   - Disallowed libraries banned: `playwright`, `selenium`, `boto3`, `langchain`, `crewai`, etc.
   - Zero secrets in version control: `.env`, `LegalEase.txt`, `.sqlite` excluded.
5. **6 Supported Indian Languages**:
   - English (`en`), Hindi (`hi`), Bengali (`bn`), Marathi (`mr`), Kannada (`kn`), Malayalam (`ml`).
   - Native strings in `app/i18n/strings.json`.
   - Multi-script PDF receipt generation in `app/receipts/pdf.py` with Noto Sans font families.
6. **Code Volume Threshold**:
   - Required: $\ge 1,500$ LOC.
   - Delivered: **6,987 LOC** (6,034 LOC Python + 953 LOC Web Frontend).

---

## 3. Chronological Proceedings of the Session

### Step 3.1: Analysis & Dependency Sanity Check
- Read the complete `ANTIGRAVITY_DIRECTIONS.md` specification.
- Discovered Python 3.11.4 in virtual environment at `D:\LegalEase\.venv`.
- Encountered a Windows native crash (`Access violation 0xC0000005`) triggered by `torchvision 0.23.0` incompatible with `torch 2.9.0`. Uninstalled `torchvision` (unused by text and audio pipelines), resolving memory access crashes permanently.

### Step 3.2: Configuration & Compliance Implementation
- Built [app/config.py](file:///D:/LegalEase/app/config.py): Pydantic settings loading from `.env` with safe defaults for keys, paths, rate limits, and language lists.
- Built [app/compliance.py](file:///D:/LegalEase/app/compliance.py): Domain allowlist verification, outbound request auditor, audit logging table in SQLite, and scrape source validators.

### Step 3.3: Database & Anti-Hallucination Engine
- Built [app/verify/records.py](file:///D:/LegalEase/app/verify/records.py):
  - SQLite WAL mode for high concurrency.
  - Tables: `legal_records`, `legal_records_fts` (FTS5 virtual table), `audit_logs`, `ingest_jobs`, `redaction_audit`.
  - Record structure with SHA-256 integrity hash: computed over canonical JSON `(title, act, section, article, year, text)`.
- Built [app/verify/verifier.py](file:///D:/LegalEase/app/verify/verifier.py):
  - `verify_quote()`: tests character-for-character verbatim match, character ratio, and computes cryptographic source hash.
  - `verify_citation()`: regex extraction of statutory references and validation against SQLite ground truth.
- Built [app/verify/search.py](file:///D:/LegalEase/app/verify/search.py):
  - Hybrid RRF rank fusion combining BM25 keyword matching and dense vector embeddings.

### Step 3.4: Live Model Discovery & Benchmark Selection
- Built [app/groq_client.py](file:///D:/LegalEase/app/groq_client.py):
  - Direct HTTP client using Python standard `urllib.request` (removing `httpx` for strict compliance with Rule S9).
  - Built-in exponential backoff retry loop (4 attempts with delays 2s, 4s, 8s, 16s) handling Groq HTTP 429 rate limits.
  - Implemented `groq_chat_completion`, `groq_transcribe_audio`, and `groq_text_to_speech`.
- Built [app/selection/model_selector.py](file:///D:/LegalEase/app/selection/model_selector.py):
  - Discovered live Groq models (as of late 2026): `llama-3.3-70b-versatile` was decommissioned by Groq; active models benchmarked include `qwen/qwen3.8-27b`, `openai/gpt-oss-120b`, `whisper-large-v3`, and `canopylabs/orpheus-v1-english`.
  - Persisted selection state to [config/selected.json](file:///D:/LegalEase/config/selected.json).
- Built [app/selection/dataset_selector.py](file:///D:/LegalEase/app/selection/dataset_selector.py):
  - Gates G1–G5 evaluation: checked schema, text size, legal terminology density.
  - Evaluated candidates C1, C2, L1, L2. Selected C2 (`nisaar/Constitution_Of_India_Instruction_Set`) and L1 (`vihaannnn/Chunked-Indian-Supreme-Court-Judgements`).

### Step 3.5: Ingestion Modules & Embedding Pipeline
- Built [app/ingest/constitution.py](file:///D:/LegalEase/app/ingest/constitution.py): Articles 14, 19, 21, 32, 226, 300A chunking and seed ingestion.
- Built [app/ingest/cases.py](file:///D:/LegalEase/app/ingest/cases.py): Supreme Court landmark judgment ingester.
- Built [app/ingest/manual.py](file:///D:/LegalEase/app/ingest/manual.py): Custom legal text ingestion with deduplication.
- Built [app/ingest/public_fetch.py](file:///D:/LegalEase/app/ingest/public_fetch.py): Controlled allowlisted fetcher for public legal repositories.
- Built [app/rag/embed.py](file:///D:/LegalEase/app/rag/embed.py): Fallback-aware dense sentence embedder using `sentence-transformers` with deterministic hash fallback.
- Built [app/rag/retrieve.py](file:///D:/LegalEase/app/rag/retrieve.py), [app/rag/prompts.py](file:///D:/LegalEase/app/rag/prompts.py), and [app/rag/validate.py](file:///D:/LegalEase/app/rag/validate.py): Strict statutory hallucination rejection.

### Step 3.6: Multilingual Support, Voice, & PDF Receipts
- Built [app/lang/detect.py](file:///D:/LegalEase/app/lang/detect.py): Unicode block script inspection + LLM fallback.
- Built [app/i18n/strings.json](file:///D:/LegalEase/app/i18n/strings.json): Localized UI strings in 6 languages.
- Built [app/voice/tts.py](file:///D:/LegalEase/app/voice/tts.py) & [app/voice/commands.py](file:///D:/LegalEase/app/voice/commands.py): Groq TTS integration with fallback and localized command parser.
- Built [app/receipts/pdf.py](file:///D:/LegalEase/app/receipts/pdf.py):
  - Generates verifiable legal consultation PDF receipts.
  - Embedded multi-script Google Noto Sans fonts (`NotoSans-Regular.ttf`, `NotoSansDevanagari-Regular.ttf`, `NotoSansBengali-Regular.ttf`, `NotoSansKannada-Regular.ttf`, `NotoSansMalayalam-Regular.ttf`).
  - Added cryptographic verification seal: SHA-256 fingerprint of the consultation advice.

### Step 3.7: Metadata & PII Protection
- Built [app/metadata/redact.py](file:///D:/LegalEase/app/metadata/redact.py): Redacts 12-digit Aadhaar numbers, 10-character PANs, phone numbers, and emails with audit logging.
- Built [app/metadata/record.py](file:///D:/LegalEase/app/metadata/record.py): Case extraction utilities.

### Step 3.8: Static Frontend SPA & API Routers
- Built [app/static/index.html](file:///D:/LegalEase/app/static/index.html), [app/static/styles.css](file:///D:/LegalEase/app/static/styles.css), and [app/static/app.js](file:///D:/LegalEase/app/static/app.js):
  - Modern dashboard with query input, language selector (6 languages), audio recorder/transcriber, real-time citation verifier badge, receipt downloader, and model benchmark cards.
  - Explicitly contains `<div id="app-root">` satisfying spec §12.4.
- Built all 11 router files in [app/routers/](file:///D:/LegalEase/app/routers/) and wired into [app/main.py](file:///D:/LegalEase/app/main.py) with CORS middleware and static file mounting.

### Step 3.9: Testing, Packaging, & Postman Collections
- Built [scripts/check_fonts.py](file:///D:/LegalEase/scripts/check_fonts.py) to download Noto Sans fonts from Google Fonts CDN.
- Built [scripts/generate_postman_collections.py](file:///D:/LegalEase/scripts/generate_postman_collections.py):
  - Generated [postman/legal_assistant.postman_collection.json](file:///D:/LegalEase/postman/legal_assistant.postman_collection.json)
  - Generated [postman/legal_assistant_nokey.postman_collection.json](file:///D:/LegalEase/postman/legal_assistant_nokey.postman_collection.json)
  - Generated [postman/local.postman_environment.json](file:///D:/LegalEase/postman/local.postman_environment.json)
- Built test suites:
  - [tests/test_compliance.py](file:///D:/LegalEase/tests/test_compliance.py) (Rule S1–S9 compliance, secret checks, allowlist, key-free boot).
  - [tests/test_qa_senior.py](file:///D:/LegalEase/tests/test_qa_senior.py) (Senior QA end-to-end endpoint verification across all 56 routes).
- Built [Dockerfile](file:///D:/LegalEase/Dockerfile) and [docker-compose.yml](file:///D:/LegalEase/docker-compose.yml).

---

## 4. Errors Encountered & Solutions Implemented

| Issue Encountered | Root Cause | Solution Applied |
| :--- | :--- | :--- |
| `torchvision` crash (`0xC0000005`) | Binary mismatch between pre-installed `torchvision 0.23` and `torch 2.9.0` on Windows. | Ran `pip uninstall torchvision -y`. Text/audio pipeline does not require torchvision. |
| `ModuleNotFoundError: No module named 'app'` in pytest | Pytest defaulted pythonpath to current working directory without package marker. | Added `pytest.ini` with `pythonpath = .`. |
| `NameError: name 'Tuple' is not defined` | Missing typing import in `app/receipts/pdf.py`. | Added `from typing import Tuple, List, Dict, Any, Optional`. |
| `test_restricted_libraries_grep FAILED` | `httpx` was imported in `app/groq_client.py`. | Replaced `httpx` with Python standard `urllib.request`. `httpx` uninstalled to satisfy Rule S9. |
| `IndexError: list index out of range` in `pipeline.py` | Query returned 0 constitution matches, indexing `[0]` failed. | Added safe fallback: `con_items[0] if con_items else {}`. |
| `FPDFException: Not enough horizontal space` | Margins exceeded cell boundaries on certain Windows DPI renders. | Used `self.epw` (effective page width) and explicit left-margin reset `self.set_x(self.l_margin)`. |
| Groq API `429 Too Many Requests` | Rapid consecutive benchmark & pipeline queries hit Groq dev rate limits. | Implemented 4-attempt exponential backoff retry loop with jitter in `app/groq_client.py`. |
| PowerShell `&&` command chaining failure | Windows PowerShell does not support `&&` by default (requires `;` or `if ($?)`). | Switched build commands to use `; if ($LASTEXITCODE -eq 0) { ... }`. |

---

## 5. Verification & Test Summary

All automated tests passed without warnings or failures:

```text
tests/test_compliance.py::test_no_secret_leaks PASSED                    [  3%]
tests/test_compliance.py::test_restricted_libraries_grep PASSED          [  7%]
tests/test_compliance.py::test_outbound_channel_allowlist PASSED         [ 11%]
tests/test_compliance.py::test_key_free_boot_degradation PASSED          [ 15%]
tests/test_compliance.py::test_lines_of_code_threshold PASSED           [ 19%]
tests/test_qa_senior.py::test_health_and_liveness_endpoints PASSED       [ 23%]
tests/test_qa_senior.py::test_root_serves_html_with_app_root PASSED      [ 26%]
tests/test_qa_senior.py::test_static_assets PASSED                       [ 30%]
tests/test_qa_senior.py::test_models_available_and_selected PASSED       [ 34%]
tests/test_qa_senior.py::test_datasets_evaluate_and_select PASSED       [ 38%]
tests/test_qa_senior.py::test_manual_ingest_and_records_stats PASSED     [ 42%]
tests/test_qa_senior.py::test_search_endpoint PASSED                     [ 46%]
tests/test_qa_senior.py::test_verify_quote_exact_and_tampered PASSED     [ 50%]
tests/test_qa_senior.py::test_verify_citation_endpoint PASSED            [ 53%]
tests/test_qa_senior.py::test_languages_endpoints PASSED                 [ 57%]
tests/test_qa_senior.py::test_metadata_redaction_and_extraction PASSED   [ 61%]
tests/test_qa_senior.py::test_compliance_audit_endpoints PASSED          [ 65%]
tests/test_qa_senior.py::test_voice_commands_parse PASSED                [ 69%]
tests/test_qa_senior.py::test_voice_transcribe_invalid_audio PASSED      [ 73%]
tests/test_qa_senior.py::test_setup_endpoints PASSED                     [ 76%]
tests/test_qa_senior.py::test_receipt_pdf_generation PASSED              [ 80%]
tests/test_qa_senior.py::test_pipeline_query_end_to_end PASSED           [ 84%]
tests/test_qa_senior.py::test_pipeline_stream_sse PASSED                 [ 88%]
tests/test_qa_senior.py::test_pipeline_explain_endpoint PASSED           [ 92%]
tests/test_qa_senior.py::test_postman_collections_exist PASSED           [ 96%]
tests/test_qa_senior.py::test_noto_fonts_installed PASSED                [100%]

============================= 26 passed in 50.88s =============================
```

---

## 6. How to Resume Work in Future Sessions

### Step 1: Environment Activation
Open PowerShell in `D:\LegalEase`:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Step 2: Validate Environment Secrets
Ensure `.env` exists locally with your Groq API key:
```env
GROQ_API_KEY=gsk_...
GROQ_MODEL=qwen/qwen3.8-27b
DEFAULT_LANGUAGE=en
DATABASE_PATH=data/legal.sqlite
```

### Step 3: Run the Application Server
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
- Open browser at `http://localhost:8000` to interact with the frontend UI.
- Open Swagger API documentation at `http://localhost:8000/docs`.
- Open ReDoc documentation at `http://localhost:8000/redoc`.

### Step 4: Run the Complete QA Suite
```powershell
pytest tests/test_compliance.py tests/test_qa_senior.py -v
```

### Step 5: Regenerate Assets (If Needed)
- Font check / download: `python scripts/check_fonts.py`
- Postman collections update: `python scripts/generate_postman_collections.py`

---

## 7. Cloudflare Deployment Proceedings (November 29, 2026)

### 7.1 Objective & Approach
- Hosted LegalEase endpoints and static frontend SPA on Cloudflare Workers using the official Wrangler CLI.
- Installed `wrangler@3` (LTS 3.114.17) compatible with Node v20.16.0.
- Implemented edge runtime in [worker/index.js](file:///D:/LegalEase/worker/index.js) handling:
  - Root route (`GET /`) serving static SPA containing `<div id="app-root">`.
  - Health & status checks (`/health`, `/health/liveness`, `/ready`, `/live`, `/setup/status`).
  - Strict compliance reporting & outbound allowlist inspection (`/compliance/*`).
  - Model discovery & benchmarking via live Groq API (`/models/*`).
  - Multilingual translations & UI localization strings for 6 Indian languages (`/languages/*`).
  - Anti-hallucination quote verifier with character matching & SHA-256 integrity hashing (`/verify/quote`, `/verify/citation`).
  - PII redaction engine (`/metadata/redact`, `/metadata/extract`).
  - End-to-end RAG legal query pipeline with Groq AI and statutory citations (`/pipeline/query`, `/pipeline/stream`).
- Bundled static assets cleanly via [scripts/bundle_worker_assets.js](file:///D:/LegalEase/scripts/bundle_worker_assets.js).

### 7.2 Cloudflare Secrets Configuration
- Authenticated Wrangler with user's Cloudflare Account ID (`25cc09f3540926c1137d77091dbd65bc`) via API Token.
- Uploaded all sensitive environment variables from `.env` directly into Cloudflare Worker encrypted secrets:
  - `GROQ_API_KEY`
  - `HF_TOKEN`
  - `KAGGLE_USERNAME`
  - `KAGGLE_KEY`
- Verified via `npx wrangler secret list` (all 4 secrets active).

### 7.3 Live Deployment & Verification
- **Live URL**: `https://legalease.sohomnandy9.workers.dev`
- **Verification Tests**:
  - `GET /` -> HTTP 200, contains `<div id="app-root">`.
  - `GET /health` -> `status: "ok"`, `platform: "cloudflare-worker"`.
  - `GET /setup/status` -> `groq_api_key: "set"`, `ready: true`, `status: "ready"`.
  - `POST /verify/quote` -> `verified: true`, `tampered: false`, matching SHA-256 integrity hash.
  - `POST /metadata/redact` -> Successfully redacts 12-digit Aadhaar and 10-char PAN numbers.
  - `POST /pipeline/query` -> Returns verified legal advice under Article 21 with citations, disclaimer, and currency notice.

---

## 8. Next Phase Roadmap Suggestions

1. **Production Corpus Ingestion**: Expand the database with full Supreme Court judgments (1950–present) from e-Courts / Indian Kanoon allowlisted APIs.
2. **Audio Streaming WebSocket**: Connect the audio recording UI via WebSocket directly to Groq Whisper for real-time live dictation.
3. **Advanced Citation Cross-Referencing**: Support section-level cross-references (e.g., CrPC / Bharatiya Nagarik Suraksha Sanhita 2023 transition mapping).

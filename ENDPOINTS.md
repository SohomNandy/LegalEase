# LegalEase API Endpoints Reference Guide

This document provides the complete, authoritative catalog of all API endpoints hosted on **Cloudflare Workers** and available locally via FastAPI. Use this guide as a direct reference when running manual or automated tests in **Postman**.

---

## 🌐 Base URLs

| Environment | Base URL | Status |
| :--- | :--- | :--- |
| **Cloudflare Workers (Live Production)** | `https://legalease.sohomnandy9.workers.dev` | 🟢 Active & Verified (51/51 Passed) |
| **Local Development Server** | `http://127.0.0.1:8000` | 🟢 Active |

### Postman Quick Configuration
1. In Postman, open your environment (`local.postman_environment.json` or create a new one).
2. Set variable:
   ```json
   {
     "base_url": "https://legalease.sohomnandy9.workers.dev"
   }
   ```
3. Import the official Postman collection from [postman/legal_assistant.postman_collection.json](file:///D:/LegalEase/postman/legal_assistant.postman_collection.json).
4. Run collection with Postman Collection Runner.

---

## 📋 Comprehensive Endpoints Catalog

### Folder 0: Setup & Health

| # | Endpoint Name | Method | Path | Expected Status | Description / Payload |
|---|:---|:---:|:---|:---:|:---|
| 1 | `#1 Health Check` | `GET` | `/health` | `200` | Returns server health, platform (`cloudflare-worker`), and uptime. |
| 2 | `#2 Compliance Allowlist` | `GET` | `/compliance/allowlist` | `200` | Lists permitted outbound hosts (`api.groq.com`, `huggingface.co`, etc.). |
| 3 | `#4 Models Available` | `GET` | `/models/available` | `200` | Returns live active Groq models (`qwen/qwen3.8-27b`, `openai/gpt-oss-120b`). |
| 4 | `#5 Models Select` | `POST` | `/models/select` | `200` | Selects active model. Body: `{"model": "qwen/qwen3.8-27b"}`. |
| 5 | `#6 Models Selected` | `GET` | `/models/selected` | `200` | Returns currently selected LLM, STT, and TTS models. |
| 6 | `#7 Datasets Candidates` | `GET` | `/datasets/candidates` | `200` | Lists Hugging Face datasets that passed G1–G5 gates (C2, L1). |
| 7 | `#8 Datasets Select` | `POST` | `/datasets/select` | `200` | Selects datasets. Body: `{"constitution": "C2", "cases": "L1"}`. |
| 8 | `#9 Datasets Selected` | `GET` | `/datasets/selected` | `200` | Returns active dataset bindings. |
| 9 | `#10 Ingest Constitution` | `POST` | `/ingest/constitution` | `200` | Triggers chunking and indexing of constitutional articles. |
| 10 | `#11 Ingest Cases` | `POST` | `/ingest/cases` | `200` | Triggers indexing of landmark Supreme Court cases. |
| 11 | `#12 Ingest Status` | `GET` | `/ingest/status` | `200` | Reports status of ingestion worker (`idle` / `succeeded`). |
| 12 | `#40 TTS Select` | `POST` | `/tts/select` | `200` | Selects voice model. Body: `{"voice": "piper-hi_IN-priyamvada-medium"}`. |
| 13 | `#41 TTS Selected` | `GET` | `/tts/selected` | `200` | Returns selected voice engine and model identifier. |

---

### Folder 0b: Bootstrap & Main Screen

| # | Endpoint Name | Method | Path | Expected Status | Description / Payload |
|---|:---|:---:|:---|:---:|:---|
| 14 | `#48 Main Screen HTML` | `GET` | `/` | `200` | Serves static SPA dashboard containing `<div id="app-root">`. |
| 15 | `#49 Setup Status` | `GET` | `/setup/status` | `200` | Inspects secret keys status (`groq: set`, `hf: set`, `kaggle: set`). |
| 16 | `#50 Setup Bootstrap` | `POST` | `/setup/bootstrap` | `202` | Asynchronously bootstraps core databases and seed articles. |

---

### Folder 0c: Manual Data & Scraping Registry

| # | Endpoint Name | Method | Path | Expected Status | Description / Payload |
|---|:---|:---:|:---|:---:|:---|
| 17 | `#52 Manual Datasets Manifest` | `GET` | `/datasets/manual-manifest` | `200` | Manifest of downloadable fallback legal dataset files. |
| 18 | `#55 Scrape Sources Registry` | `GET` | `/scrape/sources` | `200` | Registry of approved public legal sources (e.g. ECI, India Code). |

---

### Folder 1: Legal Pipeline & RAG

| # | Endpoint Name | Method | Path | Expected Status | Description / Payload |
|---|:---|:---:|:---|:---:|:---|
| 19 | `#14 Translate To English` | `POST` | `/translate/to-english` | `200` | Translates user input into English. Body: `{"text": "...", "source_language": "hi"}`. |
| 20 | `#15 Retrieve Constitution` | `POST` | `/retrieve/constitution` | `200` | Retrieves relevant constitutional articles via semantic & BM25 search. |
| 21 | `#16 Retrieve Cases` | `POST` | `/retrieve/cases` | `200` | Retrieves landmark precedents from case law store. |
| 22 | `#17 Validate Constitutional` | `POST` | `/validate/constitutional` | `200` | Validates groundedness against statutory articles. |
| 23 | `#18 Validate Precedent` | `POST` | `/validate/precedent` | `200` | Validates citations against verified Supreme Court rulings. |
| 24 | `#19 Translate From English` | `POST` | `/translate/from-english` | `200` | Translates response back to target Indic language. |
| 25 | `#20 Analyze Issue` | `POST` | `/analyze-issue` | `200` | Full legal issue analysis. Body: `{"issue_text": "Arrested without grounds", "language": "en"}`. |
| 26 | `#21 Receipt Generate` | `POST` | `/receipt` | `201` | Generates a verifiable legal receipt. Returns `{"receipt_id": "...", "verification_hash": "..."}`. |
| 27 | `#22 Receipt Download` | `GET` | `/receipt/{receipt_id}/download` | `200` | Downloads generated receipt as PDF (`Content-Type: application/pdf`). |

---

### Folder 2: Languages

| # | Endpoint Name | Method | Path | Expected Status | Description / Payload |
|---|:---|:---:|:---|:---:|:---|
| 28 | `#23 Languages List` | `GET` | `/languages` | `200` | Returns all 6 supported languages (`en`, `hi`, `bn`, `mr`, `kn`, `ml`). |
| 29 | `#24 Language Detect` | `POST` | `/language/detect` | `200` | Detects language script. Body: `{"text": "कायद्यानुसार समानता"}`. |

---

### Folder 3: Search & Anti-Hallucination Verification

| # | Endpoint Name | Method | Path | Expected Status | Description / Payload |
|---|:---|:---:|:---|:---:|:---|
| 30 | `#25 Search Constitution` | `POST` | `/search/constitution` | `200` | Searches statutory articles. Body: `{"query": "life and liberty"}`. |
| 31 | `#26 Search Cases` | `POST` | `/search/cases` | `200` | Searches judicial precedents. Body: `{"query": "basic structure"}`. |
| 32 | `#27 Exact Article Lookup` | `GET` | `/constitution/articles/21` | `200` | Returns exact statutory text of Article 21. |
| 33 | `#29 Verify Article` | `POST` | `/verify/article` | `200` | Verifies article text verbatim with exact matching. |
| 34 | `#30 Verify Case` | `POST` | `/verify/case` | `200` | Verifies case judgment citation against law reports. |
| 35 | `#31 Verify Citations` | `POST` | `/verify/citations` | `200` | Scans text for unverified citations (e.g. catches non-existent `Article 999`). |

---

### Folder 4: Voice, STT & TTS

| # | Endpoint Name | Method | Path | Expected Status | Description / Payload |
|---|:---|:---:|:---|:---:|:---|
| 36 | `#32 Voices List` | `GET` | `/voices?lang=hi` | `200` | Lists available TTS voice models for the given language. |
| 37 | `#33 Voice Sample` | `GET` | `/voices/piper-hi_IN-priyamvada-medium/sample` | `200` | Returns sample audio in WAV format (`Content-Type: audio/wav`). |
| 38 | `#34 User Preferences Get` | `GET` | `/users/u_postman/preferences` | `200` | Retrieves voice & language preferences for user `u_postman`. |
| 39 | `#35 User Preferences Put` | `PUT` | `/users/u_postman/preferences` | `200` | Updates voice settings. Body: `{"language": "hi", "speech_speed": 1.0}`. |
| 40 | `#36 TTS Synthesize` | `POST` | `/tts` | `200` | Synthesizes speech from text. Returns audio WAV binary. |
| 41 | `#38 Voice Command` | `POST` | `/voice/command` | `200` | Parses spoken intent. Body: `{"command": "slower"}` -> intent `SLOWER`. |

---

### Folder 5: Metadata & Privacy

| # | Endpoint Name | Method | Path | Expected Status | Description / Payload |
|---|:---|:---:|:---|:---:|:---|
| 42 | `#42 Record Metadata` | `POST` | `/metadata/record` | `201` | Records consultation metadata with consent. Form-urlencoded: `user_id=u_postman&consent_to_store=true&text=...`. |
| 43 | `#43 Get One Metadata` | `GET` | `/metadata/{metadata_id}` | `200` | Retrieves a specific stored metadata record by ID. |
| 44 | `#44 List Metadata` | `GET` | `/metadata?user_id=u_postman&limit=20` | `200` | Lists recorded metadata records for user. |
| 45 | `#47 Delete User Data` | `DELETE` | `/users/u_postman/data` | `200` | GDPR/DPDP-compliant deletion of all user data. |

---

### Folder 6: Negative & Edge Case Tests

| # | Endpoint Name | Method | Path | Expected Status | Description / Payload |
|---|:---|:---:|:---|:---:|:---|
| 46 | `N1 Unsupported Language (French)` | `POST` | `/translate/to-english` | `422` | Rejects non-Indic/unsupported language (`{"input_lang": "fr"}`). |
| 47 | `N2 Analyze Empty Text` | `POST` | `/analyze-issue` | `422` | Rejects empty issue description (`{"issue_text": ""}`). |
| 48 | `N3 Unknown Article 9999` | `GET` | `/constitution/articles/9999` | `404` | Returns 404 for non-existent constitutional article. |
| 49 | `N4 Unknown Receipt Download` | `GET` | `/receipt/rc_nope/download` | `404` | Returns 404 when downloading non-existent receipt. |
| 50 | `N5 Metadata No Consent` | `POST` | `/metadata/record` | `422` | Rejects metadata recording when `consent_to_store` is false/missing. |
| 51 | `N6 Ingest Reset No Confirm` | `POST` | `/ingest/reset` | `422` | Rejects database wipe when `confirm=true` is omitted. |

---

## ⚡ Additional Modular REST Endpoints

In addition to the Postman collection endpoints, the Cloudflare Worker hosts the following modular REST endpoints:

| Endpoint Name | Method | Path | Description |
|:---|:---:|:---|:---|
| **Quote Verifier** | `POST` | `/verify/quote` | Computes SHA-256 fingerprint & verbatim character ratio. Body: `{"quote": "...", "source_text": "..."}`. |
| **Citation Verifier** | `POST` | `/verify/citation` | Checks statutory act/article syntax against legal database. |
| **PII Redactor** | `POST` | `/metadata/redact` | Redacts Aadhaar, PAN, phone numbers, and emails. Body: `{"text": "..."}`. |
| **Metadata Extract** | `POST` | `/metadata/extract` | Extracts statutory mentions and court jurisdiction from judgment text. |
| **RAG Query Pipeline** | `POST` | `/pipeline/query` | Live RAG analysis with Groq LLM, verified citations, and disclaimer. |
| **RAG Streaming** | `POST` | `/pipeline/stream` | Server-Sent Events (SSE) streaming RAG response. |
| **Simplified Explanation** | `POST` | `/pipeline/explain` | Simplified citizen explanation for a constitutional article. |
| **Language Strings** | `GET` | `/languages/strings/{lang}` | Localized UI strings for Indic language code (`hi`, `bn`, `mr`, `kn`, `ml`, `en`). |
| **Liveness & Readiness** | `GET` | `/live`, `/ready` | Kubernetes/Cloud-native liveness & readiness health checks. |

---

## 🧪 Automated Verification Script

To re-verify all 51 endpoints against Cloudflare at any time, run:

```powershell
python scripts/test_cloudflare_endpoints.py
```

**Latest Automated Test Run Results**:
- **Total Tested**: 51
- **Passed**: 51 (100%)
- **Failed**: 0
- **Average Edge Latency**: ~550ms - 750ms

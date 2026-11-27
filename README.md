# LegalEase - Multilingual Indian Legal Assistant (RAG)

An autonomous, multilingual Indian legal assistant powered by evidence-grounded Retrieval-Augmented Generation (RAG). Built for Bharat to empower citizens in 6 languages: **English, Hindi, Bengali, Marathi, Kannada, and Malayalam**.

---

## 🚀 Quick Start (Zero Keys Required to Start)

The application starts and renders its interface with **zero secret keys**:

```bash
# 1. Clone the repository
git clone https://github.com/SohomNandy/LegalEase.git
cd LegalEase

# 2. Run with Docker Compose
docker compose up --build

# 3. Open in your browser
http://localhost:8000
```

Interactive OpenAPI Documentation: `http://localhost:8000/docs`

---

## 🌟 Key Features

1. **Zero-Hallucination Legal Reasoning**:
   - Every legal statement is verified against official Constitutional records and verified Supreme Court precedents stored with cryptographic SHA-256 hashes in SQLite FTS5.
   - Refuses rather than guesses (`NO_VERIFIED_CONTEXT`) if no verified source supports the issue.

2. **Multilingual (6 Languages)**:
   - English, हिन्दी (Hindi), বাংলা (Bengali), मराठी (Marathi), ಕನ್ನಡ (Kannada), മലയാളം (Malayalam).
   - Strict same-language reply policy: text in $\to$ text in the same language; speech in $\to$ speech in the same language.

3. **Voice Input & Spoken Answers**:
   - Voice input via Groq Whisper (`whisper-large-v3`).
   - Voice output via Groq Orpheus (English) and Piper / Meta MMS-TTS Indic voices.
   - Closed-loop spoken control commands (`READ_AGAIN`, `STOP`, `SLOWER`, `FASTER`, `GENERATE_RECEIPT`).

4. **Official PDF Receipt Generation**:
   - Downloadable PDF receipts using `fpdf2` and Google Noto Sans font families for Latin, Devanagari, Bengali, Kannada, and Malayalam scripts.

5. **Privacy & DPDP Act Compliance**:
   - User metadata recorded strictly in English with redaction of Aadhaar numbers, phone numbers, PAN, and emails.
   - Full user data erasure on request (`DELETE /users/{user_id}/data`).

---

## 🔑 Adding API Keys (Optional for Full Features)

To enable live LLM reasoning, speech-to-text, and English TTS:

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Add your `GROQ_API_KEY`:
   ```dotenv
   GROQ_API_KEY=gsk_...
   HF_TOKEN=hf_...
   ```
3. Restart or rebuild the container:
   ```bash
   docker compose up --build
   ```

---

## 🛠️ Testing & Senior QA Audit

Run the automated test suite covering compliance, anti-hallucination gates, and negative tests:

```bash
pytest tests/test_compliance.py tests/test_qa_senior.py -v
```

---

## 📄 Honest Limitations & Disclaimers

- Informational summary only, not formal legal counsel.
- Verification checks citations strictly against the ingested snapshot.
- Fixed safety refusals and disclaimers in regional languages are subject to continuous review.

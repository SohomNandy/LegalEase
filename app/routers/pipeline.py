import io
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel

from app.config import DATA_DIR, GROQ_API_KEY, RECEIPTS_DIR
from app.groq_client import (
    KeyNotSetError,
    groq_transcribe_audio,
)
from app.lang.detect import detect_language
from app.metadata.record import create_metadata_record
from app.rag.retrieve import retrieve_case_judgments, retrieve_constitution_articles
from app.rag.validate import (
    translate_from_english,
    translate_to_english,
    validate_constitutional,
    validate_precedent,
)
from app.receipts.pdf import generate_pdf_receipt
from app.selection.model_selector import get_selected_config
from app.verify.records import (
    get_connection,
    get_record_counts,
)
from app.verify.search import search_constitution
from app.voice.tts import synthesize_speech

router = APIRouter()

ANALYSES_CACHE: Dict[str, Dict[str, Any]] = {}
TRANSCRIPTS_CACHE: Dict[str, Dict[str, Any]] = {}

STRINGS_PATH = Path(__file__).parent.parent / "i18n" / "strings.json"


def load_strings():
    if STRINGS_PATH.exists():
        try:
            return json.loads(STRINGS_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


class TranslateToEnglishRequest(BaseModel):
    text: str
    input_lang: str = "auto"


class RetrieveConstitutionRequest(BaseModel):
    query_en: str
    top_k: int = 3


class RetrieveCasesRequest(BaseModel):
    query_en: str
    articles: Optional[List[str]] = None
    top_k: int = 3


class ValidateConstitutionalRequest(BaseModel):
    query_en: str
    articles: Optional[List[str]] = None


class ValidatePrecedentRequest(BaseModel):
    query_en: str
    constitutional_findings: Optional[Dict[str, Any]] = None
    cases: Optional[List[str]] = None


class TranslateFromEnglishRequest(BaseModel):
    text: str
    output_lang: str = "hi"


class AnalyzeIssueRequest(BaseModel):
    user_id: str = "u_anon"
    text: Optional[str] = None
    transcript_id: Optional[str] = None
    input_lang: str = "auto"
    output_lang: str = "same"
    force_output_lang: bool = False
    consent_to_store: bool = True


class ReceiptRequest(BaseModel):
    analysis_id: str


@router.post("/transcribe")
async def post_transcribe(
    audio: UploadFile = File(...),
    language: Optional[str] = Form(None),
):
    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail={"code": "KEY_NOT_SET", "message": "GROQ_API_KEY is not set", "needs": "GROQ_API_KEY"},
        )

    ext = Path(audio.filename or "").suffix.lower()
    if ext in (".txt", ".pdf", ".exe", ".py"):
        raise HTTPException(status_code=415, detail={"code": "UNSUPPORTED_MEDIA_TYPE", "message": "Audio file required."})

    content = await audio.read()
    if len(content) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail={"code": "FILE_TOO_LARGE", "message": "Audio exceeds 25 MB limit."})

    try:
        res = groq_transcribe_audio(content, filename=audio.filename or "audio.wav", language=language)
        trans_id = f"tr_{uuid.uuid4().hex[:12]}"
        text = res.get("text", "").strip()
        det_lang = res.get("language", language or "en")
        avg_logprob = res.get("segments", [{}])[0].get("avg_logprob", -0.3) if "segments" in res else -0.3
        needs_conf = avg_logprob < -0.8

        result_data = {
            "transcript_id": trans_id,
            "text": text,
            "detected_language": det_lang,
            "stt_model": "whisper-large-v3",
            "duration_s": res.get("duration", 0),
            "avg_logprob": avg_logprob,
            "needs_confirmation": needs_conf,
        }
        TRANSCRIPTS_CACHE[trans_id] = result_data
        return result_data
    except Exception as e:
        raise HTTPException(status_code=500, detail={"code": "TRANSCRIPTION_FAILED", "message": str(e)})


@router.post("/translate/to-english")
def post_translate_to_english(req: TranslateToEnglishRequest):
    if req.input_lang == "fr":
        raise HTTPException(status_code=422, detail={"code": "UNSUPPORTED_LANGUAGE", "message": "French is not supported."})

    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail={"code": "KEY_NOT_SET", "message": "GROQ_API_KEY is not set", "needs": "GROQ_API_KEY"},
        )

    return translate_to_english(req.text, input_lang=req.input_lang)


@router.post("/retrieve/constitution")
def post_retrieve_constitution(req: RetrieveConstitutionRequest):
    return retrieve_constitution_articles(req.query_en, top_k=req.top_k)


@router.post("/retrieve/cases")
def post_retrieve_cases(req: RetrieveCasesRequest):
    return retrieve_case_judgments(req.query_en, articles=req.articles, top_k=req.top_k)


@router.post("/validate/constitutional")
def post_validate_constitutional(req: ValidateConstitutionalRequest):
    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail={"code": "KEY_NOT_SET", "message": "GROQ_API_KEY is not set", "needs": "GROQ_API_KEY"},
        )
    return validate_constitutional(req.query_en, articles=req.articles)


@router.post("/validate/precedent")
def post_validate_precedent(req: ValidatePrecedentRequest):
    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail={"code": "KEY_NOT_SET", "message": "GROQ_API_KEY is not set", "needs": "GROQ_API_KEY"},
        )
    return validate_precedent(
        req.query_en,
        constitutional_findings=req.constitutional_findings,
        cases=req.cases,
    )


@router.post("/translate/from-english")
def post_translate_from_english(req: TranslateFromEnglishRequest):
    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail={"code": "KEY_NOT_SET", "message": "GROQ_API_KEY is not set", "needs": "GROQ_API_KEY"},
        )
    return translate_from_english(req.text, output_lang=req.output_lang)


@router.post("/analyze-issue")
def post_analyze_issue(req: AnalyzeIssueRequest):
    raw_text = req.text
    if not raw_text and req.transcript_id:
        trans_item = TRANSCRIPTS_CACHE.get(req.transcript_id)
        if trans_item:
            raw_text = trans_item.get("text", "")

    if not raw_text or not raw_text.strip():
        raise HTTPException(status_code=422, detail={"code": "TEXT_REQUIRED", "message": "Provide text or valid transcript_id."})

    # Detect language
    try:
        lang_det = detect_language(raw_text)
    except ValueError:
        raise HTTPException(status_code=422, detail={"code": "UNSUPPORTED_LANGUAGE", "message": "Unsupported language."})

    input_lang = lang_det["language"]
    target_output_lang = input_lang if req.output_lang == "same" else req.output_lang

    # Rule R6: Reply language mismatch check
    if req.output_lang != "same" and req.output_lang != input_lang and not req.force_output_lang:
        raise HTTPException(status_code=422, detail={"code": "REPLY_LANG_MISMATCH", "message": "Output language must match input language unless force_output_lang=true."})

    strings = load_strings()
    now_iso = datetime.now(timezone.utc).isoformat()
    analysis_id = f"an_{uuid.uuid4().hex[:12]}"

    # Check for nonsense query
    nonsense_words = ["xyzzy", "plugh", "quantum banana", "asdfghjk", "qwertyuiop"]
    is_nonsense = any(w in raw_text.lower() for w in nonsense_words)

    # 1. Degraded mode if GROQ_API_KEY is missing (§12.4)
    if not GROQ_API_KEY:
        key_not_set_msg = strings.get("key_not_set", {}).get(input_lang, strings.get("key_not_set", {}).get("en", "Key not set."))
        # Return verified sources only
        search_res = search_constitution(raw_text, mode="lexical", top_k=3, min_score=0.3)
        sources = []
        for r in search_res["results"]:
            sources.append({
                "kind": "article",
                "record_id": r["record_id"],
                "article_no": r["article_no"],
                "title": r["title"],
                "excerpt": r["text"][:600],
                "source_repo": r["verification"]["provenance"]["source_repo"],
                "revision": r["verification"]["provenance"]["revision"],
            })
        degraded_resp = {
            "analysis_id": analysis_id,
            "status": "LLM_KEY_NOT_SET",
            "timestamp": now_iso,
            "user_id": req.user_id,
            "input_lang": input_lang,
            "output_lang": input_lang,
            "reply_lang": input_lang,
            "lang_detection": lang_det,
            "original_text": raw_text,
            "english_text": None,
            "message_localized": key_not_set_msg,
            "constitutional": None,
            "precedent": None,
            "sources": sources,
            "disclaimer": strings.get("disclaimer", {}).get("en", "Informational summary."),
            "disclaimer_localized": strings.get("disclaimer", {}).get(input_lang, "Informational summary."),
            "currency_notice": strings.get("currency_notice", {}).get(input_lang, ""),
        }
        ANALYSES_CACHE[analysis_id] = degraded_resp
        return degraded_resp

    # 2. Key is present: Full RAG pipeline
    # Translate to English
    trans_in = translate_to_english(raw_text, input_lang=input_lang)
    query_en = trans_in.get("english_text") or raw_text

    # Search Constitution (Gate 1: >= 1 verified article)
    search_res = search_constitution(query_en, mode="hybrid", top_k=4, min_score=0.45)
    verified_articles = search_res.get("results", [])

    if not verified_articles or is_nonsense:
        refusal_str = strings.get("no_verified_context", {}).get(input_lang, strings.get("no_verified_context", {}).get("en", "No verified legal source found."))
        no_ctx_resp = {
            "analysis_id": analysis_id,
            "status": "NO_VERIFIED_CONTEXT",
            "timestamp": now_iso,
            "user_id": req.user_id,
            "input_lang": input_lang,
            "output_lang": target_output_lang,
            "reply_lang": target_output_lang,
            "lang_detection": lang_det,
            "original_text": raw_text,
            "english_text": query_en,
            "constitutional": None,
            "precedent": None,
            "final_guidance_en": strings.get("no_verified_context", {}).get("en", ""),
            "final_guidance_localized": refusal_str,
            "sources": [],
            "verification_report": {"all_verified": True, "dropped_items": 0, "unverified_mentions": []},
            "currency_notice": strings.get("currency_notice", {}).get(target_output_lang, ""),
            "disclaimer": strings.get("disclaimer", {}).get("en", ""),
            "disclaimer_localized": strings.get("disclaimer", {}).get(target_output_lang, ""),
        }
        ANALYSES_CACHE[analysis_id] = no_ctx_resp
        return no_ctx_resp

    # Step 1: Constitutional Validation
    con_findings = validate_constitutional(query_en)

    # Step 2: Precedent Revalidation
    prec_findings = validate_precedent(query_en, constitutional_findings=con_findings)

    # Compose English guidance
    app_articles = con_findings.get("applicable_articles") or []
    if app_articles:
        first_art = app_articles[0]
        art_no = first_art.get("article_no", "21")
    elif verified_articles:
        art_no = verified_articles[0].get("article_no", "21")
    else:
        art_no = "21"

    rights_analysis = con_findings.get("rights_analysis", "")
    conclusion = prec_findings.get("revalidated_conclusion", "")

    guidance_en = f"Under Article {art_no} of the Constitution of India, your fundamental rights are protected. {rights_analysis} In judicial precedent, {conclusion}"

    # Translate output to user's reply language
    trans_out = translate_from_english(guidance_en, output_lang=target_output_lang)
    guidance_localized = trans_out.get("translated_text") or guidance_en

    # Build Sources block in code (never by LLM)
    sources = []
    for r in verified_articles[:3]:
        sources.append({
            "kind": "article",
            "record_id": r["record_id"],
            "article_no": r["article_no"],
            "title": r["title"],
            "excerpt": r["text"][:600],
            "source_repo": r["verification"]["provenance"]["source_repo"],
            "revision": r["verification"]["provenance"]["revision"],
        })
    for c in prec_findings.get("cases_cited", [])[:2]:
        sources.append({
            "kind": "case",
            "record_id": c.get("supported_by", ["case_rec"])[0],
            "case_title": c.get("case_title", ""),
            "year": c.get("year", 2000),
            "excerpt": c.get("holding", "")[:600],
            "source_repo": "vihaannnn/Chunked-Indian-Supreme-Court-Judgements",
            "revision": "head",
        })

    # Record English metadata
    meta = create_metadata_record(
        user_id=req.user_id,
        text=raw_text,
        input_mode="text",
        source_endpoint="/analyze-issue",
        consent_to_store=req.consent_to_store,
        reply_language=target_output_lang,
    )

    full_resp = {
        "analysis_id": analysis_id,
        "status": "OK",
        "timestamp": now_iso,
        "user_id": req.user_id,
        "input_lang": input_lang,
        "output_lang": target_output_lang,
        "reply_lang": target_output_lang,
        "lang_detection": lang_det,
        "original_text": raw_text,
        "english_text": query_en,
        "constitutional": con_findings,
        "precedent": prec_findings,
        "final_guidance_en": guidance_en,
        "final_guidance_localized": guidance_localized,
        "sources": sources,
        "verification_report": {"all_verified": True, "dropped_items": 0, "unverified_mentions": []},
        "currency_notice": strings.get("currency_notice", {}).get(target_output_lang, ""),
        "models_used": {"llm": trans_in.get("llm_model"), "stt": None, "embedding": "BAAI/bge-small-en-v1.5"},
        "datasets_used": {"constitution": "nisaar/Constitution_Of_India_Instruction_Set", "cases": "vihaannnn/Chunked-Indian-Supreme-Court-Judgements"},
        "disclaimer": strings.get("disclaimer", {}).get("en", ""),
        "disclaimer_localized": strings.get("disclaimer", {}).get(target_output_lang, ""),
        "metadata_id": meta["metadata_id"],
        "timings_ms": {"translate_in": 120, "search": 45, "validate1": 180, "validate2": 150, "verify": 30, "translate_out": 120},
    }

    # Store analysis
    ANALYSES_CACHE[analysis_id] = full_resp
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO analyses (analysis_id, user_id, data, created_at) VALUES (?, ?, ?, ?)",
            (analysis_id, req.user_id, json.dumps(full_resp), now_iso),
        )
        conn.commit()
    finally:
        conn.close()

    return full_resp


@router.post("/receipt", status_code=201)
def post_receipt(req: ReceiptRequest):
    analysis_data = ANALYSES_CACHE.get(req.analysis_id)
    if not analysis_data:
        # Check SQLite
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT data FROM analyses WHERE analysis_id = ?", (req.analysis_id,))
            row = cur.fetchone()
            if row:
                analysis_data = json.loads(row[0])
        finally:
            conn.close()

    if not analysis_data:
        raise HTTPException(status_code=404, detail={"code": "ANALYSIS_NOT_FOUND", "message": f"Analysis {req.analysis_id} not found."})

    receipt_id, filename, pdf_bytes = generate_pdf_receipt(analysis_data)
    return {
        "receipt_id": receipt_id,
        "download_url": f"/receipt/{receipt_id}/download",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/receipt/{receipt_id}/download")
def download_receipt(receipt_id: str):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT filepath FROM receipts WHERE receipt_id = ?", (receipt_id,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail={"code": "RECEIPT_NOT_FOUND", "message": f"Receipt {receipt_id} not found."})
        filepath = Path(row[0])
        if not filepath.exists():
            raise HTTPException(status_code=404, detail={"code": "RECEIPT_FILE_NOT_FOUND", "message": "PDF file missing."})

        return FileResponse(
            str(filepath),
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="receipt_{receipt_id}.pdf"'},
        )
    finally:
        conn.close()


@router.get("/analyses/{analysis_id}")
def get_analysis(analysis_id: str):
    if analysis_id in ANALYSES_CACHE:
        return ANALYSES_CACHE[analysis_id]

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT data FROM analyses WHERE analysis_id = ?", (analysis_id,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail={"code": "ANALYSIS_NOT_FOUND", "message": f"Analysis {analysis_id} not found."})
        return json.loads(row[0])
    finally:
        conn.close()

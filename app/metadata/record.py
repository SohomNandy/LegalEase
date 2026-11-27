import hashlib
import json
import uuid
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional

from app.config import METADATA_RETENTION_DAYS
from app.lang.detect import detect_language
from app.metadata.redact import redact_pii
from app.rag.validate import translate_to_english
from app.verify.records import get_connection

TOPIC_CATEGORIES = [
    "property_land",
    "arrest_detention",
    "police_conduct",
    "employment_labour",
    "family_matrimonial",
    "consumer",
    "discrimination_equality",
    "freedom_of_expression",
    "education",
    "domestic_violence",
    "cyber_crime",
    "other",
]


def classify_topic(text_en: str) -> str:
    text_lower = text_en.lower()
    if any(k in text_lower for k in ["land", "property", "seize", "encroach", "occupy", "patta", "ownership"]):
        return "property_land"
    if any(k in text_lower for k in ["arrest", "detain", "detention", "custody", "warrant", "lockup"]):
        return "arrest_detention"
    if any(k in text_lower for k in ["police", "torture", "violence", "corrupt", "bribe", "fir"]):
        return "police_conduct"
    if any(k in text_lower for k in ["job", "salary", "wage", "employer", "terminate", "labour", "employment"]):
        return "employment_labour"
    if any(k in text_lower for k in ["marriage", "divorce", "maintenance", "custody of child", "dowry"]):
        return "family_matrimonial"
    if any(k in text_lower for k in ["discrimination", "caste", "religion", "untouchability", "equality"]):
        return "discrimination_equality"
    if any(k in text_lower for k in ["speech", "expression", "protest", "defamation", "assemble"]):
        return "freedom_of_expression"
    if any(k in text_lower for k in ["school", "college", "admission", "education", "fee"]):
        return "education"
    if any(k in text_lower for k in ["cyber", "hack", "online fraud", "phishing", "scam"]):
        return "cyber_crime"
    return "other"


def create_metadata_record(
    user_id: str,
    text: Optional[str] = None,
    audio_info: Optional[Dict[str, Any]] = None,
    input_mode: str = "text",
    source_endpoint: str = "/analyze-issue",
    consent_to_store: bool = True,
    store_original_text: bool = False,
    reply_language: Optional[str] = None,
    request_id: Optional[str] = None,
) -> Dict[str, Any]:
    if not consent_to_store:
        raise ValueError("CONSENT_REQUIRED")

    if not text and not audio_info:
        raise ValueError("Neither audio nor text provided.")

    raw_text = text or ""
    redacted_input = redact_pii(raw_text)

    # Detect language
    lang_info = detect_language(redacted_input)
    detected_lang = lang_info["language"]
    detected_name = lang_info["script"]

    # Translate to English if needed
    trans_res = translate_to_english(redacted_input, input_lang=detected_lang)
    english_transcript = trans_res.get("english_text") or redacted_input

    # Redact English text again just in case
    english_transcript = redact_pii(english_transcript)

    # English summary (<= 40 words)
    words = english_transcript.split()
    english_summary = " ".join(words[:35]) + ("..." if len(words) > 35 else "")

    topic_cat = classify_topic(english_transcript)
    intent_val = "legal_query"

    now_dt = datetime.now(timezone.utc)
    recorded_at = now_dt.isoformat()
    expires_at = (now_dt + timedelta(days=METADATA_RETENTION_DAYS)).isoformat()
    meta_id = f"md_{uuid.uuid4().hex[:12]}"
    req_id = request_id or f"req_{uuid.uuid4().hex[:8]}"

    entities_en = {"places": [], "dates": [], "amounts": []}
    models_used = {"llm": trans_res.get("llm_model"), "stt": audio_info.get("stt_model") if audio_info else None}
    audio_meta = audio_info or {"duration_s": 0, "stt_model": None}

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO metadata 
            (metadata_id, user_id, recorded_at, input_mode, detected_language, detected_language_name_en, script,
             english_transcript, english_summary, topic_category, intent, entities_en, audio_meta, reply_language,
             models_used, request_id, transcript_original, expires_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                meta_id,
                user_id,
                recorded_at,
                input_mode,
                detected_lang,
                detected_name,
                lang_info["script"],
                english_transcript,
                english_summary,
                topic_cat,
                intent_val,
                json.dumps(entities_en),
                json.dumps(audio_meta),
                reply_language or detected_lang,
                json.dumps(models_used),
                req_id,
                redacted_input if store_original_text else None,
                expires_at,
            ),
        )
        conn.commit()
    finally:
        conn.close()

    return {
        "metadata_id": meta_id,
        "user_id": user_id,
        "recorded_at": recorded_at,
        "input_mode": input_mode,
        "detected_language": detected_lang,
        "detected_language_name_en": detected_name,
        "script": lang_info["script"],
        "english_transcript": english_transcript,
        "english_summary": english_summary,
        "topic_category": topic_cat,
        "intent": intent_val,
        "entities_en": entities_en,
        "audio": audio_meta,
        "reply_language": reply_language or detected_lang,
        "models_used": models_used,
        "request_id": req_id,
        "transcript_original": redacted_input if store_original_text else None,
    }


def get_metadata_by_id(metadata_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM metadata WHERE metadata_id = ?", (metadata_id,))
        row = cur.fetchone()
        if not row:
            return None
        d = dict(row)
        d["entities_en"] = json.loads(d["entities_en"]) if d.get("entities_en") else {}
        d["audio"] = json.loads(d["audio_meta"]) if d.get("audio_meta") else {}
        d["models_used"] = json.loads(d["models_used"]) if d.get("models_used") else {}
        return d
    finally:
        conn.close()


def list_user_metadata(
    user_id: str,
    limit: int = 20,
    language: Optional[str] = None,
    topic_category: Optional[str] = None,
) -> List[Dict[str, Any]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        query = "SELECT * FROM metadata WHERE user_id = ?"
        params: List[Any] = [user_id]
        if language:
            query += " AND detected_language = ?"
            params.append(language)
        if topic_category:
            query += " AND topic_category = ?"
            params.append(topic_category)
        query += " ORDER BY recorded_at DESC LIMIT ?"
        params.append(limit)

        cur.execute(query, tuple(params))
        rows = cur.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            d["entities_en"] = json.loads(d["entities_en"]) if d.get("entities_en") else {}
            d["audio"] = json.loads(d["audio_meta"]) if d.get("audio_meta") else {}
            d["models_used"] = json.loads(d["models_used"]) if d.get("models_used") else {}
            results.append(d)
        return results
    finally:
        conn.close()

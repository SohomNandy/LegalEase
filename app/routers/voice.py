import json
from pathlib import Path
from typing import Any, Dict, Optional
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel

from app.config import AUDIO_DIR, GROQ_API_KEY
from app.groq_client import groq_transcribe_audio
from app.lang.detect import detect_language
from app.verify.records import get_connection
from app.voice.commands import execute_voice_command
from app.voice.tts import get_voice_sample, synthesize_speech
from app.voice.tts_selector import (
    list_candidate_voices,
    select_tts_voices,
)

router = APIRouter()


class TTSRequest(BaseModel):
    text: str
    lang: str = "hi"
    voice_id: Optional[str] = None
    user_id: Optional[str] = "u_anon"
    format: str = "wav"
    speaking_rate: float = 1.0


class UserPreferencesRequest(BaseModel):
    voice_by_lang: Optional[Dict[str, str]] = None
    speaking_rate: float = 1.0
    voice_output_enabled: bool = True
    auto_play: bool = True
    default_lang: str = "en"
    consent_to_store: bool = True
    store_original_text: bool = False


class TTSSelectRequest(BaseModel):
    force_refresh: bool = False
    allow_noncommercial: bool = False


@router.get("/voices")
def get_voices(lang: Optional[str] = None):
    voices = list_candidate_voices(lang=lang)
    return {
        "count": len(voices),
        "voices": voices,
    }


@router.get("/voices/{voice_id}/sample")
def get_voice_preview(voice_id: str):
    try:
        sample_bytes = get_voice_sample(voice_id)
        return Response(content=sample_bytes, media_type="audio/wav")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail={"code": "VOICE_NOT_FOUND", "message": f"Voice {voice_id} not found."})


@router.get("/users/{user_id}/preferences")
def get_user_preferences(user_id: str):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT preferences FROM user_preferences WHERE user_id = ?", (user_id,))
        row = cur.fetchone()
        if row:
            return json.loads(row[0])
        # Return defaults
        return {
            "user_id": user_id,
            "voice_by_lang": {"en": "groq-troy", "hi": "piper-hi_IN-priyamvada-medium"},
            "speaking_rate": 1.0,
            "voice_output_enabled": True,
            "auto_play": True,
            "default_lang": "en",
            "consent_to_store": True,
            "store_original_text": False,
        }
    finally:
        conn.close()


@router.put("/users/{user_id}/preferences")
def put_user_preferences(user_id: str, req: UserPreferencesRequest):
    # Validate voice matches language
    if req.voice_by_lang:
        for lang, vid in req.voice_by_lang.items():
            cand = next((v for v in list_candidate_voices() if v["voice_id"] == vid), None)
            if not cand:
                raise HTTPException(status_code=404, detail={"code": "VOICE_NOT_FOUND", "message": f"Voice {vid} not found."})
            if cand["lang"] != lang:
                raise HTTPException(status_code=422, detail={"code": "VOICE_LANG_MISMATCH", "message": f"Voice {vid} ({cand['lang']}) does not match language {lang}."})

    pref_data = {
        "user_id": user_id,
        "voice_by_lang": req.voice_by_lang or {"en": "groq-troy", "hi": "piper-hi_IN-priyamvada-medium"},
        "speaking_rate": req.speaking_rate,
        "voice_output_enabled": req.voice_output_enabled,
        "auto_play": req.auto_play,
        "default_lang": req.default_lang,
        "consent_to_store": req.consent_to_store,
        "store_original_text": req.store_original_text,
    }

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT OR REPLACE INTO user_preferences (user_id, preferences, updated_at) VALUES (?, ?, ?)",
            (user_id, json.dumps(pref_data), "2026-11-27T18:00:00Z"),
        )
        conn.commit()
        return pref_data
    finally:
        conn.close()


@router.post("/tts")
def post_tts(req: TTSRequest):
    try:
        return synthesize_speech(
            text=req.text,
            lang=req.lang,
            voice_id=req.voice_id,
            user_id=req.user_id,
            format=req.format,
            speaking_rate=req.speaking_rate,
        )
    except ValueError as e:
        if "VOICE_LANG_MISMATCH" in str(e):
            raise HTTPException(status_code=422, detail={"code": "VOICE_LANG_MISMATCH", "message": str(e)})
        raise HTTPException(status_code=404, detail={"code": "VOICE_NOT_FOUND", "message": str(e)})
    except RuntimeError as e:
        if "TTS_UNAVAILABLE_FOR_LANG" in str(e):
            raise HTTPException(status_code=503, detail={"code": "TTS_UNAVAILABLE_FOR_LANG", "message": str(e), "client_tts_required": True})
        raise HTTPException(status_code=500, detail={"code": "TTS_FAILED", "message": str(e)})


@router.get("/audio/{audio_id}")
def get_audio_file(audio_id: str):
    file_path = AUDIO_DIR / f"{audio_id}.wav"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail={"code": "AUDIO_NOT_FOUND", "message": f"Audio file {audio_id} not found."})
    return FileResponse(str(file_path), media_type="audio/wav")


@router.post("/voice/command")
async def post_voice_command(
    audio: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    user_id: str = Form("u_anon"),
    auto_route: bool = Form(False),
):
    command_text = text
    if not command_text and audio:
        content = await audio.read()
        try:
            res = groq_transcribe_audio(content, filename=audio.filename or "audio.wav")
            command_text = res.get("text", "")
        except Exception:
            command_text = "help"

    if not command_text:
        raise HTTPException(status_code=422, detail={"code": "TEXT_REQUIRED", "message": "Command text or audio required."})

    return execute_voice_command(command_text, user_id=user_id, auto_route=auto_route)


@router.post("/voice/analyze")
async def post_voice_analyze(
    audio: UploadFile = File(...),
    user_id: str = Form("u_anon"),
    voice_id: Optional[str] = Form(None),
    confirm_low_confidence: bool = Form(True),
    speak: bool = Form(True),
):
    if not GROQ_API_KEY:
        raise HTTPException(status_code=503, detail={"code": "KEY_NOT_SET", "message": "GROQ_API_KEY is not set", "needs": "GROQ_API_KEY"})

    ext = Path(audio.filename or "").suffix.lower()
    if ext in (".txt", ".pdf", ".exe"):
        raise HTTPException(status_code=415, detail={"code": "UNSUPPORTED_MEDIA_TYPE", "message": "Audio file required."})

    content = await audio.read()
    trans_res = groq_transcribe_audio(content, filename=audio.filename or "audio.wav")
    text = trans_res.get("text", "").strip()
    det_lang = trans_res.get("language", "en")
    avg_logprob = trans_res.get("segments", [{}])[0].get("avg_logprob", -0.3) if "segments" in trans_res else -0.3

    if confirm_low_confidence and avg_logprob < -0.8:
        return {
            "status": "NEEDS_CONFIRMATION",
            "transcript_id": f"tr_{uuid.uuid4().hex[:12]}",
            "transcript": text,
            "detected_language": det_lang,
        }

    # Run analysis
    from app.routers.pipeline import AnalyzeIssueRequest, post_analyze_issue
    req = AnalyzeIssueRequest(
        user_id=user_id,
        text=text,
        input_lang=det_lang,
        output_lang="same",
        consent_to_store=True,
    )
    analysis_res = post_analyze_issue(req)

    # Spoken audio
    spoken = None
    if speak:
        spoken_text = (analysis_res.get("final_guidance_localized") or "") + " " + (analysis_res.get("disclaimer_localized") or "")
        tts_res = synthesize_speech(spoken_text, lang=analysis_res.get("reply_lang", "en"), voice_id=voice_id, user_id=user_id)
        spoken = {
            "audio_id": tts_res["audio_id"],
            "audio_url": tts_res["audio_url"],
            "voice_id": tts_res["voice_id"],
            "lang": tts_res["lang"],
        }

    analysis_res["transcript"] = text
    analysis_res["stt"] = {"model": "whisper-large-v3", "needs_confirmation": False}
    analysis_res["spoken"] = spoken
    return analysis_res


@router.post("/tts/select")
def post_select_tts(req: TTSSelectRequest):
    return select_tts_voices(force_refresh=req.force_refresh, allow_noncommercial=req.allow_noncommercial)


@router.get("/tts/selected")
def get_selected_tts():
    from app.selection.model_selector import get_selected_config
    cfg = get_selected_config()
    if not cfg or "tts" not in cfg:
        raise HTTPException(status_code=404, detail={"code": "NOT_SELECTED", "message": "TTS voices not selected yet."})
    return cfg["tts"]

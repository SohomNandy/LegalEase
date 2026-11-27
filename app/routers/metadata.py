from typing import Any, Dict, List, Optional
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from pydantic import BaseModel

from app.groq_client import groq_transcribe_audio
from app.metadata.record import (
    create_metadata_record,
    get_metadata_by_id,
    list_user_metadata,
)
from app.verify.records import delete_user_all_data

router = APIRouter()


@router.post("/metadata/record", status_code=201)
async def post_record_metadata(
    user_id: str = Form(...),
    text: Optional[str] = Form(None),
    audio: Optional[UploadFile] = File(None),
    source_endpoint: str = Form("/metadata/record"),
    consent_to_store: bool = Form(True),
):
    if not consent_to_store:
        raise HTTPException(status_code=422, detail={"code": "CONSENT_REQUIRED", "message": "User consent is required to store metadata under DPDP Act."})

    audio_info = None
    input_text = text

    if audio:
        content = await audio.read()
        try:
            trans = groq_transcribe_audio(content, filename=audio.filename or "audio.wav")
            input_text = trans.get("text", "")
            audio_info = {
                "duration_s": trans.get("duration", 0),
                "stt_model": "whisper-large-v3",
            }
        except Exception:
            audio_info = {"duration_s": 0, "stt_model": "whisper-large-v3"}

    if not input_text and not audio:
        raise HTTPException(status_code=422, detail={"code": "INPUT_REQUIRED", "message": "Neither text nor audio was provided."})

    try:
        return create_metadata_record(
            user_id=user_id,
            text=input_text,
            audio_info=audio_info,
            input_mode="voice" if audio else "text",
            source_endpoint=source_endpoint,
            consent_to_store=consent_to_store,
        )
    except ValueError as e:
        if "CONSENT_REQUIRED" in str(e):
            raise HTTPException(status_code=422, detail={"code": "CONSENT_REQUIRED", "message": "Consent is required."})
        raise HTTPException(status_code=422, detail={"code": "METADATA_ERROR", "message": str(e)})


@router.get("/metadata/{metadata_id}")
def get_one_metadata(metadata_id: str):
    rec = get_metadata_by_id(metadata_id)
    if not rec:
        raise HTTPException(status_code=404, detail={"code": "METADATA_NOT_FOUND", "message": f"Metadata record {metadata_id} not found."})
    return rec


@router.get("/metadata")
def get_user_metadata_list(
    user_id: Optional[str] = Query(None),
    limit: int = Query(20),
    language: Optional[str] = Query(None),
    topic_category: Optional[str] = Query(None),
):
    if not user_id:
        raise HTTPException(status_code=422, detail={"code": "USER_ID_REQUIRED", "message": "user_id query parameter is required."})

    records = list_user_metadata(
        user_id=user_id,
        limit=limit,
        language=language,
        topic_category=topic_category,
    )
    return {
        "count": len(records),
        "records": records,
    }


@router.delete("/users/{user_id}/data")
def delete_user_data(user_id: str):
    deleted_counts = delete_user_all_data(user_id)
    return {
        "deleted": deleted_counts,
    }

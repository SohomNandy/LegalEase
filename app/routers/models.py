from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import GROQ_API_KEY
from app.groq_client import list_groq_models
from app.selection.model_selector import (
    BLUEPRINT_LLMS,
    BLUEPRINT_STT,
    get_selected_config,
    select_models,
)

router = APIRouter()


class ModelSelectRequest(BaseModel):
    force_refresh: bool = False
    allow_out_of_list: bool = False
    benchmark_size: str = "small"


@router.get("/models/available")
def get_available_models():
    if not GROQ_API_KEY:
        raise HTTPException(status_code=503, detail={"code": "KEY_NOT_SET", "message": "GROQ_API_KEY is not set", "needs": "GROQ_API_KEY"})

    try:
        live_data = list_groq_models()
        live_ids = {m["id"] for m in live_data}
    except Exception as e:
        raise HTTPException(status_code=502, detail={"code": "GROQ_UNREACHABLE", "message": str(e)})

    eligible = []
    ineligible = []

    for m in BLUEPRINT_LLMS:
        if m in live_ids:
            eligible.append({"model_id": m, "role": "llm"})
        else:
            ineligible.append({"model_id": m, "reason": "not in live /models (deprecated or retired)"})

    for m in BLUEPRINT_STT:
        if m in live_ids:
            eligible.append({"model_id": m, "role": "stt"})
        else:
            ineligible.append({"model_id": m, "reason": "not in live /models"})

    return {
        "source": "https://api.groq.com/openai/v1/models",
        "eligible": eligible,
        "ineligible_candidates": ineligible,
    }


@router.post("/models/select")
def post_select_models(req: ModelSelectRequest):
    if not GROQ_API_KEY:
        raise HTTPException(status_code=503, detail={"code": "KEY_NOT_SET", "message": "GROQ_API_KEY is not set", "needs": "GROQ_API_KEY"})

    try:
        res = select_models(
            force_refresh=req.force_refresh,
            allow_out_of_list=req.allow_out_of_list,
            benchmark_size=req.benchmark_size,
        )
        return res
    except Exception as e:
        err_str = str(e)
        if "NO_ELIGIBLE_LLM" in err_str:
            raise HTTPException(status_code=409, detail={"code": "NO_ELIGIBLE_LLM", "message": err_str})
        raise HTTPException(status_code=502, detail={"code": "MODEL_SELECTION_FAILED", "message": err_str})


@router.get("/models/selected")
def get_selected_models():
    cfg = get_selected_config()
    if not cfg or "models" not in cfg:
        raise HTTPException(status_code=404, detail={"code": "NOT_SELECTED", "message": "Models not selected yet. Run POST /models/select first."})
    return cfg["models"]

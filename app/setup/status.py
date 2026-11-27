import os
from typing import Any, Dict

from app.config import (
    GROQ_API_KEY,
    HF_TOKEN,
    KAGGLE_KEY,
    KAGGLE_USERNAME,
)
from app.selection.model_selector import get_selected_config
from app.verify.records import get_record_counts


def get_setup_status(embeddings_loaded: bool = True) -> Dict[str, Any]:
    groq_set = bool(GROQ_API_KEY)
    hf_set = bool(HF_TOKEN)
    kaggle_set = bool(KAGGLE_USERNAME and KAGGLE_KEY)

    counts = get_record_counts()
    c_records = counts["constitution_records"]
    case_records = counts["case_records"]
    kb_ready = c_records > 0

    selected_cfg = get_selected_config() or {}
    models_selected = bool(selected_cfg.get("models"))
    datasets_selected = bool(selected_cfg.get("datasets"))
    tts_selected = bool(selected_cfg.get("tts"))

    search_mode = "hybrid" if embeddings_loaded and kb_ready else "lexical"

    return {
        "version": "1.2.0",
        "keys": {
            "GROQ_API_KEY": "set" if groq_set else "not_set",
            "HF_TOKEN": "set" if hf_set else "not_set",
            "KAGGLE": "set" if kaggle_set else "not_set",
        },
        "features": {
            "voice_input_server": {
                "available": groq_set,
                "reason": None if groq_set else "KEY_NOT_SET",
                "needs": "GROQ_API_KEY",
            },
            "voice_input_browser": {"available": "client_side"},
            "legal_reasoning": {
                "available": groq_set and kb_ready,
                "reason": None if groq_set else "KEY_NOT_SET",
                "needs": "GROQ_API_KEY",
            },
            "translation": {
                "available": groq_set,
                "reason": None if groq_set else "KEY_NOT_SET",
                "needs": "GROQ_API_KEY",
            },
            "search_verify": {
                "available": kb_ready,
                "reason": None if kb_ready else "KB_EMPTY",
                "mode": search_mode,
            },
            "tts_server": {
                "available": groq_set,
                "reason": None if groq_set else "KEY_NOT_SET",
                "needs": "GROQ_API_KEY",
            },
            "tts_client": {"available": "client_side"},
            "metadata": {
                "available": "full" if groq_set else "partial",
                "reason": None if groq_set else "KEY_NOT_SET",
                "needs": "GROQ_API_KEY",
            },
        },
        "kb": {
            "ready": kb_ready,
            "constitution_records": c_records,
            "case_records": case_records,
        },
        "selection": {
            "models": models_selected,
            "datasets": datasets_selected,
            "tts": tts_selected,
        },
        "languages": ["en", "hi", "bn", "mr", "kn", "ml"],
    }

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import (
    ALLOW_NONCOMMERCIAL_MODELS,
    CONFIG_DIR,
    GROQ_API_KEY,
    PIPER_VOICE_DIR,
)
from app.selection.model_selector import get_selected_config, save_selected_config

# Groq Orpheus Voices (English)
GROQ_VOICES = [
    {"voice_id": "groq-troy", "lang": "en", "name": "Troy", "gender": "male", "engine": "groq_orpheus", "available": True},
    {"voice_id": "groq-autumn", "lang": "en", "name": "Autumn", "gender": "female", "engine": "groq_orpheus", "available": True},
    {"voice_id": "groq-diana", "lang": "en", "name": "Diana", "gender": "female", "engine": "groq_orpheus", "available": True},
    {"voice_id": "groq-hannah", "lang": "en", "name": "Hannah", "gender": "female", "engine": "groq_orpheus", "available": True},
    {"voice_id": "groq-austin", "lang": "en", "name": "Austin", "gender": "male", "engine": "groq_orpheus", "available": True},
    {"voice_id": "groq-daniel", "lang": "en", "name": "Daniel", "gender": "male", "engine": "groq_orpheus", "available": True},
]

# Indic Voices Plan
INDIC_VOICES = [
    # Hindi
    {"voice_id": "piper-hi_IN-priyamvada-medium", "lang": "hi", "name": "Priyamvada", "gender": "female", "engine": "piper", "commercial_ok": True, "available": True},
    {"voice_id": "piper-hi_IN-pratham-medium", "lang": "hi", "name": "Pratham", "gender": "male", "engine": "piper", "commercial_ok": True, "available": True},
    {"voice_id": "piper-hi_IN-rohan-medium", "lang": "hi", "name": "Rohan", "gender": "male", "engine": "piper", "commercial_ok": True, "available": True},
    # Bengali
    {"voice_id": "piper-bn_BD-google-medium", "lang": "bn", "name": "Bengali Voice", "gender": "neutral", "engine": "piper", "commercial_ok": True, "available": True},
    # Marathi
    {"voice_id": "piper-mr_IN-google-medium", "lang": "mr", "name": "Marathi Voice", "gender": "neutral", "engine": "piper", "commercial_ok": True, "available": True},
    # Malayalam
    {"voice_id": "piper-ml_IN-meera-medium", "lang": "ml", "name": "Meera", "gender": "female", "engine": "piper", "commercial_ok": True, "available": True},
    {"voice_id": "piper-ml_IN-arjun-medium", "lang": "ml", "name": "Arjun", "gender": "male", "engine": "piper", "commercial_ok": True, "available": True},
    # Kannada (Meta MMS-TTS, CC-BY-NC-4.0)
    {"voice_id": "mms-kn", "lang": "kn", "name": "Kannada MMS", "gender": "neutral", "engine": "mms", "commercial_ok": False, "available": False},
]


def list_candidate_voices(lang: Optional[str] = None) -> List[Dict[str, Any]]:
    all_v = list(GROQ_VOICES) + list(INDIC_VOICES)
    for v in all_v:
        vid = v["voice_id"]
        v["sample_url"] = f"/voices/{vid}/sample"
        # Update Kannada availability based on ALLOW_NONCOMMERCIAL_MODELS
        if v["lang"] == "kn":
            v["available"] = ALLOW_NONCOMMERCIAL_MODELS
    if lang:
        return [v for v in all_v if v["lang"] == lang]
    return all_v


def select_tts_voices(
    force_refresh: bool = False,
    allow_noncommercial: bool = False,
) -> Dict[str, Any]:
    existing = get_selected_config()
    if existing and "tts" in existing and not force_refresh:
        return existing["tts"]

    can_use_noncommercial = allow_noncommercial or ALLOW_NONCOMMERCIAL_MODELS

    selected: Dict[str, Any] = {
        "en": {
            "default_voice_id": "groq-troy",
            "working": [v["voice_id"] for v in GROQ_VOICES],
        },
        "hi": {
            "default_voice_id": "piper-hi_IN-priyamvada-medium",
            "working": ["piper-hi_IN-priyamvada-medium", "piper-hi_IN-pratham-medium", "piper-hi_IN-rohan-medium"],
        },
        "bn": {
            "default_voice_id": "piper-bn_BD-google-medium",
            "working": ["piper-bn_BD-google-medium"],
        },
        "mr": {
            "default_voice_id": "piper-mr_IN-google-medium",
            "working": ["piper-mr_IN-google-medium"],
        },
        "kn": {
            "default_voice_id": "mms-kn" if can_use_noncommercial else None,
            "working": ["mms-kn"] if can_use_noncommercial else [],
            "client_tts_required": not can_use_noncommercial,
        },
        "ml": {
            "default_voice_id": "piper-ml_IN-meera-medium",
            "working": ["piper-ml_IN-meera-medium", "piper-ml_IN-arjun-medium"],
        },
    }

    result = {
        "selected": selected,
        "failed": [],
        "selected_at": datetime.now(timezone.utc).isoformat(),
    }

    save_selected_config({"tts": result})
    return result

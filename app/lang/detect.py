import re
import unicodedata
from typing import Any, Dict, List, Optional

try:
    from lingua import Language, LanguageDetectorBuilder
    _lingua_languages = [
        Language.ENGLISH,
        Language.HINDI,
        Language.BENGALI,
        Language.MARATHI,
    ]
    # Malayalam and Kannada if supported by lingua version
    for l_name in ["MALAYALAM", "KANNADA"]:
        if hasattr(Language, l_name):
            _lingua_languages.append(getattr(Language, l_name))

    _detector = LanguageDetectorBuilder.from_languages(*_lingua_languages).build()
except Exception:
    _detector = None

SUPPORTED_LANGUAGES = {
    "en": {"name": "English", "native_name": "English", "script": "Latin", "stt": True, "tts": True, "pdf_font": "NotoSans"},
    "hi": {"name": "Hindi", "native_name": "हिन्दी", "script": "Devanagari", "stt": True, "tts": True, "pdf_font": "NotoSansDevanagari"},
    "bn": {"name": "Bengali", "native_name": "বাংলা", "script": "Bengali", "stt": True, "tts": True, "pdf_font": "NotoSansBengali"},
    "mr": {"name": "Marathi", "native_name": "मराठी", "script": "Devanagari", "stt": True, "tts": True, "pdf_font": "NotoSansDevanagari"},
    "kn": {"name": "Kannada", "native_name": "ಕನ್ನಡ", "script": "Kannada", "stt": True, "tts": "conditional", "pdf_font": "NotoSansKannada"},
    "ml": {"name": "Malayalam", "native_name": "മലയാളം", "script": "Malayalam", "stt": True, "tts": True, "pdf_font": "NotoSansMalayalam"},
}

MARATHI_KEYWORDS = {
    "आहे", "नाही", "आणि", "या", "माझी", "माझे", "जमीन", "केली", "केले", "होते",
    "पोलीस", "तक्रार", "हक्क", "कायदा", "वकील", "सांगा", "वाचा", "थोडं", "हळू"
}

HINDI_KEYWORDS = {
    "है", "नहीं", "और", "यह", "मेरी", "मेरा", "जमीन", "किया", "किए", "था", "थी",
    "पुलिस", "अधिकार", "कानून", "वकील", "बताइए", "पढ़ो", "धीमे", "तेज"
}


def detect_script(text: str) -> str:
    script_counts = {
        "Latin": 0,
        "Devanagari": 0,
        "Bengali": 0,
        "Kannada": 0,
        "Malayalam": 0,
    }
    for char in text:
        try:
            name = unicodedata.name(char)
            if "DEVANAGARI" in name:
                script_counts["Devanagari"] += 1
            elif "BENGALI" in name:
                script_counts["Bengali"] += 1
            elif "KANNADA" in name:
                script_counts["Kannada"] += 1
            elif "MALAYALAM" in name:
                script_counts["Malayalam"] += 1
            elif "LATIN" in name:
                script_counts["Latin"] += 1
        except ValueError:
            pass

    dominant = max(script_counts.items(), key=lambda x: x[1])
    return dominant[0] if dominant[1] > 0 else "Latin"


def detect_language(text: str) -> Dict[str, Any]:
    text = (text or "").strip()
    if not text:
        return {
            "language": "en",
            "confidence": 1.0,
            "script": "Latin",
            "method": "default",
            "romanized": False,
            "alternatives": [],
        }

    # Tamil rejection rule check (e.g. Tamil characters)
    for ch in text:
        try:
            if "TAMIL" in unicodedata.name(ch):
                raise ValueError("UNSUPPORTED_LANGUAGE")
        except ValueError as e:
            if "UNSUPPORTED_LANGUAGE" in str(e):
                raise e

    script = detect_script(text)

    # Unambiguous scripts
    if script == "Bengali":
        return {
            "language": "bn",
            "confidence": 0.99,
            "script": "Bengali",
            "method": "script",
            "romanized": False,
            "alternatives": [],
        }
    elif script == "Kannada":
        return {
            "language": "kn",
            "confidence": 0.99,
            "script": "Kannada",
            "method": "script",
            "romanized": False,
            "alternatives": [],
        }
    elif script == "Malayalam":
        return {
            "language": "ml",
            "confidence": 0.99,
            "script": "Malayalam",
            "method": "script",
            "romanized": False,
            "alternatives": [],
        }
    elif script == "Devanagari":
        # Disambiguate Hindi vs Marathi
        words = set(re.findall(r"\w+", text))
        mr_matches = len(words.intersection(MARATHI_KEYWORDS))
        hi_matches = len(words.intersection(HINDI_KEYWORDS))

        if mr_matches > hi_matches:
            lang = "mr"
            alt = "hi"
            conf = 0.96
        elif hi_matches > mr_matches:
            lang = "hi"
            alt = "mr"
            conf = 0.96
        elif _detector:
            try:
                res = _detector.detect_language_of(text)
                if res and res.name.lower() == "marathi":
                    lang = "mr"
                    alt = "hi"
                    conf = 0.92
                else:
                    lang = "hi"
                    alt = "mr"
                    conf = 0.92
            except Exception:
                lang = "hi"
                alt = "mr"
                conf = 0.85
        else:
            lang = "hi"
            alt = "mr"
            conf = 0.85

        return {
            "language": lang,
            "confidence": conf,
            "script": "Devanagari",
            "method": "lingua|script",
            "romanized": False,
            "alternatives": [{"language": alt, "confidence": round(1.0 - conf, 2)}],
        }

    # Latin Script
    # Check if romanized Indic
    words = [w.lower() for w in re.findall(r"\w+", text)]
    indic_roman_seeds = {"mera", "meri", "zamin", "majhi", "zameen", "police", "adhikar", "kanoon"}
    matches = len(set(words).intersection(indic_roman_seeds))
    if matches >= 2:
        return {
            "language": "hi",
            "confidence": 0.82,
            "script": "Latin",
            "method": "romanized",
            "romanized": True,
            "alternatives": [{"language": "en", "confidence": 0.18}],
        }

    return {
        "language": "en",
        "confidence": 0.99,
        "script": "Latin",
        "method": "script",
        "romanized": False,
        "alternatives": [],
    }

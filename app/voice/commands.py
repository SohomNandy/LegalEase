import json
from pathlib import Path
from typing import Any, Dict, Optional

from app.config import CONFIG_DIR
from app.groq_client import GROQ_API_KEY, groq_chat_completion
from app.lang.detect import detect_language
from app.metadata.record import create_metadata_record
from app.voice.tts import synthesize_speech

COMMANDS_JSON_PATH = Path(__file__).parent / "commands.json"
STRINGS_JSON_PATH = Path(__file__).parent.parent / "i18n" / "strings.json"

CLOSED_INTENTS = [
    "READ_AGAIN",
    "STOP",
    "SLOWER",
    "FASTER",
    "CHANGE_VOICE",
    "GENERATE_RECEIPT",
    "NEW_QUESTION",
    "HELP",
    "LEGAL_QUERY",
    "UNKNOWN",
]


def load_command_lexicon() -> Dict[str, Any]:
    if COMMANDS_JSON_PATH.exists():
        try:
            return json.loads(COMMANDS_JSON_PATH.read_text(encoding="utf-8")).get("intents", {})
        except Exception:
            return {}
    return {}


def load_i18n_strings() -> Dict[str, Any]:
    if STRINGS_JSON_PATH.exists():
        try:
            return json.loads(STRINGS_JSON_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def classify_voice_intent(text: str, detected_lang: str = "en") -> str:
    norm_text = text.strip().lower()
    lexicon = load_command_lexicon()

    # 1. Exact / keyword match
    for intent, lang_keywords in lexicon.items():
        kw_list = lang_keywords.get(detected_lang, []) + lang_keywords.get("en", [])
        for kw in kw_list:
            if kw in norm_text:
                return intent

    # Check if clearly a legal question
    legal_seeds = [
        "land", "police", "arrest", "court", "lawyer", "case", "article",
        "जमीन", "पुलिस", "गिरफ्तार", "अधिकार", "कायदा", "जमीन", "জমি", "গ্রেপ্তার",
    ]
    if any(s in norm_text for s in legal_seeds):
        return "LEGAL_QUERY"

    # 2. LLM classification if GROQ_API_KEY is available
    if GROQ_API_KEY:
        try:
            prompt = (
                f"Classify the following user utterance into one of these intents: "
                f"READ_AGAIN, STOP, SLOWER, FASTER, CHANGE_VOICE, GENERATE_RECEIPT, NEW_QUESTION, HELP, LEGAL_QUERY, UNKNOWN.\n\n"
                f"Utterance: {text}\n\n"
                f"Output ONLY the intent name."
            )
            res = groq_chat_completion(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=20,
            ).strip().upper()
            if res in CLOSED_INTENTS:
                return res
        except Exception:
            pass

    return "UNKNOWN"


def execute_voice_command(
    text: str,
    user_id: str,
    auto_route: bool = False,
) -> Dict[str, Any]:
    lang_res = detect_language(text)
    detected_lang = lang_res["language"]

    intent = classify_voice_intent(text, detected_lang=detected_lang)
    action_result = {}
    slots = {}

    if intent == "SLOWER":
        action_result["speaking_rate"] = 0.9
    elif intent == "FASTER":
        action_result["speaking_rate"] = 1.1
    elif intent == "STOP":
        action_result["playback"] = "stopped"
    elif intent == "READ_AGAIN":
        action_result["action"] = "replay"
    elif intent == "GENERATE_RECEIPT":
        action_result["action"] = "generate_receipt"

    # Load acknowledgement string
    i18n = load_i18n_strings()
    voice_acks = i18n.get("voice_ack", {}).get(intent, {})
    ack_text = voice_acks.get(detected_lang, voice_acks.get("en", "Command acknowledged."))

    # Generate acknowledgement audio
    tts_res = synthesize_speech(ack_text, lang=detected_lang, user_id=user_id)
    audio_url = tts_res.get("audio_url")

    # Record metadata
    meta = create_metadata_record(
        user_id=user_id,
        text=text,
        input_mode="voice_command",
        source_endpoint="/voice/command",
        consent_to_store=True,
        reply_language=detected_lang,
    )

    return {
        "transcript": text,
        "detected_language": detected_lang,
        "intent": intent,
        "slots": slots,
        "action_result": action_result,
        "spoken_ack_text": ack_text,
        "spoken_ack_audio_url": audio_url,
        "metadata_id": meta["metadata_id"],
    }

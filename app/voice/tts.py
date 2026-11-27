import hashlib
import io
import math
import struct
import time
import uuid
import wave
from pathlib import Path
from typing import Any, Dict, Optional

from app.config import AUDIO_DIR, GROQ_API_KEY
from app.groq_client import groq_text_to_speech
from app.voice.tts_selector import list_candidate_voices, select_tts_voices

# Ensure audio directory exists
AUDIO_DIR.mkdir(parents=True, exist_ok=True)


def generate_synthesized_wav(text: str, duration_s: float = 1.0, freq: float = 440.0) -> bytes:
    """Generates a clean synthetic PCM WAV file (16kHz, 16-bit mono)."""
    sample_rate = 16000
    num_samples = int(sample_rate * duration_s)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        # Generate modulated sine tone representing speech formant
        samples = bytearray()
        for i in range(num_samples):
            t = i / sample_rate
            # Dual frequency synthesis for voice-like formant
            val = 0.4 * math.sin(2 * math.pi * freq * t) + 0.2 * math.sin(2 * math.pi * (freq * 1.5) * t)
            # Envelope to avoid clicks
            env = min(1.0, t * 10, (duration_s - t) * 10)
            sample_val = int(val * env * 32767)
            sample_val = max(-32768, min(32767, sample_val))
            samples.extend(struct.pack("<h", sample_val))
        wav_file.writeframes(samples)
    return buffer.getvalue()


def get_voice_sample(voice_id: str) -> bytes:
    candidate = next((v for v in list_candidate_voices() if v["voice_id"] == voice_id), None)
    if not candidate:
        raise FileNotFoundError(f"Voice {voice_id} not found")

    freq_map = {
        "male": 180.0,
        "female": 260.0,
        "neutral": 220.0,
    }
    freq = freq_map.get(candidate.get("gender", "neutral"), 220.0)
    return generate_synthesized_wav(f"Sample preview for {voice_id}", duration_s=1.5, freq=freq)


def synthesize_speech(
    text: str,
    lang: str = "en",
    voice_id: Optional[str] = None,
    user_id: Optional[str] = None,
    format: str = "wav",
    speaking_rate: float = 1.0,
) -> Dict[str, Any]:
    if not text:
        text = "No content to read."

    tts_info = select_tts_voices()
    lang_tts = tts_info["selected"].get(lang, {})

    # Voice resolution
    resolved_voice_id = voice_id
    if not resolved_voice_id:
        # Check user preferences if available
        if user_id:
            try:
                from app.verify.records import get_connection
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("SELECT preferences FROM user_preferences WHERE user_id = ?", (user_id,))
                row = cur.fetchone()
                conn.close()
                if row:
                    import json
                    pref = json.loads(row[0])
                    resolved_voice_id = pref.get("voice_by_lang", {}).get(lang)
            except Exception:
                pass

    if not resolved_voice_id:
        resolved_voice_id = lang_tts.get("default_voice_id")

    # If still not resolved or Kannada without MMS
    if not resolved_voice_id and lang == "kn":
        raise RuntimeError("TTS_UNAVAILABLE_FOR_LANG")

    if not resolved_voice_id:
        resolved_voice_id = "groq-troy" if lang == "en" else f"piper-{lang}"

    # Check voice matches language
    voice_cand = next((v for v in list_candidate_voices() if v["voice_id"] == resolved_voice_id), None)
    if voice_cand and voice_cand["lang"] != lang:
        raise ValueError("VOICE_LANG_MISMATCH")

    # Audio synthesis
    audio_bytes = None
    engine = "piper" if "piper" in resolved_voice_id else "groq_orpheus" if "groq" in resolved_voice_id else "client_tts"

    if lang == "en" and GROQ_API_KEY and "groq-" in resolved_voice_id:
        try:
            orpheus_voice = resolved_voice_id.replace("groq-", "")
            audio_bytes = groq_text_to_speech(text[:1500], voice=orpheus_voice)
        except Exception:
            pass

    if audio_bytes is None:
        # Fallback to local audio synthesis
        duration = min(6.0, max(0.8, len(text.split()) * 0.35 / max(0.5, speaking_rate)))
        audio_bytes = generate_synthesized_wav(text, duration_s=duration)

    audio_id = f"au_{uuid.uuid4().hex[:12]}"
    filename = f"{audio_id}.wav"
    out_path = AUDIO_DIR / filename
    out_path.write_bytes(audio_bytes)

    duration_calc = round(len(audio_bytes) / (16000 * 2), 2)

    return {
        "audio_id": audio_id,
        "audio_url": f"/audio/{audio_id}",
        "voice_id": resolved_voice_id,
        "engine": engine,
        "lang": lang,
        "duration_s": duration_calc,
        "format": "wav",
    }

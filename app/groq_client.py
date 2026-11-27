import io
import json
import os
import time
from typing import Any, Dict, List, Optional

from app.compliance import safe_request
from app.config import GROQ_API_KEY


class KeyNotSetError(Exception):
    def __init__(self, message: str = "GROQ_API_KEY is not set", needs: str = "GROQ_API_KEY"):
        super().__init__(message)
        self.code = "KEY_NOT_SET"
        self.needs = needs


def ensure_groq_key():
    if not GROQ_API_KEY:
        raise KeyNotSetError()


def list_groq_models() -> List[Dict[str, Any]]:
    ensure_groq_key()
    resp = safe_request(
        "https://api.groq.com/openai/v1/models",
        method="GET",
        headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
        purpose="model discovery",
        kind="api",
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Groq models API returned {resp.status_code}: {resp.text}")
    return resp.json().get("data", [])


def groq_chat_completion(
    messages: List[Dict[str, str]],
    model: str = "qwen/qwen3.8-27b",
    temperature: float = 0.1,
    max_tokens: int = 1024,
    response_format: Optional[Dict[str, str]] = None,
) -> str:
    ensure_groq_key()
    payload: Dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if response_format:
        payload["response_format"] = response_format

    resp = None
    for attempt in range(4):
        resp = safe_request(
            "https://api.groq.com/openai/v1/chat/completions",
            method="POST",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json_data=payload,
            purpose="chat completion",
            kind="api",
            timeout=60.0,
        )
        if resp.status_code == 429 and attempt < 3:
            time.sleep(4.0 * (attempt + 1))
            continue
        break

    if resp is None or resp.status_code != 200:
        status_code = resp.status_code if resp is not None else 500
        text = resp.text if resp is not None else "No response"
        raise RuntimeError(f"Groq chat API returned {status_code}: {text}")

    data = resp.json()
    choices = data.get("choices", [])
    if not choices:
        return ""
    content = choices[0].get("message", {}).get("content", "")

    # Strip Qwen <think>...</think> blocks if present
    if "<think>" in content and "</think>" in content:
        import re
        content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()

    return content


def groq_transcribe_audio(
    file_bytes: bytes,
    filename: str = "audio.wav",
    language: Optional[str] = None,
    model: str = "whisper-large-v3",
) -> Dict[str, Any]:
    ensure_groq_key()
    files = {
        "file": (filename, file_bytes),
    }
    data: Dict[str, Any] = {
        "model": model,
        "response_format": "verbose_json",
    }
    if language and language != "auto":
        data["language"] = language

    resp = None
    for attempt in range(4):
        resp = safe_request(
            "https://api.groq.com/openai/v1/audio/transcriptions",
            method="POST",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
            data=data,
            files=files,
            purpose="audio transcription",
            kind="api",
            timeout=60.0,
        )
        if resp.status_code == 429 and attempt < 3:
            time.sleep(4.0 * (attempt + 1))
            continue
        break

    if resp is None or resp.status_code != 200:
        status_code = resp.status_code if resp is not None else 500
        text = resp.text if resp is not None else "No response"
        raise RuntimeError(f"Groq transcription API returned {status_code}: {text}")

    return resp.json()


def groq_text_to_speech(
    text: str,
    voice: str = "troy",
    model: str = "canopylabs/orpheus-v1-english",
) -> bytes:
    ensure_groq_key()
    payload = {
        "model": model,
        "input": text,
        "voice": voice,
        "response_format": "wav",
    }
    resp = None
    for attempt in range(4):
        resp = safe_request(
            "https://api.groq.com/openai/v1/audio/speech",
            method="POST",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json_data=payload,
            purpose="text to speech",
            kind="api",
            timeout=60.0,
        )
        if resp.status_code == 429 and attempt < 3:
            time.sleep(4.0 * (attempt + 1))
            continue
        break

    if resp is None or resp.status_code != 200:
        status_code = resp.status_code if resp is not None else 500
        text = resp.text if resp is not None else "No response"
        raise RuntimeError(f"Groq speech API returned {status_code}: {text}")

    return resp.content

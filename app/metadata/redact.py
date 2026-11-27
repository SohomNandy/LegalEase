import re
from typing import Dict, Any, List

AADHAAR_REGEX = re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")
PHONE_REGEX = re.compile(r"\b(?:\+91[\-\s]?)?[6-9]\d{9}\b")
PAN_REGEX = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b")
EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")


def redact_pii(text: str) -> str:
    if not text:
        return ""
    text = AADHAAR_REGEX.sub("[REDACTED_ID]", text)
    text = PHONE_REGEX.sub("[REDACTED_PHONE]", text)
    text = PAN_REGEX.sub("[REDACTED_PAN]", text)
    text = EMAIL_REGEX.sub("[REDACTED_EMAIL]", text)
    return text

import fnmatch
import json
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse
import urllib.robotparser

import httpx

from app.config import (
    ALLOW_PUBLIC_SCRAPING,
    SCRAPE_ALLOWED_HOSTS,
    SCRAPE_DELAY_SECONDS,
    DATA_DIR,
)

# Host lists
BASE_ALLOWED_HOSTS = [
    "api.groq.com",
    "huggingface.co",
    "*.hf.co",
    "*.huggingface.co",
    "cdn-lfs*.huggingface.co",
    "www.kaggle.com",
    "storage.googleapis.com",  # Kaggle download redirect
]

FONT_HOSTS = [
    "github.com",
    "raw.githubusercontent.com",
]

BANNED_HOST_PATTERNS = [
    "*.amazonaws.com",
    "amazonaws.com",
    "*s3*",
    "indiankanoon.org",
    "*.indiankanoon.org",
    "scconline.com",
    "*.scconline.com",
    "manupatra.com",
    "*.manupatra.com",
]

AUDIT_LOG_FILE = DATA_DIR / "compliance_audit.json"

_audit_lock = threading.Lock()
_in_memory_audit: List[Dict[str, Any]] = []
_robot_parsers: Dict[str, urllib.robotparser.RobotFileParser] = {}
_last_request_time: Dict[str, float] = {}


def _is_host_banned(host: str) -> bool:
    host = host.lower()
    for pattern in BANNED_HOST_PATTERNS:
        if fnmatch.fnmatch(host, pattern):
            return True
    return False


def _is_host_allowed(host: str, purpose: str = "") -> bool:
    host = host.lower()
    if _is_host_banned(host):
        return False

    # Check font hosts
    for pattern in FONT_HOSTS:
        if fnmatch.fnmatch(host, pattern):
            return True

    # Check standard API/download hosts
    for pattern in BASE_ALLOWED_HOSTS:
        if fnmatch.fnmatch(host, pattern):
            return True

    # Check public scraping allowed hosts
    if ALLOW_PUBLIC_SCRAPING:
        for allowed in SCRAPE_ALLOWED_HOSTS:
            if fnmatch.fnmatch(host, allowed.lower()):
                return True

    return False


def log_compliance(call_info: Dict[str, Any], violation: bool = False):
    with _audit_lock:
        _in_memory_audit.append(call_info)
        try:
            records = []
            if AUDIT_LOG_FILE.exists():
                try:
                    records = json.loads(AUDIT_LOG_FILE.read_text(encoding="utf-8"))
                except Exception:
                    records = []
            records.append(call_info)
            # Cap stored logs
            if len(records) > 2000:
                records = records[-2000:]
            AUDIT_LOG_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")
        except Exception:
            pass


def get_compliance_report() -> Dict[str, Any]:
    with _audit_lock:
        records = list(_in_memory_audit)
    calls = []
    violations = []
    for r in records:
        if r.get("violation"):
            violations.append(r)
        else:
            calls.append(r)
    return {
        "total_calls": len(records),
        "calls": calls,
        "violations": violations,
    }


def get_compliance_allowlist() -> Dict[str, Any]:
    scrape_hosts = SCRAPE_ALLOWED_HOSTS if ALLOW_PUBLIC_SCRAPING else []
    return {
        "scraping_allowed": ALLOW_PUBLIC_SCRAPING,
        "allowed_hosts": BASE_ALLOWED_HOSTS,
        "scrape_hosts": scrape_hosts,
        "scraping_flag": "ALLOW_PUBLIC_SCRAPING",
        "font_hosts": FONT_HOSTS,
    }


def check_robots_txt(host: str, url: str) -> bool:
    """Enforces robots.txt for public scraping hosts."""
    scheme = "https"
    robots_url = f"{scheme}://{host}/robots.txt"
    rp = _robot_parsers.get(host)
    if rp is None:
        rp = urllib.robotparser.RobotFileParser()
        try:
            rp.set_url(robots_url)
            rp.read()
            _robot_parsers[host] = rp
        except Exception:
            return False
    user_agent = "LegalAssistantBot/1.0 (+https://github.com/SohomNandy/LegalEase)"
    return rp.can_fetch(user_agent, url)


class HostNotAllowedError(Exception):
    def __init__(self, message: str = "Host not allowed"):
        super().__init__(message)
        self.code = "HOST_NOT_ALLOWED"


def safe_request(
    url: str,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    params: Optional[Dict[str, Any]] = None,
    json_data: Optional[Any] = None,
    data: Optional[Any] = None,
    files: Optional[Any] = None,
    timeout: float = 30.0,
    purpose: str = "general",
    kind: str = "api",
) -> httpx.Response:
    parsed = urlparse(url)
    host = parsed.netloc.split(":")[0].lower()
    path = parsed.path or "/"

    ts = datetime.now(timezone.utc).isoformat()
    record = {
        "host": host,
        "path": path,
        "method": method.upper(),
        "ts": ts,
        "purpose": purpose,
        "kind": kind,
        "violation": False,
    }

    if not _is_host_allowed(host, purpose=purpose):
        record["violation"] = True
        record["reason"] = f"Host '{host}' is not in the allowlist or is banned."
        log_compliance(record, violation=True)
        raise HostNotAllowedError(f"Host '{host}' is not allowed by compliance policy.")

    # Scrape specific checks
    if kind == "scrape":
        if not ALLOW_PUBLIC_SCRAPING:
            record["violation"] = True
            record["reason"] = "Scraping disabled."
            log_compliance(record, violation=True)
            raise HostNotAllowedError("Scraping is disabled.")

        # Politeness delay
        last_t = _last_request_time.get(host, 0.0)
        elapsed = time.time() - last_t
        if elapsed < SCRAPE_DELAY_SECONDS:
            time.sleep(SCRAPE_DELAY_SECONDS - elapsed)
        _last_request_time[host] = time.time()

        # Check robots.txt
        if not check_robots_txt(host, url):
            record["violation"] = True
            record["reason"] = f"robots.txt disallowed path: {path}"
            log_compliance(record, violation=True)
            raise HostNotAllowedError(f"robots.txt disallows access to {path}")

    # Set polite User-Agent
    req_headers = dict(headers or {})
    if "User-Agent" not in req_headers:
        req_headers["User-Agent"] = "LegalAssistantBot/1.0 (+https://github.com/SohomNandy/LegalEase)"

    log_compliance(record, violation=False)

    with httpx.Client(timeout=timeout) as client:
        resp = client.request(
            method=method,
            url=url,
            headers=req_headers,
            params=params,
            json=json_data,
            data=data,
            files=files,
            follow_redirects=True,
        )
        return resp

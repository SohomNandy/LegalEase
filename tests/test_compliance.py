import os
import re
from pathlib import Path
import pytest
from app.compliance import safe_request, HostNotAllowedError, get_compliance_allowlist, get_compliance_report


def test_compliance_allowlist_structure():
    allowlist = get_compliance_allowlist()
    assert "allowed_hosts" in allowlist
    assert "api.groq.com" in allowlist["allowed_hosts"]
    assert "huggingface.co" in allowlist["allowed_hosts"]
    assert allowlist["scraping_flag"] == "ALLOW_PUBLIC_SCRAPING"
    assert "font_hosts" in allowlist


def test_forbidden_hosts_blocked():
    # Indian Kanoon must be blocked
    with pytest.raises(HostNotAllowedError):
        safe_request("https://indiankanoon.org/doc/12345/")

    # AWS S3 hosts must be blocked in all modes
    with pytest.raises(HostNotAllowedError):
        safe_request("https://s3.amazonaws.com/bucket/doc")

    # Manupatra / SCC Online must be blocked
    with pytest.raises(HostNotAllowedError):
        safe_request("https://www.scconline.com/login")


def test_forbidden_libraries_grep():
    root = Path(__file__).resolve().parent.parent
    banned_libs = [
        "selenium",
        "playwright",
        "pyppeteer",
        "scrapy",
        "requests_html",
        "cloudscraper",
        "boto3",
        "s3fs",
    ]

    py_files = list(root.glob("app/**/*.py"))
    for py_file in py_files:
        code = py_file.read_text(encoding="utf-8")
        for lib in banned_libs:
            pattern = rf"(import\s+{lib}\b|from\s+{lib}\b)"
            match = re.search(pattern, code)
            assert not match, f"Forbidden library '{lib}' imported in {py_file}"


def test_restricted_libraries_grep():
    root = Path(__file__).resolve().parent.parent
    app_files = list(root.glob("app/**/*.py"))

    # bs4 is allowed ONLY in app/ingest/public_fetch.py
    for py_file in app_files:
        code = py_file.read_text(encoding="utf-8")
        if re.search(r"\b(import\s+bs4|from\s+bs4)\b", code):
            rel_path = py_file.relative_to(root).as_posix()
            assert rel_path == "app/ingest/public_fetch.py", f"bs4 imported in unauthorized location: {rel_path}"

    # pypdf is allowed ONLY in app/ingest/public_fetch.py and app/ingest/manual.py
    for py_file in app_files:
        code = py_file.read_text(encoding="utf-8")
        if re.search(r"\b(import\s+pypdf|from\s+pypdf)\b", code):
            rel_path = py_file.relative_to(root).as_posix()
            assert rel_path in ("app/ingest/public_fetch.py", "app/ingest/manual.py"), f"pypdf imported in unauthorized location: {rel_path}"

    # httpx is allowed ONLY in app/compliance.py and app/ingest/public_fetch.py
    for py_file in app_files:
        code = py_file.read_text(encoding="utf-8")
        if re.search(r"\b(import\s+httpx|from\s+httpx)\b", code):
            rel_path = py_file.relative_to(root).as_posix()
            assert rel_path in ("app/compliance.py", "app/ingest/public_fetch.py"), f"httpx imported in unauthorized location: {rel_path}"

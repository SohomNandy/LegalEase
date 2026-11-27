import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
import bs4
import yaml

from app.compliance import safe_request
from app.config import (
    ALLOW_PUBLIC_SCRAPING,
    CONFIG_DIR,
    SCRAPE_ALLOWED_HOSTS,
    SCRAPE_DELAY_SECONDS,
)
from app.verify.records import insert_constitution_record

ARTICLE_REGEX = re.compile(r"\bArticle\s+(\d+[A-Z]?)\b", re.IGNORECASE)


def get_scrape_sources() -> Dict[str, Any]:
    sources_yaml = CONFIG_DIR / "scrape_sources.yaml"
    sources_list = []
    if sources_yaml.exists():
        try:
            data = yaml.safe_load(sources_yaml.read_text(encoding="utf-8"))
            for s in data.get("sources", []):
                host = s.get("host", "")
                approved = host in SCRAPE_ALLOWED_HOSTS if ALLOW_PUBLIC_SCRAPING else False
                sources_list.append({
                    "id": s.get("id"),
                    "host": host,
                    "kind": s.get("kind"),
                    "terms_url": s.get("terms_url"),
                    "approved_by_user": approved,
                    "robots": "checked" if approved else "not_checked",
                    "enabled": approved and ALLOW_PUBLIC_SCRAPING,
                })
        except Exception:
            pass

    return {
        "scraping_enabled": ALLOW_PUBLIC_SCRAPING,
        "flag": "ALLOW_PUBLIC_SCRAPING",
        "delay_seconds": int(SCRAPE_DELAY_SECONDS),
        "sources": sources_list,
    }


def run_public_scrape_job(source_id: str, kind: str = "constitution", max_pages: int = 50) -> Dict[str, Any]:
    if not ALLOW_PUBLIC_SCRAPING:
        raise PermissionError("SCRAPING_DISABLED")

    sources_info = get_scrape_sources()
    source_cfg = next((s for s in sources_info.get("sources", []) if s["id"] == source_id), None)
    if not source_cfg:
        raise ValueError("UNKNOWN_SOURCE")

    host = source_cfg["host"]
    if host not in SCRAPE_ALLOWED_HOSTS:
        raise PermissionError("SOURCE_NOT_APPROVED")

    # Fetch approved page
    url = f"https://{host}/"
    resp = safe_request(url, method="GET", purpose="public scrape", kind="scrape")
    if resp.status_code != 200:
        raise RuntimeError(f"Failed to fetch {url}, status: {resp.status_code}")

    soup = bs4.BeautifulSoup(resp.text, "html.parser")
    # Extract text
    body_text = soup.get_text(separator="\n")
    paras = [p.strip() for p in body_text.split("\n") if len(p.strip().split()) > 20]

    added = 0
    for idx, p in enumerate(paras[:max_pages]):
        art_m = ARTICLE_REGEX.search(p)
        art_no = art_m.group(1) if art_m else None
        h = hashlib.sha256(p.encode("utf-8")).hexdigest()
        rec_id = f"scrape_{source_id}_{h[:12]}"
        insert_constitution_record(
            record_id=rec_id,
            article_no=art_no,
            title=f"Scraped from {host}",
            part="Public",
            text=p,
            source_repo=f"scraped:{host}",
            revision=h[:8],
            row_ref=f"p_{idx}",
            citable=bool(art_no),
        )
        added += 1

    return {
        "source_id": source_id,
        "records_added": added,
        "status": "succeeded",
    }

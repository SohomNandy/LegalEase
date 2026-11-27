import difflib
import re
import string
from typing import Any, Dict, List, Optional, Tuple

from app.verify.records import (
    compute_sha256,
    get_connection,
    get_constitution_record_by_id,
    get_constitution_records_by_article,
    get_case_record_by_id,
)

ARTICLE_REGEX = re.compile(r"\bArticle\s+(\d+[A-Z]?)\b", re.IGNORECASE)


def normalize_text_for_quote(text: str) -> str:
    """Normalizes whitespace, case, and quotation marks for verbatim substring check."""
    if not text:
        return ""
    # Standardise quotes and punctuation
    text = text.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    # Lowercase
    text = text.lower()
    # Normalize all whitespace sequences to a single space
    text = " ".join(text.split())
    # Strip boundary punctuation
    return text.strip()


def verify_record_integrity(record: Dict[str, Any]) -> bool:
    """Verifies that sha256(text) matches the recorded sha256 hash."""
    if not record or "text" not in record or "sha256" not in record:
        return False
    current_hash = compute_sha256(record["text"])
    return current_hash.lower() == str(record["sha256"]).lower()


def get_record_provenance(record: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "source_repo": record.get("source_repo", "unknown"),
        "revision": record.get("revision", "head"),
        "row_ref": record.get("row_ref", ""),
    }


def verify_article(article_no: str, claimed_text: Optional[str] = None) -> Dict[str, Any]:
    records = get_constitution_records_by_article(article_no)
    if not records:
        return {
            "exists": False,
            "status": "UNVERIFIED",
            "article_no": article_no,
            "quote_match": {"checked": False, "verbatim": False},
        }

    valid_record = None
    for r in records:
        if verify_record_integrity(r):
            valid_record = r
            break

    if not valid_record:
        return {
            "exists": False,
            "status": "UNVERIFIED",
            "article_no": article_no,
            "reason": "Record integrity check failed",
            "quote_match": {"checked": False, "verbatim": False},
        }

    quote_match = {"checked": False, "verbatim": False, "similarity": 0.0, "closest_text": None}

    if claimed_text:
        quote_match["checked"] = True
        norm_claimed = normalize_text_for_quote(claimed_text)
        norm_record = normalize_text_for_quote(valid_record["text"])

        if norm_claimed in norm_record:
            quote_match["verbatim"] = True
            quote_match["similarity"] = 1.0
            quote_match["closest_text"] = None
        else:
            quote_match["verbatim"] = False
            sim = difflib.SequenceMatcher(None, norm_claimed, norm_record[: len(norm_claimed) * 2]).ratio()
            quote_match["similarity"] = round(sim, 3)
            quote_match["closest_text"] = valid_record["text"][:300]

    return {
        "exists": True,
        "status": "VERIFIED",
        "record_id": valid_record["id"],
        "article_no": valid_record["article_no"],
        "quote_match": quote_match,
        "provenance": get_record_provenance(valid_record),
    }


def verify_case(case_title: str, year: Optional[int] = None, claimed_text: Optional[str] = None) -> Dict[str, Any]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM case_records WHERE citable = 1")
        all_cases = [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

    if not all_cases:
        return {
            "exists": False,
            "status": "UNVERIFIED",
            "case_title": case_title,
            "matches": [],
            "quote_match": {"checked": False},
        }

    norm_target = case_title.strip().lower()
    matches = []

    for c in all_cases:
        if not verify_record_integrity(c):
            continue
        c_title = (c.get("case_title") or "").strip().lower()
        if not c_title:
            continue
        ratio = difflib.SequenceMatcher(None, norm_target, c_title).ratio()
        if ratio >= 0.90:  # Allow slight variation, filter to >= 0.95 or close
            c_year = c.get("year")
            if year and c_year and int(c_year) != int(year):
                continue
            matches.append({
                "record_id": c["id"],
                "case_title": c["case_title"],
                "year": c_year or 0,
                "similarity": round(ratio, 3),
                "record": c,
            })

    matches.sort(key=lambda x: x["similarity"], reverse=True)

    if not matches or matches[0]["similarity"] < 0.90:
        return {
            "exists": False,
            "status": "UNVERIFIED",
            "case_title": case_title,
            "matches": [],
            "quote_match": {"checked": False},
        }

    best_match = matches[0]
    best_record = best_match.pop("record")

    quote_match = {"checked": False}
    if claimed_text:
        quote_match["checked"] = True
        norm_claimed = normalize_text_for_quote(claimed_text)
        norm_record = normalize_text_for_quote(best_record["text"])
        quote_match["verbatim"] = norm_claimed in norm_record

    return {
        "exists": True,
        "status": "VERIFIED",
        "matches": matches[:3],
        "quote_match": quote_match,
        "provenance": get_record_provenance(best_record),
    }


def verify_citations(
    articles: Optional[List[str]] = None,
    cases: Optional[List[Dict[str, Any]]] = None,
    quotes: Optional[List[Dict[str, Any]]] = None,
    text: Optional[str] = None,
) -> Dict[str, Any]:
    all_verified = True
    verified_articles = []
    verified_cases = []
    verified_quotes = []
    unverified_mentions = []

    # 1. Articles check
    for art in (articles or []):
        v = verify_article(art)
        if v["exists"] and v["status"] == "VERIFIED":
            verified_articles.append({"article_no": art, "status": "VERIFIED", "record_id": v["record_id"]})
        else:
            all_verified = False
            verified_articles.append({"article_no": art, "status": "UNVERIFIED"})

    # 2. Cases check
    for c in (cases or []):
        title = c.get("case_title", "")
        yr = c.get("year")
        v = verify_case(title, year=yr)
        if v["exists"] and v["status"] == "VERIFIED":
            verified_cases.append({
                "case_title": title,
                "status": "VERIFIED",
                "matches": v["matches"],
            })
        else:
            all_verified = False
            verified_cases.append({"case_title": title, "status": "UNVERIFIED"})

    # 3. Quotes check
    for q in (quotes or []):
        rec_id = q.get("record_id", "")
        quote_str = q.get("quote", "")
        rec = get_constitution_record_by_id(rec_id) or get_case_record_by_id(rec_id)
        if rec and verify_record_integrity(rec):
            norm_q = normalize_text_for_quote(quote_str)
            norm_r = normalize_text_for_quote(rec["text"])
            is_verbatim = norm_q in norm_r
            if not is_verbatim:
                all_verified = False
            verified_quotes.append({"record_id": rec_id, "verbatim": is_verbatim})
        else:
            all_verified = False
            verified_quotes.append({"record_id": rec_id, "verbatim": False})

    # 4. Free text scan for Article mentions
    if text:
        found_mentions = ARTICLE_REGEX.findall(text)
        for mention in set(found_mentions):
            v = verify_article(mention)
            if not v["exists"] or v["status"] != "VERIFIED":
                all_verified = False
                unverified_mentions.append(f"Article {mention}")

    return {
        "all_verified": all_verified,
        "articles": verified_articles,
        "cases": verified_cases,
        "quotes": verified_quotes,
        "unverified_mentions": list(set(unverified_mentions)),
    }

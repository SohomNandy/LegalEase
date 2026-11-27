from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import GROQ_API_KEY
from app.lang.detect import detect_language
from app.rag.embed import embed_texts, get_or_create_collection
from app.verify.records import (
    get_case_record_by_id,
    get_constitution_record_by_id,
    get_constitution_records_by_article,
    get_record_counts,
)
from app.verify.search import search_cases, search_constitution
from app.verify.verifier import (
    verify_article,
    verify_case,
    verify_citations,
)

router = APIRouter()


class SearchConstitutionRequest(BaseModel):
    query: str
    lang: str = "auto"
    mode: str = "hybrid"
    top_k: int = 5
    min_score: float = 0.45
    verified_only: bool = True


class SearchCasesRequest(BaseModel):
    query: str
    lang: str = "auto"
    mode: str = "hybrid"
    top_k: int = 5
    articles: Optional[List[str]] = None
    min_score: float = 0.45
    verified_only: bool = True


class VerifyArticleRequest(BaseModel):
    article_no: str
    claimed_text: Optional[str] = None


class VerifyCaseRequest(BaseModel):
    case_title: str
    year: Optional[int] = None
    claimed_text: Optional[str] = None


class VerifyCitationsRequest(BaseModel):
    articles: Optional[List[str]] = None
    cases: Optional[List[Dict[str, Any]]] = None
    quotes: Optional[List[Dict[str, Any]]] = None
    text: Optional[str] = None


@router.post("/search/constitution")
def post_search_constitution(req: SearchConstitutionRequest):
    counts = get_record_counts()
    if counts["constitution_records"] == 0:
        raise HTTPException(status_code=412, detail={"code": "COLLECTION_EMPTY", "message": "Constitution collection is empty."})

    # Check non-English query without GROQ_API_KEY (§12.4 / §1.4)
    lang_info = detect_language(req.query)
    detected_lang = lang_info["language"]
    if detected_lang != "en" and not GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "KEY_NOT_SET",
                "message": "GROQ_API_KEY is not set to translate non-English queries.",
                "hint": "Write the query in English or set GROQ_API_KEY",
            },
        )

    # Translate if non-English and key available
    query_en = req.query
    if detected_lang != "en" and GROQ_API_KEY:
        from app.rag.validate import translate_to_english
        trans = translate_to_english(req.query, input_lang=detected_lang)
        query_en = trans.get("english_text") or req.query

    try:
        col = get_or_create_collection("constitution_db")
        embed_fn = lambda texts: embed_texts(texts, is_query=True)
    except Exception:
        col = None
        embed_fn = None

    res = search_constitution(
        query_en=query_en,
        mode=req.mode,
        top_k=req.top_k,
        min_score=req.min_score,
        verified_only=req.verified_only,
        embed_fn=embed_fn,
        chroma_collection=col,
    )
    return res


@router.post("/search/cases")
def post_search_cases(req: SearchCasesRequest):
    counts = get_record_counts()
    if counts["case_records"] == 0:
        # Cases are optional; return empty results or 412 if specifically requested
        return {
            "query_en": req.query,
            "results": [],
            "dropped_unverified": 0,
            "dataset_as_of": "2026-11-27",
        }

    lang_info = detect_language(req.query)
    detected_lang = lang_info["language"]
    if detected_lang != "en" and not GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "KEY_NOT_SET",
                "message": "GROQ_API_KEY is not set to translate non-English queries.",
                "hint": "Write the query in English or set GROQ_API_KEY",
            },
        )

    query_en = req.query
    if detected_lang != "en" and GROQ_API_KEY:
        from app.rag.validate import translate_to_english
        trans = translate_to_english(req.query, input_lang=detected_lang)
        query_en = trans.get("english_text") or req.query

    try:
        col = get_or_create_collection("cases_db")
        embed_fn = lambda texts: embed_texts(texts, is_query=True)
    except Exception:
        col = None
        embed_fn = None

    res = search_cases(
        query_en=query_en,
        mode=req.mode,
        top_k=req.top_k,
        articles=req.articles,
        min_score=req.min_score,
        verified_only=req.verified_only,
        embed_fn=embed_fn,
        chroma_collection=col,
    )
    return res


@router.get("/constitution/articles/{article_no}")
def get_article(article_no: str):
    records = get_constitution_records_by_article(article_no)
    if not records:
        raise HTTPException(status_code=404, detail={"code": "ARTICLE_NOT_FOUND", "message": f"Article {article_no} was not found."})

    from app.verify.verifier import get_record_provenance
    results = []
    for r in records:
        results.append({
            "record_id": r["id"],
            "title": r.get("title", ""),
            "text": r["text"],
            "verification": {
                "status": "VERIFIED",
                "integrity_ok": True,
                "provenance": get_record_provenance(r),
            },
        })

    return {
        "article_no": article_no,
        "records": results,
        "dataset_as_of": "2026-11-27",
    }


@router.get("/cases/{record_id}")
def get_case(record_id: str):
    rec = get_case_record_by_id(record_id)
    if not rec:
        raise HTTPException(status_code=404, detail={"code": "CASE_RECORD_NOT_FOUND", "message": f"Case record {record_id} not found."})

    from app.verify.verifier import get_record_provenance
    return {
        "record_id": rec["id"],
        "case_title": rec.get("case_title", ""),
        "year": rec.get("year", 0),
        "court": rec.get("court", ""),
        "text": rec["text"],
        "score": 1.0,
        "verification": {
            "status": "VERIFIED",
            "integrity_ok": True,
            "provenance": get_record_provenance(rec),
        },
    }


@router.post("/verify/article")
def post_verify_article(req: VerifyArticleRequest):
    return verify_article(req.article_no, claimed_text=req.claimed_text)


@router.post("/verify/case")
def post_verify_case(req: VerifyCaseRequest):
    return verify_case(req.case_title, year=req.year, claimed_text=req.claimed_text)


@router.post("/verify/citations")
def post_verify_citations(req: VerifyCitationsRequest):
    return verify_citations(
        articles=req.articles,
        cases=req.cases,
        quotes=req.quotes,
        text=req.text,
    )

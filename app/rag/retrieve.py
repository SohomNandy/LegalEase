from typing import Any, Dict, List, Optional
from app.rag.embed import embed_texts, get_or_create_collection
from app.verify.search import search_constitution, search_cases


def retrieve_constitution_articles(query_en: str, top_k: int = 3) -> Dict[str, Any]:
    col = get_or_create_collection("constitution_db")
    search_res = search_constitution(
        query_en=query_en,
        mode="hybrid",
        top_k=top_k,
        min_score=0.45,
        verified_only=True,
        embed_fn=lambda texts: embed_texts(texts, is_query=True),
        chroma_collection=col,
    )
    formatted = []
    for r in search_res["results"]:
        formatted.append({
            "id": r["record_id"],
            "record_id": r["record_id"],
            "article_no": r["article_no"],
            "title": r["title"],
            "text": r["text"],
            "score": r["score"],
            "verification": r["verification"],
        })
    return {
        "results": formatted,
        "top_k": top_k,
    }


def retrieve_case_judgments(query_en: str, articles: Optional[List[str]] = None, top_k: int = 3) -> Dict[str, Any]:
    col = get_or_create_collection("cases_db")
    search_res = search_cases(
        query_en=query_en,
        mode="hybrid",
        top_k=top_k,
        articles=articles,
        min_score=0.45,
        verified_only=True,
        embed_fn=lambda texts: embed_texts(texts, is_query=True),
        chroma_collection=col,
    )
    formatted = []
    for r in search_res["results"]:
        formatted.append({
            "id": r["record_id"],
            "record_id": r["record_id"],
            "case_title": r["case_title"],
            "year": r["year"],
            "court": r["court"],
            "text": r["text"],
            "score": r["score"],
            "verification": r["verification"],
        })
    return {
        "results": formatted,
        "top_k": top_k,
    }

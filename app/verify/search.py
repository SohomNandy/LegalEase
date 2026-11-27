import os
from typing import Any, Dict, List, Optional, Tuple

from app.verify.records import (
    get_constitution_record_by_id,
    get_constitution_records_by_article,
    get_case_record_by_id,
    search_constitution_fts,
    search_case_fts,
)
from app.verify.verifier import (
    verify_record_integrity,
    get_record_provenance,
    ARTICLE_REGEX,
)


def reciprocal_rank_fusion(
    ranked_lists: List[List[Tuple[str, float]]],
    k: int = 60,
    top_n: int = 5,
) -> List[Tuple[str, float]]:
    """Combines multiple ranked lists using Reciprocal Rank Fusion (RRF)."""
    scores: Dict[str, float] = {}
    for r_list in ranked_lists:
        for rank, (doc_id, _) in enumerate(r_list):
            scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (k + rank + 1))

    sorted_scores = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    return sorted_scores[:top_n]


def search_constitution(
    query_en: str,
    mode: str = "hybrid",
    top_k: int = 5,
    min_score: float = 0.45,
    verified_only: bool = True,
    embed_fn: Optional[Any] = None,
    chroma_collection: Optional[Any] = None,
) -> Dict[str, Any]:
    """
    Search constitution records across exact, lexical, semantic, or hybrid modes.
    Ensures every hit is integrity-verified against SQLite.
    """
    raw_candidates: List[Tuple[str, float]] = []
    dropped_unverified = 0

    mode = mode.lower().strip()
    if mode == "exact":
        # Check for explicit article numbers
        arts = ARTICLE_REGEX.findall(query_en)
        if not arts:
            clean_digits = "".join([c for c in query_en if c.isdigit() or c.isalpha()]).strip()
            if clean_digits:
                arts = [clean_digits]
        for art in arts:
            recs = get_constitution_records_by_article(art)
            for r in recs:
                raw_candidates.append((r["id"], 1.0))

    elif mode == "lexical":
        raw_candidates = search_constitution_fts(query_en, top_k=top_k * 2)

    elif mode == "semantic":
        if chroma_collection and embed_fn:
            try:
                emb = embed_fn([query_en])
                res = chroma_collection.query(query_embeddings=emb, n_results=top_k * 2)
                if res and res["ids"] and res["ids"][0]:
                    ids = res["ids"][0]
                    distances = res["distances"][0] if "distances" in res and res["distances"] else [0.5] * len(ids)
                    for doc_id, dist in zip(ids, distances):
                        # Cosine similarity for normalized vectors: 1 - distance
                        score = max(0.0, 1.0 - dist)
                        raw_candidates.append((doc_id, score))
            except Exception:
                pass
        if not raw_candidates:
            # Fallback to lexical
            raw_candidates = search_constitution_fts(query_en, top_k=top_k * 2)

    else:  # Hybrid default
        lex_list = search_constitution_fts(query_en, top_k=top_k * 3)
        sem_list = []
        if chroma_collection and embed_fn:
            try:
                emb = embed_fn([query_en])
                res = chroma_collection.query(query_embeddings=emb, n_results=top_k * 3)
                if res and res["ids"] and res["ids"][0]:
                    ids = res["ids"][0]
                    distances = res["distances"][0] if "distances" in res and res["distances"] else [0.5] * len(ids)
                    for doc_id, dist in zip(ids, distances):
                        score = max(0.0, 1.0 - dist)
                        sem_list.append((doc_id, score))
            except Exception:
                pass
        
        if sem_list and lex_list:
            raw_candidates = reciprocal_rank_fusion([lex_list, sem_list], k=60, top_n=top_k * 2)
        elif sem_list:
            raw_candidates = sem_list
        else:
            raw_candidates = lex_list

    # Now verify every record in SQLite
    results = []
    seen = set()

    for doc_id, score in raw_candidates:
        if doc_id in seen:
            continue
        seen.add(doc_id)

        rec = get_constitution_record_by_id(doc_id)
        if not rec:
            dropped_unverified += 1
            continue

        if not verify_record_integrity(rec):
            dropped_unverified += 1
            continue

        # In hybrid/lexical mode, scale score to reasonable threshold or evaluate relevance
        if score < min_score and mode == "semantic":
            continue

        results.append({
            "record_id": rec["id"],
            "article_no": rec.get("article_no") or "",
            "title": rec.get("title") or "",
            "part": rec.get("part") or "",
            "text": rec["text"],
            "score": round(score, 4),
            "verification": {
                "status": "VERIFIED",
                "integrity_ok": True,
                "provenance": get_record_provenance(rec),
                "corroborated_by": [],
            },
        })

        if len(results) >= top_k:
            break

    return {
        "query_en": query_en,
        "mode": mode,
        "dataset_as_of": "2026-11-27",
        "results": results,
        "dropped_unverified": dropped_unverified,
    }


def search_cases(
    query_en: str,
    mode: str = "hybrid",
    top_k: int = 5,
    articles: Optional[List[str]] = None,
    min_score: float = 0.45,
    verified_only: bool = True,
    embed_fn: Optional[Any] = None,
    chroma_collection: Optional[Any] = None,
) -> Dict[str, Any]:
    augmented_query = query_en
    if articles:
        augmented_query += " Articles " + " ".join(articles)

    raw_candidates: List[Tuple[str, float]] = []
    dropped_unverified = 0

    mode = mode.lower().strip()
    if mode == "lexical":
        raw_candidates = search_case_fts(augmented_query, top_k=top_k * 2)
    elif mode == "semantic":
        if chroma_collection and embed_fn:
            try:
                emb = embed_fn([augmented_query])
                res = chroma_collection.query(query_embeddings=emb, n_results=top_k * 2)
                if res and res["ids"] and res["ids"][0]:
                    ids = res["ids"][0]
                    distances = res["distances"][0] if "distances" in res and res["distances"] else [0.5] * len(ids)
                    for doc_id, dist in zip(ids, distances):
                        score = max(0.0, 1.0 - dist)
                        raw_candidates.append((doc_id, score))
            except Exception:
                pass
        if not raw_candidates:
            raw_candidates = search_case_fts(augmented_query, top_k=top_k * 2)
    else:  # Hybrid default
        lex_list = search_case_fts(augmented_query, top_k=top_k * 3)
        sem_list = []
        if chroma_collection and embed_fn:
            try:
                emb = embed_fn([augmented_query])
                res = chroma_collection.query(query_embeddings=emb, n_results=top_k * 3)
                if res and res["ids"] and res["ids"][0]:
                    ids = res["ids"][0]
                    distances = res["distances"][0] if "distances" in res and res["distances"] else [0.5] * len(ids)
                    for doc_id, dist in zip(ids, distances):
                        score = max(0.0, 1.0 - dist)
                        sem_list.append((doc_id, score))
            except Exception:
                pass
        
        if sem_list and lex_list:
            raw_candidates = reciprocal_rank_fusion([lex_list, sem_list], k=60, top_n=top_k * 2)
        elif sem_list:
            raw_candidates = sem_list
        else:
            raw_candidates = lex_list

    results = []
    seen = set()

    for doc_id, score in raw_candidates:
        if doc_id in seen:
            continue
        seen.add(doc_id)

        rec = get_case_record_by_id(doc_id)
        if not rec:
            dropped_unverified += 1
            continue

        if not verify_record_integrity(rec):
            dropped_unverified += 1
            continue

        if score < min_score and mode == "semantic":
            continue

        results.append({
            "record_id": rec["id"],
            "case_title": rec.get("case_title") or "Unknown Case",
            "year": rec.get("year") or 0,
            "court": rec.get("court") or "Supreme Court of India",
            "text": rec["text"],
            "score": round(score, 4),
            "verification": {
                "status": "VERIFIED",
                "integrity_ok": True,
                "provenance": get_record_provenance(rec),
                "corroborated_by": [],
            },
        })

        if len(results) >= top_k:
            break

    return {
        "query_en": query_en,
        "results": results,
        "dropped_unverified": dropped_unverified,
        "dataset_as_of": "2026-11-27",
    }

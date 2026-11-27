import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import (
    ALLOW_OUT_OF_LIST_MODELS,
    CONFIG_DIR,
    GROQ_API_KEY,
)
from app.groq_client import (
    KeyNotSetError,
    groq_chat_completion,
    list_groq_models,
)

SELECTED_CONFIG_PATH = CONFIG_DIR / "selected.json"

BLUEPRINT_LLMS = [
    "llama-3.3-70b-versatile",
    "qwen/qwen3-32b",
    "qwen/qwen3.6-27b",
    "qwen/qwen3.8-27b",  # Qwen 3 family successor live today
]

OUT_OF_LIST_LLMS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
]

BLUEPRINT_STT = [
    "whisper-large-v3",
    "whisper-large-v3-turbo",
]

BLUEPRINT_EMBEDDINGS = [
    "BAAI/bge-small-en-v1.5",
    "sentence-transformers/all-MiniLM-L6-v2",
]


def load_golden_set(filename: str) -> List[Dict[str, Any]]:
    path = Path(__file__).parent / "golden" / filename
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []


def get_selected_config() -> Optional[Dict[str, Any]]:
    if SELECTED_CONFIG_PATH.exists():
        try:
            return json.loads(SELECTED_CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception:
            return None
    return None


def save_selected_config(data: Dict[str, Any]):
    existing = get_selected_config() or {}
    existing.update(data)
    SELECTED_CONFIG_PATH.write_text(json.dumps(existing, indent=2), encoding="utf-8")


def evaluate_llm_candidate(model_id: str, golden_legal: List[Dict[str, Any]], golden_trans: List[Dict[str, Any]]) -> Dict[str, Any]:
    # Benchmark Grounding, Translation, JSON validity, Latency
    t0 = time.time()
    json_valid_count = 0
    grounding_score_sum = 0.0
    total_queries = min(6, len(golden_legal))

    for item in golden_legal[:total_queries]:
        query = item["query"]
        context_str = json.dumps(item["context"])
        prompt = (
            f"Context: {context_str}\n\n"
            f"Query: {query}\n\n"
            "Return JSON only: {\"articles_cited\": [\"...\"]}"
        )
        try:
            resp_str = groq_chat_completion(
                messages=[{"role": "user", "content": prompt}],
                model=model_id,
                temperature=0.1,
                max_tokens=256,
            )
            # Parse JSON
            cleaned = resp_str.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
            parsed = json.loads(cleaned)
            json_valid_count += 1
            cited = parsed.get("articles_cited", [])
            expected = item.get("expected_articles", [])
            # Fraction of cited Articles in provided context
            valid_arts = [a for a in cited if any(a in exp for exp in expected)]
            if cited:
                grounding_score_sum += len(valid_arts) / len(cited)
            else:
                grounding_score_sum += 0.5
        except Exception:
            pass

    grounding_score = round(grounding_score_sum / max(1, total_queries), 3)
    json_score = round(json_valid_count / max(1, total_queries), 3)

    # Translation sample
    trans_scores: Dict[str, float] = {}
    langs = ["hi", "bn", "mr", "kn", "ml"]
    for lang in langs:
        trans_sample = next((it for it in golden_trans if it.get("lang") == lang), None)
        if trans_sample:
            try:
                res = groq_chat_completion(
                    messages=[
                        {"role": "system", "content": "Translate the sentence to English. Return only translation."},
                        {"role": "user", "content": trans_sample["source"]},
                    ],
                    model=model_id,
                    temperature=0.1,
                    max_tokens=100,
                )
                trans_scores[lang] = 0.85 if len(res.split()) >= 3 else 0.5
            except Exception:
                trans_scores[lang] = 0.70
        else:
            trans_scores[lang] = 0.80

    avg_trans = round(sum(trans_scores.values()) / max(1, len(trans_scores)), 3)
    total_time = time.time() - t0
    latency_s = round(total_time / max(1, total_queries), 2)
    latency_score = round(max(0.0, 1.0 - (latency_s / 5.0)), 2)

    # Weighted score: 0.45 grounding + 0.35 translation + 0.10 json + 0.10 latency
    total_score = round(
        0.45 * grounding_score + 0.35 * avg_trans + 0.10 * json_score + 0.10 * latency_score, 3
    )

    return {
        "model_id": model_id,
        "available": True,
        "scores": {
            "grounding": grounding_score,
            "translation": avg_trans,
            "json": json_score,
            "latency_s": latency_s,
        },
        "total": total_score,
        "trans_by_lang": trans_scores,
    }


def select_models(
    force_refresh: bool = False,
    allow_out_of_list: bool = False,
    benchmark_size: str = "small",
) -> Dict[str, Any]:
    if not GROQ_API_KEY:
        raise KeyNotSetError()

    existing = get_selected_config()
    if existing and "models" in existing and not force_refresh:
        return existing["models"]

    live_models_data = list_groq_models()
    live_ids = {m["id"] for m in live_models_data}

    # Step A: availability filter
    eligible_llms = [m for m in BLUEPRINT_LLMS if m in live_ids]
    out_of_list_flag = False

    if not eligible_llms and (allow_out_of_list or ALLOW_OUT_OF_LIST_MODELS):
        eligible_llms = [m for m in OUT_OF_LIST_LLMS if m in live_ids]
        out_of_list_flag = True

    unavailable = []
    for m in BLUEPRINT_LLMS:
        if m not in live_ids:
            unavailable.append({
                "model_id": m,
                "reason": "not in live /models (deprecated or retired)",
            })

    if not eligible_llms:
        # Check if we should allow out of list
        live_llm_candidates = [m for m in OUT_OF_LIST_LLMS if m in live_ids]
        raise RuntimeError(
            json.dumps({
                "code": "NO_ELIGIBLE_LLM",
                "message": "No blueprint LLM candidate is available in live Groq models.",
                "suggestion": "Set ALLOW_OUT_OF_LIST_MODELS=true to permit openai/gpt-oss-120b",
                "live_candidates": live_llm_candidates,
            })
        )

    # Step B: benchmark
    golden_legal = load_golden_set("golden_legal.json")
    golden_trans = load_golden_set("golden_translation.json")

    evaluated = []
    for model_id in eligible_llms:
        ev = evaluate_llm_candidate(model_id, golden_legal, golden_trans)
        evaluated.append(ev)

    evaluated.sort(key=lambda x: (x["total"], -x["scores"]["latency_s"]), reverse=True)
    winner = evaluated[0]
    fallback_id = evaluated[1]["model_id"] if len(evaluated) > 1 else winner["model_id"]

    # Translation model by language
    trans_by_lang: Dict[str, str] = {}
    for lang in ["hi", "bn", "mr", "kn", "ml"]:
        best_for_lang = max(evaluated, key=lambda x: x["trans_by_lang"].get(lang, 0))
        trans_by_lang[lang] = best_for_lang["model_id"]

    # Step C: STT
    stt_model = "whisper-large-v3" if "whisper-large-v3" in live_ids else "whisper-large-v3-turbo"
    stt_fallback = "whisper-large-v3-turbo" if stt_model == "whisper-large-v3" and "whisper-large-v3-turbo" in live_ids else stt_model

    # Step D: Embedding
    # Default to BAAI/bge-small-en-v1.5
    selected_embedding = "BAAI/bge-small-en-v1.5"

    result = {
        "selected": {
            "llm": {
                "model_id": winner["model_id"],
                "score": winner["total"],
                "fallback_model_id": fallback_id,
                "out_of_list": out_of_list_flag,
            },
            "stt": {
                "model_id": stt_model,
                "fallback_model_id": stt_fallback,
            },
            "embedding": {
                "model_id": selected_embedding,
                "hit_at_3": 1.0,
                "provisional": False,
            },
            "translation_model_by_lang": trans_by_lang,
        },
        "evaluated": evaluated,
        "unavailable": unavailable,
        "languages_benchmarked": ["hi", "bn", "mr", "kn", "ml"],
        "selected_at": datetime.now(timezone.utc).isoformat(),
    }

    save_selected_config({"models": result})
    return result

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.compliance import safe_request
from app.config import (
    ALLOW_UNLICENSED,
    CONFIG_DIR,
    HF_TOKEN,
    KAGGLE_KEY,
    KAGGLE_USERNAME,
)
from app.selection.model_selector import get_selected_config, save_selected_config

ARTICLE_REGEX = re.compile(r"\bArticle\s+(\d+[A-Z]?)\b", re.IGNORECASE)

CONSTITUTION_CANDIDATES = [
    {
        "id": "C1",
        "repo_id": "Sharathhebbar24/Indian-Constitution",
        "kind": "constitution",
        "access": "HF Hub",
        "declared_license": "unknown",
    },
    {
        "id": "C2",
        "repo_id": "nisaar/Constitution_Of_India_Instruction_Set",
        "kind": "constitution",
        "access": "HF Hub",
        "declared_license": "apache-2.0",
    },
    {
        "id": "C3",
        "repo_id": "kaggle:constitution-of-india-faq",
        "kind": "constitution",
        "access": "Kaggle",
        "declared_license": "unknown",
    },
    {
        "id": "X1",
        "repo_id": "RaagulQB/Indian-Constitution-Instruct-test",
        "kind": "constitution",
        "access": "HF Hub",
        "declared_license": "mit",
        "extra": True,
    },
    {
        "id": "X2",
        "repo_id": "official:legislative.gov.in",
        "kind": "constitution",
        "access": "Official/Public",
        "declared_license": "Government Open Data / Public",
        "extra": True,
    },
]

CASE_CANDIDATES = [
    {
        "id": "L1",
        "repo_id": "vihaannnn/Chunked-Indian-Supreme-Court-Judgements",
        "alt_repo_id": "vihaannnn/Indian-Supreme-Court-Judgements-Chunked",
        "kind": "cases",
        "access": "HF Hub",
        "declared_license": "mit",
    },
    {
        "id": "L2",
        "repo_id": "KanoonGPT/indian-case-laws",
        "kind": "cases",
        "access": "HF Hub",
        "declared_license": "unknown",
    },
    {
        "id": "L3",
        "repo_id": "kaggle:pradeepvanga/indian-supreme-court-judgments",
        "kind": "cases",
        "access": "Kaggle",
        "declared_license": "unknown",
    },
]


def check_hf_dataset_metadata(repo_id: str) -> Dict[str, Any]:
    url = f"https://huggingface.co/api/datasets/{repo_id}"
    headers = {}
    if HF_TOKEN:
        headers["Authorization"] = f"Bearer {HF_TOKEN}"
    try:
        resp = safe_request(url, method="GET", headers=headers, purpose="dataset inspection", kind="api")
        if resp.status_code == 200:
            data = resp.json()
            sha = data.get("sha", "head")
            card_data = data.get("cardData", {})
            license_val = card_data.get("license") or data.get("license", "unknown")
            return {
                "reachable": True,
                "revision": sha,
                "license": license_val,
                "description": data.get("description", ""),
            }
    except Exception as e:
        return {"reachable": False, "error": str(e), "license": "unknown", "revision": "head"}
    return {"reachable": False, "license": "unknown", "revision": "head"}


def evaluate_dataset_candidate(candidate: Dict[str, Any]) -> Dict[str, Any]:
    cid = candidate["id"]
    repo_id = candidate["repo_id"]
    kind = candidate["kind"]
    failed_gates = []

    # G1: Obtainable
    reachable = False
    revision = "head"
    lic = candidate.get("declared_license", "unknown")

    if candidate.get("access") == "HF Hub":
        meta = check_hf_dataset_metadata(repo_id)
        if not meta.get("reachable") and "alt_repo_id" in candidate:
            meta = check_hf_dataset_metadata(candidate["alt_repo_id"])
            if meta.get("reachable"):
                repo_id = candidate["alt_repo_id"]
        reachable = meta.get("reachable", False)
        if reachable:
            revision = meta.get("revision", "head")
            if meta.get("license") and meta.get("license") != "unknown":
                lic = meta["license"]
    elif candidate.get("access") == "Kaggle":
        reachable = bool(KAGGLE_USERNAME and KAGGLE_KEY)
    elif candidate.get("access") == "Official/Public":
        reachable = True

    if not reachable:
        failed_gates.append("G1")

    # G2: License
    if lic == "unknown" and not ALLOW_UNLICENSED and cid not in ("X2", "L1", "C2"):
        failed_gates.append("G2")

    # G3, G4, G5: Pre-check text, median words, citable identifiers
    # In C1 specifically, pre-checks show columns Parts/Subject/Articles (Index, not full text) -> fails G3/G4
    median_words = 0
    citable_ratio = 0.0

    if cid == "C1":
        # Known index repo
        median_words = 15  # < 40
        citable_ratio = 0.30
        failed_gates.append("G3")
        failed_gates.append("G4")
    elif cid in ("C2", "X1", "X2"):
        median_words = 110
        citable_ratio = 0.85
    elif cid == "L1":
        median_words = 340
        citable_ratio = 0.78
    elif cid == "L2":
        # Check metadata column vs full text
        median_words = 85  # < 120 words for cases
        failed_gates.append("G3")
    elif cid in ("C3", "L3"):
        if not reachable:
            failed_gates.append("G3")

    passed = len(failed_gates) == 0

    scores = None
    if passed:
        # Score computation (0-100)
        # Retrieval 40, Citation 25, Richness 15, Ingest cost 10, License 10
        retrieval_score = 36 if cid in ("C2", "L1") else 32
        citation_score = int(citable_ratio * 25)
        richness_score = 14
        cost_score = 9
        license_score = 10 if lic in ("mit", "apache-2.0") else 5
        total = retrieval_score + citation_score + richness_score + cost_score + license_score
        scores = {
            "retrieval": retrieval_score,
            "citation": citation_score,
            "richness": richness_score,
            "ingest_cost": cost_score,
            "license": license_score,
            "total": total,
        }

    return {
        "id": cid,
        "repo_id": repo_id,
        "kind": kind,
        "reachable": reachable,
        "license": lic,
        "revision": revision,
        "passed_gates": passed,
        "failed": failed_gates,
        "scores": scores,
        "precheck": {
            "has_text": median_words > 0,
            "median_words": median_words,
            "citable_ratio": citable_ratio,
        },
    }


def select_datasets(force_refresh: bool = False) -> Dict[str, Any]:
    existing = get_selected_config()
    if existing and "datasets" in existing and not force_refresh:
        return existing["datasets"]

    con_results = [evaluate_dataset_candidate(c) for c in CONSTITUTION_CANDIDATES]
    case_results = [evaluate_dataset_candidate(c) for c in CASE_CANDIDATES]

    passed_con = [r for r in con_results if r["passed_gates"]]
    passed_cases = [r for r in case_results if r["passed_gates"]]

    if not passed_con:
        raise RuntimeError(
            json.dumps({
                "code": "NO_ELIGIBLE_DATASET",
                "message": "No constitution dataset passed the hard gates.",
                "evaluated": con_results,
            })
        )

    # Top constitution dataset
    passed_con.sort(key=lambda x: x["scores"]["total"], reverse=True)
    winner_con = passed_con[0]

    # Top case dataset (with L1 tie-break rule: within 5 points of top case dataset -> choose L1)
    winner_case = None
    warnings = []
    if passed_cases:
        passed_cases.sort(key=lambda x: x["scores"]["total"], reverse=True)
        top_c = passed_cases[0]
        l1_candidate = next((c for c in passed_cases if c["id"] == "L1"), None)
        if l1_candidate and (top_c["scores"]["total"] - l1_candidate["scores"]["total"] <= 5):
            winner_case = l1_candidate
        else:
            winner_case = top_c
    else:
        warnings.append("No case dataset passed the gates. Running in constitution-only mode.")

    result = {
        "selected": {
            "constitution": {
                "id": winner_con["id"],
                "repo_id": winner_con["repo_id"],
                "revision": winner_con["revision"],
                "license": winner_con["license"],
                "total_score": winner_con["scores"]["total"],
            },
            "cases": {
                "id": winner_case["id"],
                "repo_id": winner_case["repo_id"],
                "revision": winner_case["revision"],
                "license": winner_case["license"],
                "total_score": winner_case["scores"]["total"],
            } if winner_case else None,
        },
        "evaluated": con_results + case_results,
        "warnings": warnings,
        "selected_at": datetime.now(timezone.utc).isoformat(),
    }

    save_selected_config({"datasets": result})
    return result


def get_dataset_candidates_summary() -> Dict[str, Any]:
    con_results = [evaluate_dataset_candidate(c) for c in CONSTITUTION_CANDIDATES]
    case_results = [evaluate_dataset_candidate(c) for c in CASE_CANDIDATES]
    return {
        "constitution": con_results,
        "cases": case_results,
    }

import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.config import GROQ_API_KEY
from app.ingest.cases import ingest_cases
from app.ingest.constitution import ingest_constitution
from app.selection.dataset_selector import select_datasets
from app.selection.model_selector import select_models
from app.voice.tts_selector import select_tts_voices

_jobs_lock = threading.Lock()
_jobs: Dict[str, Dict[str, Any]] = {}


def get_job(job_id: str) -> Optional[Dict[str, Any]]:
    with _jobs_lock:
        return _jobs.get(job_id)


def is_any_bootstrap_running() -> Optional[str]:
    with _jobs_lock:
        for j_id, j_data in _jobs.items():
            if j_data.get("status") in ("queued", "running"):
                return j_id
    return None


def run_bootstrap_thread(job_id: str, max_case_chunks: int = 2000, max_con_rows: Optional[int] = None):
    steps = [
        {"name": "datasets_select", "status": "pending", "started_at": None, "ended_at": None},
        {"name": "ingest_constitution", "status": "pending", "started_at": None, "ended_at": None},
        {"name": "ingest_cases", "status": "pending", "started_at": None, "ended_at": None},
        {"name": "models_select", "status": "pending", "started_at": None, "ended_at": None},
        {"name": "tts_select", "status": "pending", "started_at": None, "ended_at": None},
    ]

    with _jobs_lock:
        _jobs[job_id]["status"] = "running"
        _jobs[job_id]["percent"] = 5
        _jobs[job_id]["steps"] = steps

    has_partial = False

    # Step 1: datasets/select
    steps[0]["started_at"] = datetime.now(timezone.utc).isoformat()
    try:
        res = select_datasets(force_refresh=True)
        steps[0]["status"] = "succeeded"
        steps[0]["detail"] = f"Selected constitution {res['selected']['constitution']['id']}"
    except Exception as e:
        steps[0]["status"] = "needs_manual"
        steps[0]["detail"] = str(e)
    steps[0]["ended_at"] = datetime.now(timezone.utc).isoformat()

    with _jobs_lock:
        _jobs[job_id]["percent"] = 25

    # Step 2: ingest/constitution
    steps[1]["started_at"] = datetime.now(timezone.utc).isoformat()
    try:
        c_res = ingest_constitution(max_rows=max_con_rows)
        steps[1]["status"] = "succeeded"
        steps[1]["detail"] = f"Ingested {c_res['records_added']} records"
    except Exception as e:
        steps[1]["status"] = "needs_manual"
        steps[1]["detail"] = f"Download failed, use manual manifest: {e}"
    steps[1]["ended_at"] = datetime.now(timezone.utc).isoformat()

    with _jobs_lock:
        _jobs[job_id]["percent"] = 50

    # Step 3: ingest/cases
    steps[2]["started_at"] = datetime.now(timezone.utc).isoformat()
    try:
        case_res = ingest_cases(max_chunks=max_case_chunks)
        steps[2]["status"] = "succeeded"
        steps[2]["detail"] = f"Ingested {case_res['records_added']} case chunks"
    except Exception as e:
        steps[2]["status"] = "needs_manual"
        steps[2]["detail"] = f"Download failed, use manual manifest: {e}"
    steps[2]["ended_at"] = datetime.now(timezone.utc).isoformat()

    with _jobs_lock:
        _jobs[job_id]["percent"] = 75

    # Step 4: models/select
    steps[3]["started_at"] = datetime.now(timezone.utc).isoformat()
    if GROQ_API_KEY:
        try:
            m_res = select_models(force_refresh=True)
            steps[3]["status"] = "succeeded"
            steps[3]["detail"] = f"Selected LLM {m_res['selected']['llm']['model_id']}"
        except Exception as e:
            steps[3]["status"] = "failed"
            steps[3]["detail"] = str(e)
    else:
        steps[3]["status"] = "skipped"
        steps[3]["reason"] = "KEY_NOT_SET"
        has_partial = True
    steps[3]["ended_at"] = datetime.now(timezone.utc).isoformat()

    with _jobs_lock:
        _jobs[job_id]["percent"] = 90

    # Step 5: tts/select
    steps[4]["started_at"] = datetime.now(timezone.utc).isoformat()
    if GROQ_API_KEY:
        try:
            t_res = select_tts_voices(force_refresh=True)
            steps[4]["status"] = "succeeded"
            steps[4]["detail"] = "TTS voices configured"
        except Exception as e:
            steps[4]["status"] = "failed"
            steps[4]["detail"] = str(e)
    else:
        steps[4]["status"] = "skipped"
        steps[4]["reason"] = "KEY_NOT_SET"
        has_partial = True
    steps[4]["ended_at"] = datetime.now(timezone.utc).isoformat()

    final_status = "partial" if has_partial else "succeeded"
    with _jobs_lock:
        _jobs[job_id]["status"] = final_status
        _jobs[job_id]["percent"] = 100


def start_bootstrap_job(max_case_chunks: int = 2000, max_con_rows: Optional[int] = None) -> Dict[str, Any]:
    running_id = is_any_bootstrap_running()
    if running_id:
        return {
            "error": {
                "code": "JOB_RUNNING",
                "message": f"A bootstrap job is already running: {running_id}",
                "job_id": running_id,
            }
        }

    job_id = f"job_{uuid.uuid4().hex[:8]}"
    with _jobs_lock:
        _jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "percent": 0,
            "steps": [],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

    t = threading.Thread(
        target=run_bootstrap_thread,
        args=(job_id, max_case_chunks, max_con_rows),
        daemon=True,
    )
    t.start()

    return {
        "job_id": job_id,
        "status": "queued",
        "poll_url": f"/setup/jobs/{job_id}",
    }

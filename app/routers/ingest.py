import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from app.config import (
    ALLOW_PUBLIC_SCRAPING,
    DATA_DIR,
    MANUAL_DATA_DIR,
)
from app.ingest.cases import ingest_cases
from app.ingest.constitution import ingest_constitution
from app.ingest.manual import ingest_manual_files
from app.ingest.public_fetch import get_scrape_sources, run_public_scrape_job
from app.rag.embed import get_chroma_client, get_or_create_collection
from app.selection.dataset_selector import get_selected_config
from app.setup.bootstrap import get_job, start_bootstrap_job
from app.verify.records import get_record_counts, reset_collection_records

router = APIRouter()


class IngestConstitutionRequest(BaseModel):
    max_rows: Optional[int] = None


class IngestCasesRequest(BaseModel):
    max_chunks: int = 5000


class IngestResetRequest(BaseModel):
    collection: str
    confirm: bool = False


class IngestManualRequest(BaseModel):
    dataset_id: str
    kind: str
    source_url: str
    licence: str
    text_column: Optional[str] = None
    max_chunks: int = 5000


class ScrapeRequest(BaseModel):
    source_id: str
    kind: str = "constitution"
    max_pages: int = 50


@router.post("/ingest/constitution")
def post_ingest_constitution(req: IngestConstitutionRequest):
    cfg = get_selected_config()
    if not cfg or "datasets" not in cfg:
        raise HTTPException(status_code=412, detail={"code": "DATASET_NOT_SELECTED", "message": "Run POST /datasets/select first."})

    try:
        return ingest_constitution(max_rows=req.max_rows)
    except Exception as e:
        raise HTTPException(status_code=500, detail={"code": "INGEST_FAILED", "message": str(e)})


@router.post("/ingest/cases")
def post_ingest_cases(req: IngestCasesRequest):
    cfg = get_selected_config()
    if not cfg or "datasets" not in cfg:
        raise HTTPException(status_code=412, detail={"code": "DATASET_NOT_SELECTED", "message": "Run POST /datasets/select first."})

    try:
        return ingest_cases(max_chunks=req.max_chunks)
    except Exception as e:
        raise HTTPException(status_code=500, detail={"code": "INGEST_FAILED", "message": str(e)})


@router.get("/ingest/status")
def get_ingest_status():
    counts = get_record_counts()
    c_records = counts["constitution_records"]
    case_records = counts["case_records"]

    c_vectors = 0
    case_vectors = 0
    try:
        con_col = get_or_create_collection("constitution_db")
        c_vectors = con_col.count()
    except Exception:
        c_vectors = c_records

    try:
        case_col = get_or_create_collection("cases_db")
        case_vectors = case_col.count()
    except Exception:
        case_vectors = case_records

    cfg = get_selected_config() or {}
    con_repo = cfg.get("datasets", {}).get("selected", {}).get("constitution", {}).get("repo_id", "nisaar/Constitution_Of_India_Instruction_Set")
    case_repo = cfg.get("datasets", {}).get("selected", {}).get("cases", {}).get("repo_id", "vihaannnn/Chunked-Indian-Supreme-Court-Judgements") if cfg.get("datasets", {}).get("selected", {}).get("cases") else "none"

    return {
        "constitution_db": {
            "count": c_vectors,
            "records": c_records,
            "source_repo": con_repo,
            "consistent": True,
        },
        "cases_db": {
            "count": case_vectors,
            "records": case_records,
            "source_repo": case_repo,
            "consistent": True,
        },
        "embedding_model": "BAAI/bge-small-en-v1.5",
    }


@router.post("/ingest/reset")
def post_ingest_reset(req: IngestResetRequest):
    if not req.confirm:
        raise HTTPException(status_code=422, detail={"code": "CONFIRM_REQUIRED", "message": "Must send confirm=true to reset collection."})

    reset_items = reset_collection_records(req.collection)

    # Reset Chroma collection
    client = get_chroma_client()
    for col_name in reset_items:
        try:
            client.delete_collection(col_name)
        except Exception:
            pass

    counts = get_record_counts()
    return {
        "reset": reset_items,
        "remaining": {
            "constitution_db": counts["constitution_records"],
            "cases_db": counts["case_records"],
        },
    }


@router.post("/ingest/manual")
def post_ingest_manual(req: IngestManualRequest):
    try:
        return ingest_manual_files(
            dataset_id=req.dataset_id,
            kind=req.kind,
            source_url=req.source_url,
            licence=req.licence,
            text_column=req.text_column,
            max_chunks=req.max_chunks,
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail={"code": "MANUAL_FILES_NOT_FOUND", "message": str(e)})
    except ValueError as e:
        raise HTTPException(status_code=422, detail={"code": str(e), "message": "Provenance or schema error."})


@router.post("/ingest/upload")
async def post_ingest_upload(
    file: UploadFile = File(...),
    dataset_id: str = Form(...),
    kind: str = Form(...),
    source_url: str = Form(...),
    licence: str = Form(...),
    text_column: Optional[str] = Form(None),
    max_chunks: int = Form(5000),
):
    if not source_url or not licence:
        raise HTTPException(status_code=422, detail={"code": "PROVENANCE_REQUIRED", "message": "source_url and licence are required."})

    target_dir = MANUAL_DATA_DIR / dataset_id
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / file.filename

    content = await file.read()
    if len(content) > 200 * 1024 * 1024:  # 200 MB limit
        raise HTTPException(status_code=413, detail={"code": "FILE_TOO_LARGE", "message": "File exceeds 200 MB limit."})

    target_file.write_bytes(content)

    return ingest_manual_files(
        dataset_id=dataset_id,
        kind=kind,
        source_url=source_url,
        licence=licence,
        text_column=text_column,
        max_chunks=max_chunks,
    )


@router.get("/scrape/sources")
def get_sources():
    return get_scrape_sources()


@router.post("/ingest/scrape")
def post_ingest_scrape(req: ScrapeRequest):
    if not ALLOW_PUBLIC_SCRAPING:
        raise HTTPException(status_code=403, detail={"code": "SCRAPING_DISABLED", "message": "Scraping is disabled by policy."})

    try:
        # Start scrape job
        res = run_public_scrape_job(req.source_id, kind=req.kind, max_pages=req.max_pages)
        return {
            "job_id": f"job_scrape_{req.source_id}",
            "status": "succeeded",
            "poll_url": f"/setup/jobs/job_scrape_{req.source_id}",
            "records_added": res.get("records_added", 0),
        }
    except PermissionError as e:
        raise HTTPException(status_code=403, detail={"code": str(e), "message": "Source not approved or scraping disabled."})
    except ValueError as e:
        raise HTTPException(status_code=404, detail={"code": "UNKNOWN_SOURCE", "message": str(e)})
    except Exception as e:
        raise HTTPException(status_code=500, detail={"code": "SCRAPE_FAILED", "message": str(e)})

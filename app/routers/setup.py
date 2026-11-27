from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.setup.bootstrap import get_job, start_bootstrap_job
from app.setup.status import get_setup_status

router = APIRouter()


class BootstrapRequest(BaseModel):
    max_case_chunks: int = 2000
    max_constitution_rows: Optional[int] = None
    select_models: str = "auto"


@router.get("/setup/status")
def setup_status_endpoint():
    return get_setup_status()


@router.post("/setup/bootstrap", status_code=202)
def setup_bootstrap_endpoint(req: BootstrapRequest):
    if req.max_case_chunks < 1:
        raise HTTPException(status_code=422, detail={"code": "INVALID_PARAMS", "message": "max_case_chunks must be at least 1."})

    res = start_bootstrap_job(
        max_case_chunks=req.max_case_chunks,
        max_con_rows=req.max_constitution_rows,
    )
    if "error" in res:
        err = res["error"]
        raise HTTPException(status_code=409, detail=err)

    return res


@router.get("/setup/jobs/{job_id}")
def setup_job_status_endpoint(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail={"code": "JOB_NOT_FOUND", "message": f"Job {job_id} not found."})
    return job

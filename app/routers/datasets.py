from typing import Any, Dict
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.ingest.manual import get_manual_manifest_list
from app.selection.dataset_selector import (
    get_dataset_candidates_summary,
    get_selected_config,
    select_datasets,
)

router = APIRouter()


class DatasetSelectRequest(BaseModel):
    force_refresh: bool = False


@router.get("/datasets/candidates")
def get_candidates():
    return get_dataset_candidates_summary()


@router.post("/datasets/select")
def post_select_datasets(req: DatasetSelectRequest):
    try:
        res = select_datasets(force_refresh=req.force_refresh)
        return res
    except Exception as e:
        err_str = str(e)
        if "NO_ELIGIBLE_DATASET" in err_str:
            raise HTTPException(status_code=409, detail={"code": "NO_ELIGIBLE_DATASET", "message": err_str})
        raise HTTPException(status_code=500, detail={"code": "DATASET_SELECTION_FAILED", "message": err_str})


@router.get("/datasets/selected")
def get_selected():
    cfg = get_selected_config()
    if not cfg or "datasets" not in cfg:
        raise HTTPException(status_code=404, detail={"code": "NOT_SELECTED", "message": "Datasets not selected yet. Run POST /datasets/select first."})
    return cfg["datasets"]


@router.get("/datasets/manual-manifest")
def get_manifest():
    return get_manual_manifest_list()

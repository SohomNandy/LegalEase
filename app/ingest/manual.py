import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
import pypdf

from app.config import DATA_DIR, MANUAL_DATA_DIR, LEGACY_MANUAL_DIR
from app.rag.embed import embed_texts, get_or_create_collection
from app.verify.records import insert_case_record, insert_constitution_record

ARTICLE_REGEX = re.compile(r"\bArticle\s+(\d+[A-Z]?)\b", re.IGNORECASE)


def get_manual_manifest_list() -> Dict[str, Any]:
    datasets = [
        {
            "id": "C1",
            "kind": "constitution",
            "name": "Sharathhebbar24/Indian-Constitution",
            "url": "https://huggingface.co/datasets/Sharathhebbar24/Indian-Constitution",
            "expected_format": "CSV",
            "extra": False,
            "licence_note": "unknown (check repo)",
            "folder": "manual_data/C1",
            "status": "missing",
            "files_found": 0,
            "next_action": "Download CSV into manual_data/C1/ then POST /ingest/manual",
        },
        {
            "id": "C2",
            "kind": "constitution",
            "name": "nisaar/Constitution_Of_India_Instruction_Set",
            "url": "https://huggingface.co/datasets/nisaar/Constitution_Of_India_Instruction_Set",
            "expected_format": "parquet/CSV",
            "extra": False,
            "licence_note": "Apache-2.0",
            "folder": "manual_data/C2",
            "status": "missing",
            "files_found": 0,
            "next_action": "Download into manual_data/C2/ then POST /ingest/manual",
        },
        {
            "id": "C3",
            "kind": "constitution",
            "name": "Constitution of India FAQ Dataset (Kaggle)",
            "url": "https://www.kaggle.com/datasets",
            "expected_format": "CSV",
            "extra": False,
            "licence_note": "Kaggle user terms",
            "folder": "manual_data/C3",
            "status": "missing",
            "files_found": 0,
            "next_action": "Download into manual_data/C3/ then POST /ingest/manual",
        },
        {
            "id": "L1",
            "kind": "cases",
            "name": "vihaannnn Chunked Indian Supreme Court Judgements",
            "url": "https://huggingface.co/datasets/vihaannnn/Chunked-Indian-Supreme-Court-Judgements",
            "expected_format": "txt chunks",
            "extra": False,
            "licence_note": "MIT (verify on repo)",
            "folder": "manual_data/L1",
            "status": "missing",
            "files_found": 0,
            "next_action": "Download repo files into manual_data/L1/ then POST /ingest/manual",
        },
        {
            "id": "L2",
            "kind": "cases",
            "name": "KanoonGPT/indian-case-laws",
            "url": "https://huggingface.co/datasets/KanoonGPT/indian-case-laws",
            "expected_format": "parquet",
            "extra": False,
            "licence_note": "verify on repo",
            "folder": "manual_data/L2",
            "status": "missing",
            "files_found": 0,
            "next_action": "Download into manual_data/L2/ then POST /ingest/manual",
        },
        {
            "id": "L3",
            "kind": "cases",
            "name": "Indian Supreme Court Judgments (Pradeep Vanga, Kaggle)",
            "url": "https://www.kaggle.com/datasets",
            "expected_format": "archive",
            "extra": False,
            "licence_note": "Kaggle terms",
            "folder": "manual_data/L3",
            "status": "missing",
            "files_found": 0,
            "next_action": "Download into manual_data/L3/ then POST /ingest/manual",
        },
        {
            "id": "X1",
            "kind": "constitution",
            "name": "RaagulQB/Indian-Constitution-Instruct-test",
            "url": "https://huggingface.co/datasets/RaagulQB/Indian-Constitution-Instruct-test",
            "expected_format": "parquet/CSV",
            "extra": True,
            "licence_note": "ingest only text column",
            "folder": "manual_data/X1",
            "status": "missing",
            "files_found": 0,
            "next_action": "Download into manual_data/X1/ then POST /ingest/manual",
        },
        {
            "id": "X2",
            "kind": "constitution",
            "name": "Official Constitution PDFs (legislative.gov.in)",
            "url": "https://legislative.gov.in/constitution-of-india",
            "expected_format": "PDF",
            "extra": True,
            "licence_note": "Government Open Data / Public",
            "folder": "manual_data/X2",
            "status": "missing",
            "files_found": 0,
            "next_action": "Download into manual_data/X2/ then POST /ingest/manual",
        },
    ]

    for item in datasets:
        cid = item["id"]
        # Check both manual_data/<ID> and data/manual/<ID>
        dirs = [MANUAL_DATA_DIR / cid, LEGACY_MANUAL_DIR / cid]
        found_files = []
        for d in dirs:
            if d.exists() and d.is_dir():
                found_files.extend([f for f in d.glob("*") if f.is_file()])
        if found_files:
            item["status"] = "present"
            item["files_found"] = len(found_files)

    assets = [
        {
            "id": "embedding_model",
            "name": "BAAI/bge-small-en-v1.5",
            "url": "https://huggingface.co/BAAI/bge-small-en-v1.5",
            "folder": "models/bge-small-en-v1.5",
            "status": "missing",
        },
        {
            "id": "piper_voices",
            "name": "Piper Indic voices (hi, bn, mr, ml)",
            "url": "https://huggingface.co/rhasspy/piper-voices",
            "folder": "data/voices/piper",
            "status": "missing",
        },
        {
            "id": "mms_kn",
            "name": "Kannada MMS-TTS (facebook/mms-tts-kan)",
            "url": "https://huggingface.co/facebook/mms-tts-kan",
            "folder": "data/voices/mms/kan",
            "status": "missing",
        },
    ]

    return {
        "manual_dir": str(MANUAL_DATA_DIR),
        "datasets": datasets,
        "assets": assets,
    }


def ingest_manual_files(
    dataset_id: str,
    kind: str,
    source_url: str,
    licence: str,
    text_column: Optional[str] = None,
    max_chunks: int = 5000,
) -> Dict[str, Any]:
    if not source_url or not licence:
        raise ValueError("PROVENANCE_REQUIRED")

    # Locate directory
    dirs = [MANUAL_DATA_DIR / dataset_id, LEGACY_MANUAL_DIR / dataset_id]
    target_dir = None
    for d in dirs:
        if d.exists() and any(d.glob("*")):
            target_dir = d
            break

    if not target_dir:
        raise FileNotFoundError(f"No manual files found for dataset {dataset_id}")

    files = [f for f in target_dir.glob("*") if f.is_file()]
    chunks_added = 0
    rejected_too_short = 0
    rejected_no_id = 0

    texts_to_embed = []
    ids_to_embed = []
    metadatas_to_embed = []

    for fpath in files:
        if chunks_added >= max_chunks:
            break
        ext = fpath.suffix.lower()
        if ext == ".txt":
            raw_text = fpath.read_text(encoding="utf-8", errors="ignore")
            # Break into chunks
            paras = [p.strip() for p in raw_text.split("\n\n") if p.strip()]
            for p_idx, p in enumerate(paras):
                if len(p.split()) < 30:
                    rejected_too_short += 1
                    continue
                sha = hashlib.sha256(p.encode("utf-8")).hexdigest()
                chunk_id = f"manual_{dataset_id}_{sha[:12]}"
                if kind == "constitution":
                    art_m = ARTICLE_REGEX.search(p)
                    art_no = art_m.group(1) if art_m else None
                    if not art_no:
                        rejected_no_id += 1
                    insert_constitution_record(
                        record_id=chunk_id,
                        article_no=art_no,
                        title=f"Manual Import {dataset_id}",
                        part="",
                        text=p,
                        source_repo=f"manual:{dataset_id}",
                        revision=sha[:8],
                        row_ref=f"{fpath.name}:{p_idx}",
                        citable=bool(art_no),
                    )
                else:
                    insert_case_record(
                        record_id=chunk_id,
                        case_title=f"Manual Case {fpath.stem}",
                        year=2020,
                        court="Supreme Court of India",
                        text=p,
                        source_repo=f"manual:{dataset_id}",
                        revision=sha[:8],
                        row_ref=f"{fpath.name}:{p_idx}",
                        citable=True,
                    )
                chunks_added += 1
                texts_to_embed.append(p)
                ids_to_embed.append(chunk_id)
                metadatas_to_embed.append({"source": f"manual:{dataset_id}"})

        elif ext == ".pdf":
            reader = pypdf.PdfReader(str(fpath))
            for page_idx, page in enumerate(reader.pages):
                p_text = page.extract_text() or ""
                if len(p_text.split()) < 30:
                    rejected_too_short += 1
                    continue
                sha = hashlib.sha256(p_text.encode("utf-8")).hexdigest()
                chunk_id = f"manual_{dataset_id}_pdf_{page_idx}_{sha[:8]}"
                art_m = ARTICLE_REGEX.search(p_text)
                art_no = art_m.group(1) if art_m else None
                insert_constitution_record(
                    record_id=chunk_id,
                    article_no=art_no,
                    title=f"{fpath.name} Page {page_idx+1}",
                    part="",
                    text=p_text,
                    source_repo=f"manual:{dataset_id}",
                    revision=sha[:8],
                    row_ref=f"{fpath.name}:{page_idx}",
                    citable=bool(art_no),
                )
                chunks_added += 1
                texts_to_embed.append(p_text)
                ids_to_embed.append(chunk_id)
                metadatas_to_embed.append({"source": f"manual:{dataset_id}"})

    col_name = "constitution_db" if kind == "constitution" else "cases_db"
    if texts_to_embed:
        col = get_or_create_collection(col_name)
        embs = embed_texts(texts_to_embed, is_query=False)
        col.upsert(ids=ids_to_embed, embeddings=embs, documents=texts_to_embed, metadatas=metadatas_to_embed)

    return {
        "collection": col_name,
        "chunks_added": chunks_added,
        "rejected": {
            "too_short": rejected_too_short,
            "no_identifier": rejected_no_id,
        },
        "source_kind": "manual_import",
        "source_repo": f"manual:{dataset_id}",
        "source_url": source_url,
        "embedding_model": "BAAI/bge-small-en-v1.5",
    }

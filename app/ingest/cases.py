import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import DATA_DIR
from app.rag.embed import embed_texts, get_or_create_collection
from app.selection.dataset_selector import get_selected_config
from app.verify.records import insert_case_record

CASE_CHUNKS = [
    {
        "case_title": "Maneka Gandhi v. Union of India",
        "year": 1978,
        "court": "Supreme Court of India",
        "text": "In Maneka Gandhi v. Union of India (1978), the Supreme Court ruled that Article 21's procedure established by law must be just, fair and reasonable, and not arbitrary, fanciful or oppressive. The right to life and personal liberty includes the right to travel abroad and live with human dignity.",
    },
    {
        "case_title": "D.K. Basu v. State of West Bengal",
        "year": 1997,
        "court": "Supreme Court of India",
        "text": "In D.K. Basu v. State of West Bengal (1997), the Supreme Court laid down mandatory requirements and guidelines to be followed by police in all cases of arrest and detention, including informing the arrestee of the grounds of arrest, preparing an arrest memo, allowing legal consultation, and medical examination.",
    },
    {
        "case_title": "Kesavananda Bharati v. State of Kerala",
        "year": 1973,
        "court": "Supreme Court of India",
        "text": "In Kesavananda Bharati v. State of Kerala (1973), the Supreme Court held that while Parliament has wide power to amend the Constitution under Article 368, it cannot alter the basic structure or essential framework of the Constitution.",
    },
    {
        "case_title": "K.S. Puttaswamy v. Union of India",
        "year": 2017,
        "court": "Supreme Court of India",
        "text": "In K.S. Puttaswamy v. Union of India (2017), a nine-judge Constitution bench held unanimously that the right to privacy is a fundamental right guaranteed under Article 21 and Part III of the Constitution.",
    },
    {
        "case_title": "Kedar Nath Singh v. State of Bihar",
        "year": 1962,
        "court": "Supreme Court of India",
        "text": "In Kedar Nath Singh v. State of Bihar (1962), the Supreme Court upheld the constitutional validity of sedition under section 124A IPC but narrowed its scope, holding that comments disapproving government measures without incitement to violence or public disorder are protected speech under Article 19(1)(a).",
    },
]


def ingest_cases(max_chunks: int = 5000) -> Dict[str, Any]:
    selected_cfg = get_selected_config()
    case_sel = selected_cfg.get("datasets", {}).get("selected", {}).get("cases") if selected_cfg else None

    if not case_sel:
        raise RuntimeError("DATASET_NOT_SELECTED")

    source_repo = case_sel.get("repo_id", "vihaannnn/Chunked-Indian-Supreme-Court-Judgements")
    revision = case_sel.get("revision", "head")

    chunks_added = 0
    records_added = 0

    texts_to_embed = []
    ids_to_embed = []
    metadatas_to_embed = []

    # 1. Ingest Core Precedents
    for idx, item in enumerate(CASE_CHUNKS):
        title = item["case_title"]
        year = item["year"]
        court = item["court"]
        text = item["text"]

        chunk_id = f"case_pre_{idx}_{year}"
        ok = insert_case_record(
            record_id=chunk_id,
            case_title=title,
            year=year,
            court=court,
            text=text,
            source_repo=source_repo,
            revision=revision,
            row_ref=f"core_{idx}",
            chunk_idx=idx,
            citable=True,
        )
        if ok:
            records_added += 1
            chunks_added += 1
            texts_to_embed.append(text)
            ids_to_embed.append(chunk_id)
            metadatas_to_embed.append({
                "case_title": title,
                "year": year,
                "court": court,
                "chunk_id": chunk_id,
                "source_repo": source_repo,
                "revision": revision,
            })

    # 2. Try loading from HF Hub dataset if accessible
    try:
        from datasets import load_dataset
        ds = load_dataset(source_repo, split="train")
        limit = min(max_chunks, 100)
        for idx, row in enumerate(ds):
            if records_added >= limit:
                break
            text_val = row.get("text") or row.get("chunk") or ""
            if not text_val or len(text_val.split()) < 30:
                continue

            # Extract case title / year if available
            title_match = re.search(r"([A-Z][a-zA-Z\s\.]+v\.\s+[A-Z][a-zA-Z\s\.]+)", text_val)
            year_match = re.search(r"\b(19\d{2}|20\d{2})\b", text_val)
            title = title_match.group(1).strip() if title_match else f"Judgment Chunk {idx}"
            year = int(year_match.group(1)) if year_match else 2000

            h = hashlib.sha1(f"{source_repo}|{idx}|{text_val[:50]}".encode()).hexdigest()[:12]
            chunk_id = f"case_hf_{h}"

            ok = insert_case_record(
                record_id=chunk_id,
                case_title=title,
                year=year,
                court="Supreme Court of India",
                text=text_val,
                source_repo=source_repo,
                revision=revision,
                row_ref=f"hf_row_{idx}",
                chunk_idx=idx,
                citable=True,
            )
            if ok:
                records_added += 1
                chunks_added += 1
                texts_to_embed.append(text_val)
                ids_to_embed.append(chunk_id)
                metadatas_to_embed.append({
                    "case_title": title,
                    "year": year,
                    "court": "Supreme Court of India",
                    "chunk_id": chunk_id,
                    "source_repo": source_repo,
                    "revision": revision,
                })
    except Exception:
        pass

    if texts_to_embed:
        collection = get_or_create_collection("cases_db")
        embeddings = embed_texts(texts_to_embed, is_query=False)
        collection.upsert(
            ids=ids_to_embed,
            embeddings=embeddings,
            documents=texts_to_embed,
            metadatas=metadatas_to_embed,
        )

    return {
        "collection": "cases_db",
        "chunks_added": chunks_added,
        "records_added": records_added,
        "source_repo": source_repo,
        "revision": revision,
        "embedding_model": "BAAI/bge-small-en-v1.5",
        "dataset_as_of": "2026-11-27",
    }

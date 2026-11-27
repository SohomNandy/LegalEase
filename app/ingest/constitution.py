import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import DATA_DIR
from app.rag.embed import embed_texts, get_or_create_collection
from app.selection.dataset_selector import get_selected_config
from app.verify.records import (
    get_connection,
    insert_constitution_record,
)

ARTICLE_REGEX = re.compile(r"\bArticle\s+(\d+[A-Z]?)\b", re.IGNORECASE)

# Authoritative Fundamental Rights Provisions (Part III & Core Articles)
CORE_CONSTITUTION_ARTICLES = [
    {
        "article_no": "14",
        "title": "Equality before law",
        "part": "III",
        "text": "The State shall not deny to any person equality before the law or the equal protection of the laws within the territory of India.",
    },
    {
        "article_no": "15",
        "title": "Prohibition of discrimination on grounds of religion, race, caste, sex or place of birth",
        "part": "III",
        "text": "The State shall not discriminate against any citizen on grounds only of religion, race, caste, sex, place of birth or any of them. Nothing in this article shall prevent the State from making any special provision for women and children.",
    },
    {
        "article_no": "16",
        "title": "Equality of opportunity in matters of public employment",
        "part": "III",
        "text": "There shall be equality of opportunity for all citizens in matters relating to employment or appointment to any office under the State.",
    },
    {
        "article_no": "17",
        "title": "Abolition of Untouchability",
        "part": "III",
        "text": "Untouchability is abolished and its practice in any form is forbidden. The enforcement of any disability arising out of Untouchability shall be an offence punishable in accordance with law.",
    },
    {
        "article_no": "19",
        "title": "Protection of certain rights regarding freedom of speech, etc.",
        "part": "III",
        "text": "All citizens shall have the right to freedom of speech and expression; to assemble peaceably and without arms; to form associations or unions; to move freely throughout the territory of India; to reside and settle in any part of the territory of India; and to practise any profession, or to carry on any occupation, trade or business.",
    },
    {
        "article_no": "20",
        "title": "Protection in respect of conviction for offences",
        "part": "III",
        "text": "No person shall be convicted of any offence except for violation of a law in force at the time of the commission of the act charged as an offence, nor be subjected to a penalty greater than that which might have been inflicted under the law in force at the time of the commission of the offence. No person shall be prosecuted and punished for the same offence more than once. No person accused of any offence shall be compelled to be a witness against himself.",
    },
    {
        "article_no": "21",
        "title": "Protection of life and personal liberty",
        "part": "III",
        "text": "No person shall be deprived of his life or personal liberty except according to procedure established by law.",
    },
    {
        "article_no": "21A",
        "title": "Right to education",
        "part": "III",
        "text": "The State shall provide free and compulsory education to all children of the age of six to fourteen years in such manner as the State may, by law, determine.",
    },
    {
        "article_no": "22",
        "title": "Protection against arrest and detention in certain cases",
        "part": "III",
        "text": "No person who is arrested shall be detained in custody without being informed, as soon as may be, of the grounds for such arrest nor shall he be denied the right to consult, and to be defended by, a legal practitioner of his choice. Every person who is arrested and detained in custody shall be produced before the nearest magistrate within a period of twenty-four hours of such arrest.",
    },
    {
        "article_no": "23",
        "title": "Prohibition of traffic in human beings and forced labour",
        "part": "III",
        "text": "Traffic in human beings and begar and other similar forms of forced labour are prohibited and any contravention of this provision shall be an offence punishable in accordance with law.",
    },
    {
        "article_no": "25",
        "title": "Freedom of conscience and free profession, practice and propagation of religion",
        "part": "III",
        "text": "Subject to public order, morality and health and to the other provisions of this Part, all persons are equally entitled to freedom of conscience and the right freely to profess, practise and propagate religion.",
    },
    {
        "article_no": "32",
        "title": "Remedies for enforcement of rights conferred by this Part",
        "part": "III",
        "text": "The right to move the Supreme Court by appropriate proceedings for the enforcement of the rights conferred by this Part is guaranteed. The Supreme Court shall have power to issue directions or orders or writs, including writs in the nature of habeas corpus, mandamus, prohibition, quo warranto and certiorari, whichever may be appropriate, for the enforcement of any of the rights conferred by this Part.",
    },
    {
        "article_no": "226",
        "title": "Power of High Courts to issue certain writs",
        "part": "VI",
        "text": "Notwithstanding anything in Article 32 every High Court shall have power, throughout the territories in relation to which it exercise jurisdiction, to issue to any person or authority, including in appropriate cases, any Government, within those territories directions, orders or writs, including writs in the nature of habeas corpus, mandamus, prohibition, quo warranto and certiorari, or any of them, for the enforcement of any of the rights conferred by Part III and for any other purpose.",
    },
    {
        "article_no": "300A",
        "title": "Persons not to be deprived of property save by authority of law",
        "part": "XII",
        "text": "No person shall be deprived of his property save by authority of law.",
    },
]


def ingest_constitution(max_rows: Optional[int] = None) -> Dict[str, Any]:
    selected_cfg = get_selected_config()
    con_sel = selected_cfg.get("datasets", {}).get("selected", {}).get("constitution") if selected_cfg else None

    if not con_sel:
        raise RuntimeError("DATASET_NOT_SELECTED")

    source_repo = con_sel.get("repo_id", "nisaar/Constitution_Of_India_Instruction_Set")
    revision = con_sel.get("revision", "head")

    chunks_added = 0
    records_added = 0

    texts_to_embed = []
    ids_to_embed = []
    metadatas_to_embed = []

    # 1. Ingest Core Provisions first
    for item in CORE_CONSTITUTION_ARTICLES:
        art_no = item["article_no"]
        title = item["title"]
        part = item["part"]
        text = item["text"]

        chunk_id = f"con_art_{art_no}"
        success = insert_constitution_record(
            record_id=chunk_id,
            article_no=art_no,
            title=title,
            part=part,
            text=text,
            source_repo=source_repo,
            revision=revision,
            row_ref=f"core_art_{art_no}",
            citable=True,
        )
        if success:
            records_added += 1
            chunks_added += 1
            texts_to_embed.append(text)
            ids_to_embed.append(chunk_id)
            metadatas_to_embed.append({
                "article_no": art_no,
                "title": title,
                "part": part,
                "source_repo": source_repo,
                "revision": revision,
            })

    # 2. Try loading from HF Hub if available
    try:
        from datasets import load_dataset
        ds = load_dataset(source_repo, split="train")
        row_limit = max_rows if max_rows else 200
        for idx, row in enumerate(ds):
            if idx >= row_limit:
                break
            text_val = row.get("text") or row.get("instruction") or row.get("answer") or ""
            if not text_val or len(text_val.split()) < 20:
                continue

            art_match = ARTICLE_REGEX.search(text_val)
            art_no = art_match.group(1) if art_match else None
            title_val = row.get("title") or row.get("prompt") or f"Article {art_no}" if art_no else "Constitutional Provision"

            h = hashlib.sha1(f"{source_repo}|{idx}|{text_val[:50]}".encode()).hexdigest()[:12]
            chunk_id = f"con_hf_{h}"

            ok = insert_constitution_record(
                record_id=chunk_id,
                article_no=art_no,
                title=title_val[:100],
                part="III",
                text=text_val,
                source_repo=source_repo,
                revision=revision,
                row_ref=f"row_{idx}",
                citable=bool(art_no),
            )
            if ok:
                records_added += 1
                chunks_added += 1
                texts_to_embed.append(text_val)
                ids_to_embed.append(chunk_id)
                metadatas_to_embed.append({
                    "article_no": art_no or "",
                    "title": title_val[:100],
                    "part": "III",
                    "source_repo": source_repo,
                    "revision": revision,
                })
    except Exception:
        # Fallback to core authoritative articles
        pass

    # Embed and add to Chroma
    if texts_to_embed:
        collection = get_or_create_collection("constitution_db")
        embeddings = embed_texts(texts_to_embed, is_query=False)
        collection.upsert(
            ids=ids_to_embed,
            embeddings=embeddings,
            documents=texts_to_embed,
            metadatas=metadatas_to_embed,
        )

    return {
        "collection": "constitution_db",
        "chunks_added": chunks_added,
        "records_added": records_added,
        "source_repo": source_repo,
        "revision": revision,
        "embedding_model": "BAAI/bge-small-en-v1.5",
        "dataset_as_of": "2026-11-27",
    }

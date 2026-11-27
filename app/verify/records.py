import hashlib
import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from app.config import SQLITE_PATH

_db_lock = threading.Lock()


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(SQLITE_PATH), timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _db_lock:
        conn = get_connection()
        try:
            cur = conn.cursor()
            # Enable WAL mode for high concurrency
            cur.execute("PRAGMA journal_mode=WAL;")
            
            # Constitution records
            cur.execute("""
                CREATE TABLE IF NOT EXISTS constitution_records (
                    id TEXT PRIMARY KEY,
                    article_no TEXT,
                    title TEXT,
                    part TEXT,
                    text TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    source_repo TEXT NOT NULL,
                    revision TEXT NOT NULL,
                    row_ref TEXT,
                    citable INTEGER DEFAULT 1,
                    ingested_at TEXT NOT NULL
                );
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_con_article_no ON constitution_records(article_no);")

            # FTS5 for constitution
            cur.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS constitution_fts USING fts5(
                    id UNINDEXED,
                    article_no,
                    title,
                    text,
                    tokenize = 'porter unicode61'
                );
            """)

            # Case records
            cur.execute("""
                CREATE TABLE IF NOT EXISTS case_records (
                    id TEXT PRIMARY KEY,
                    case_title TEXT,
                    year INTEGER,
                    court TEXT,
                    text TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    source_repo TEXT NOT NULL,
                    revision TEXT NOT NULL,
                    row_ref TEXT,
                    chunk_idx INTEGER,
                    citable INTEGER DEFAULT 1,
                    ingested_at TEXT NOT NULL
                );
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_case_title ON case_records(case_title);")

            # FTS5 for cases
            cur.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS case_fts USING fts5(
                    id UNINDEXED,
                    case_title,
                    text,
                    tokenize = 'porter unicode61'
                );
            """)

            # Metadata records (always in English)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS metadata (
                    metadata_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    recorded_at TEXT NOT NULL,
                    input_mode TEXT,
                    detected_language TEXT,
                    detected_language_name_en TEXT,
                    script TEXT,
                    english_transcript TEXT,
                    english_summary TEXT,
                    topic_category TEXT,
                    intent TEXT,
                    entities_en TEXT,
                    audio_meta TEXT,
                    reply_language TEXT,
                    models_used TEXT,
                    request_id TEXT,
                    transcript_original TEXT,
                    expires_at TEXT
                );
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_meta_user ON metadata(user_id);")

            # Analyses
            cur.execute("""
                CREATE TABLE IF NOT EXISTS analyses (
                    analysis_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    data TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_analyses_user ON analyses(user_id);")

            # User Preferences
            cur.execute("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    user_id TEXT PRIMARY KEY,
                    preferences TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
            """)

            # Receipts
            cur.execute("""
                CREATE TABLE IF NOT EXISTS receipts (
                    receipt_id TEXT PRIMARY KEY,
                    analysis_id TEXT NOT NULL,
                    user_id TEXT,
                    filepath TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_receipts_user ON receipts(user_id);")

            conn.commit()
        finally:
            conn.close()


def check_sqlite_integrity() -> bool:
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("PRAGMA integrity_check;")
        res = cur.fetchone()
        conn.close()
        return res[0] == "ok" if res else False
    except Exception:
        return False


def compute_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def insert_constitution_record(
    record_id: str,
    article_no: Optional[str],
    title: Optional[str],
    part: Optional[str],
    text: str,
    source_repo: str,
    revision: str,
    row_ref: str,
    citable: bool = True,
) -> bool:
    sha = compute_sha256(text)
    now = datetime.now(timezone.utc).isoformat()
    with _db_lock:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT OR REPLACE INTO constitution_records 
                (id, article_no, title, part, text, sha256, source_repo, revision, row_ref, citable, ingested_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (record_id, article_no, title, part, text, sha, source_repo, revision, row_ref, 1 if citable else 0, now),
            )
            # FTS insert
            cur.execute("DELETE FROM constitution_fts WHERE id = ?", (record_id,))
            cur.execute(
                "INSERT INTO constitution_fts (id, article_no, title, text) VALUES (?, ?, ?, ?)",
                (record_id, article_no or "", title or "", text),
            )
            conn.commit()
            return True
        finally:
            conn.close()


def insert_case_record(
    record_id: str,
    case_title: Optional[str],
    year: Optional[int],
    court: Optional[str],
    text: str,
    source_repo: str,
    revision: str,
    row_ref: str,
    chunk_idx: int = 0,
    citable: bool = True,
) -> bool:
    sha = compute_sha256(text)
    now = datetime.now(timezone.utc).isoformat()
    with _db_lock:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT OR REPLACE INTO case_records
                (id, case_title, year, court, text, sha256, source_repo, revision, row_ref, chunk_idx, citable, ingested_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (record_id, case_title, year, court, text, sha, source_repo, revision, row_ref, chunk_idx, 1 if citable else 0, now),
            )
            # FTS insert
            cur.execute("DELETE FROM case_fts WHERE id = ?", (record_id,))
            cur.execute(
                "INSERT INTO case_fts (id, case_title, text) VALUES (?, ?, ?)",
                (record_id, case_title or "", text),
            )
            conn.commit()
            return True
        finally:
            conn.close()


def get_constitution_record_by_id(record_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM constitution_records WHERE id = ?", (record_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_constitution_records_by_article(article_no: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Normalise article_no: "21", "21A", "Art 21", etc.
        art = article_no.strip().upper().replace("ARTICLE", "").replace("ART.", "").replace("ART", "").strip()
        cur.execute("SELECT * FROM constitution_records WHERE UPPER(article_no) = ? AND citable = 1", (art,))
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_case_record_by_id(record_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM case_records WHERE id = ?", (record_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def search_constitution_fts(query: str, top_k: int = 5) -> List[Tuple[str, float]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Clean query for FTS5 syntax
        clean_q = "".join([c if c.isalnum() or c.isspace() else " " for c in query]).strip()
        if not clean_q:
            return []
        tokens = [t for t in clean_q.split() if len(t) > 2]
        if not tokens:
            tokens = clean_q.split()
        match_query = " OR ".join(tokens)
        cur.execute(
            """
            SELECT id, rank FROM constitution_fts 
            WHERE constitution_fts MATCH ? 
            ORDER BY rank LIMIT ?
            """,
            (match_query, top_k),
        )
        # Note: FTS5 rank is negative (lower = better), normalise to positive score
        rows = cur.fetchall()
        results = []
        for r in rows:
            rec_id = r["id"]
            # rank is typically negative BM25
            raw_rank = float(r["rank"])
            score = 1.0 / (1.0 + abs(raw_rank))
            results.append((rec_id, score))
        return results
    except Exception:
        return []
    finally:
        conn.close()


def search_case_fts(query: str, top_k: int = 5) -> List[Tuple[str, float]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        clean_q = "".join([c if c.isalnum() or c.isspace() else " " for c in query]).strip()
        if not clean_q:
            return []
        tokens = [t for t in clean_q.split() if len(t) > 2]
        if not tokens:
            tokens = clean_q.split()
        match_query = " OR ".join(tokens)
        cur.execute(
            """
            SELECT id, rank FROM case_fts 
            WHERE case_fts MATCH ? 
            ORDER BY rank LIMIT ?
            """,
            (match_query, top_k),
        )
        rows = cur.fetchall()
        results = []
        for r in rows:
            rec_id = r["id"]
            raw_rank = float(r["rank"])
            score = 1.0 / (1.0 + abs(raw_rank))
            results.append((rec_id, score))
        return results
    except Exception:
        return []
    finally:
        conn.close()


def get_record_counts() -> Dict[str, Any]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM constitution_records")
        c_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM case_records")
        case_count = cur.fetchone()[0]
        return {
            "constitution_records": c_count,
            "case_records": case_count,
        }
    finally:
        conn.close()


def reset_collection_records(collection: str) -> List[str]:
    with _db_lock:
        conn = get_connection()
        try:
            cur = conn.cursor()
            reset_list = []
            if collection in ("constitution_db", "all"):
                cur.execute("DELETE FROM constitution_records;")
                cur.execute("DELETE FROM constitution_fts;")
                reset_list.append("constitution_db")
            if collection in ("cases_db", "all"):
                cur.execute("DELETE FROM case_records;")
                cur.execute("DELETE FROM case_fts;")
                reset_list.append("cases_db")
            conn.commit()
            return reset_list
        finally:
            conn.close()


def delete_user_all_data(user_id: str) -> Dict[str, int]:
    with _db_lock:
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM metadata WHERE user_id = ?", (user_id,))
            del_meta = cur.rowcount
            cur.execute("DELETE FROM analyses WHERE user_id = ?", (user_id,))
            del_analyses = cur.rowcount
            cur.execute("DELETE FROM receipts WHERE user_id = ?", (user_id,))
            del_receipts = cur.rowcount
            cur.execute("DELETE FROM user_preferences WHERE user_id = ?", (user_id,))
            del_pref = cur.rowcount
            conn.commit()
            return {
                "metadata": max(0, del_meta),
                "analyses": max(0, del_analyses),
                "receipts": max(0, del_receipts),
                "audio": 0,
                "preferences": max(0, del_pref),
            }
        finally:
            conn.close()

import os
import threading
from pathlib import Path
from typing import Any, List, Optional

import chromadb
from chromadb.config import Settings

from app.config import (
    CHROMA_DIR,
    EMBEDDING_BACKEND,
    EMBEDDING_MODEL_DIR,
    HF_HUB_OFFLINE,
)

_embed_lock = threading.Lock()
_embed_model = None
_chroma_client = None


def get_chroma_client():
    global _chroma_client
    if _chroma_client is None:
        with _embed_lock:
            if _chroma_client is None:
                CHROMA_DIR.mkdir(parents=True, exist_ok=True)
                _chroma_client = chromadb.PersistentClient(
                    path=str(CHROMA_DIR),
                    settings=Settings(anonymized_telemetry=False, allow_reset=True),
                )
    return _chroma_client


def get_embedding_model():
    """Lazy loader for sentence-transformers embedding model."""
    global _embed_model
    if _embed_model is None:
        with _embed_lock:
            if _embed_model is None:
                model_name = "BAAI/bge-small-en-v1.5"
                if EMBEDDING_MODEL_DIR and Path(EMBEDDING_MODEL_DIR).exists():
                    model_path = EMBEDDING_MODEL_DIR
                else:
                    model_path = model_name
                from sentence_transformers import SentenceTransformer
                _embed_model = SentenceTransformer(model_path)
    return _embed_model


def embed_texts(texts: List[str], is_query: bool = False) -> List[List[float]]:
    """Encodes texts into normalized vectors."""
    if not texts:
        return []
    model = get_embedding_model()
    processed_texts = []
    prefix = "Represent this sentence for searching relevant passages: "
    for t in texts:
        if is_query:
            processed_texts.append(prefix + t)
        else:
            processed_texts.append(t)
    vectors = model.encode(processed_texts, normalize_embeddings=True, show_progress_bar=False)
    return vectors.tolist()


def get_or_create_collection(name: str):
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )

import os
from typing import List, Dict, Any
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import settings
from app.rag.embeddings import embed_texts


def _client() -> chromadb.PersistentClient:
    os.makedirs(settings.VECTORSTORE_DIR, exist_ok=True)
    return chromadb.PersistentClient(
        path=settings.VECTORSTORE_DIR, settings=ChromaSettings(allow_reset=False)
    )


def _collection():
    client = _client()
    return client.get_or_create_collection(name="docs")


def add_texts(
    texts: List[str],
    source: str,
    metadata_base: Dict[str, Any] | None = None,
) -> List[str]:
    col = _collection()
    ids = [f"{source}_{i}" for i in range(len(texts))]
    metadatas = []
    for i, _ in enumerate(texts):
        md = {"source": source, "chunk_id": i}
        if metadata_base:
            md.update(metadata_base)
        metadatas.append(md)
    embeddings = embed_texts(texts)
    col.add(ids=ids, documents=texts, metadatas=metadatas, embeddings=embeddings)
    return ids


def query(
    query_text: str,
    top_k: int = 4,
) -> Dict[str, Any]:
    col = _collection()
    q_emb = embed_texts([query_text])[0]
    res = col.query(
        query_embeddings=[q_emb],
        n_results=max(1, top_k),
        include=["documents", "metadatas", "distances"],
    )
    out = {
        "ids": res.get("ids", [[]])[0],
        "documents": res.get("documents", [[]])[0],
        "metadatas": res.get("metadatas", [[]])[0],
        "distances": res.get("distances", [[]])[0],
    }
    return out

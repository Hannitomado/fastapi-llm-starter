from typing import List, Tuple, Dict, Any
from app.rag.vectorstore import query as vs_query


def retrieve(
    query_text: str, top_k: int = 4
) -> List[Tuple[str, Dict[str, Any], float]]:
    """
    Retrieves a list of (chunk_text, metadata, score).
    """
    res = vs_query(query_text, top_k=top_k)
    docs = res["documents"]
    mds = res["metadatas"]
    dists = res["distances"]

    out: List[Tuple[str, Dict[str, Any], float]] = []
    for doc, md, dist in zip(docs, mds, dists):
        score = 1.0 / (1.0 + float(dist)) if dist is not None else 0.0
        out.append((doc, md, score))
    return out

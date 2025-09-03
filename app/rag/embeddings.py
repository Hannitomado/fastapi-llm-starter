from functools import lru_cache
from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer
from app.core.config import settings


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    return SentenceTransformer(settings.EMBEDDING_MODEL)


def embed_texts(texts: List[str]) -> List[List[float]]:
    model = get_model()
    vecs = model.encode(texts, normalize_embeddings=True)
    if isinstance(vecs, np.ndarray):
        return vecs.astype(float).tolist()
    return [list(map(float, v)) for v in vecs]

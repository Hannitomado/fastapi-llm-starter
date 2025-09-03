from typing import Dict, Any
from app.rag.splitter import split_text
from app.rag.vectorstore import add_texts


def ingest_text(
    source: str, raw_text: str, extra_meta: Dict[str, Any] | None = None
) -> int:
    """
    Splits text into chunks, embeds them, and stores them with a source label.
    Returns the number of chunks added.
    """
    chunks = split_text(raw_text)
    add_texts(chunks, source=source, metadata_base=extra_meta or {})
    return len(chunks)

from typing import List


def split_paragraphs(text: str) -> List[str]:
    """Normalize newlines and split on blank lines"""
    paras = [p.strip() for p in text.replace("\r\n", "\n").split("\n\n")]
    return [p for p in paras if p]


def chunk_by_length(
    text: str,
    max_chars: int = 800,
    overlap: int = 120,
) -> List[str]:
    """
    Simple character-based chunking with overlap.
    """
    text = " ".join(text.split())  # normalize whitespace
    if len(text) <= max_chars:
        return [text]

    chunks: List[str] = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


def split_text(text: str) -> List[str]:
    """
    Splits into paragraphs first, then chunk long paragraphs.
    """
    out: List[str] = []
    for para in split_paragraphs(text):
        out.extend(chunk_by_length(para))
    return out

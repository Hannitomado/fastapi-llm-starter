from typing import Optional
from pydantic import BaseModel


class RagQueryRequest(BaseModel):
    query: str
    top_k: int = 4


class RagAnswer(BaseModel):
    answer: str
    citations: list[str]


class IngestRequest(BaseModel):
    url: Optional[str] = None
    text: Optional[str] = None

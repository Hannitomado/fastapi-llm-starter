# app/api/v1/routes_rag.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.dependencies import require_api_key
from app.rag.ingest import ingest_text
from app.rag.pipeline import rag_answer

router = APIRouter()


class IngestRequest(BaseModel):
    source: str
    text: str


@router.post("/ingest", dependencies=[Depends(require_api_key)])
def rag_ingest(req: IngestRequest) -> dict:
    src = req.source.strip()
    txt = req.text.strip()
    if not src:
        raise HTTPException(status_code=400, detail="Missing source.")
    if not txt:
        raise HTTPException(status_code=400, detail="Missing text.")
    n = ingest_text(source=src, raw_text=txt)
    return {"status": "ok", "chunks_added": n, "source": src}


class RagQueryRequest(BaseModel):
    query: str
    top_k: int = 4


class RagAnswer(BaseModel):
    answer: str
    citations: list[str]


@router.post("/query", response_model=RagAnswer)
def rag_query(req: RagQueryRequest) -> RagAnswer:
    q = req.query.strip()
    if not q:
        raise HTTPException(status_code=400, detail="Query is empty.")
    res = rag_answer(q, top_k=req.top_k)
    return RagAnswer(answer=str(res["answer"]), citations=res["citations"])  # type: ignore

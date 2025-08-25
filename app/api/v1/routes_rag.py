# app/api/v1/routes_rag.py
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class RagQuery(BaseModel):
    query: str
    top_k: int = 3


@router.post("/v1/rag/query")
def rag_query(body: RagQuery):
    return {"answer": "RAG not implemented yet.", "citations": []}

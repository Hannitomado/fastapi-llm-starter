# app/api/v1/routes_health.py
from fastapi import APIRouter
from app.llm.client import llm_ready

router = APIRouter()


@router.get("")
def health():
    return {"status": "ok", "llm": "up" if llm_ready() else "down"}

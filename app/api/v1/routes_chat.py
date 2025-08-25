# app/api/v1/routes_chat.py
from fastapi import APIRouter
from pydantic import BaseModel
from app.llm.client import llm_chat

router = APIRouter()


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatBody(BaseModel):
    system: str | None = "You are helpful."
    messages: list[ChatMessage]


@router.post("/v1/chat")
def chat(body: ChatBody):
    reply = llm_chat(body.system or "", [m.model_dump() for m in body.messages])
    return {"reply": reply}

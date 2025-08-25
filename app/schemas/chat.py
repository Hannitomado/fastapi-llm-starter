from typing import List, Literal, Optional
from pydantic import BaseModel

Role = Literal["system", "user", "assistant"]


class Message(BaseModel):
    role: Role
    content: str


class ChatRequest(BaseModel):
    system: Optional[str] = None
    messages: List[Message]


class ChatResponse(BaseModel):
    reply: str

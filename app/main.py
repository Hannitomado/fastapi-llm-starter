# app/main.py
from fastapi import FastAPI
from app.api.v1.routes_health import router as health_router
from app.api.v1.routes_chat import router as chat_router
from app.api.v1.routes_rag import router as rag_router
from app.core.middleware import RequestIDMiddleware

app = FastAPI()

app.add_middleware(RequestIDMiddleware)
app.include_router(health_router)
app.include_router(chat_router)
app.include_router(rag_router)

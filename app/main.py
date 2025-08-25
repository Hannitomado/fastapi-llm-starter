# app/main.py
from fastapi import FastAPI

# Routers
from app.api.v1.routes_health import router as health_router
from app.api.v1.routes_chat import router as chat_router
from app.api.v1.routes_rag import router as rag_router

# Core
from app.core.middleware import RequestIdMiddleware
from app.core.config import settings
from app.core.logger import get_logger

# Create the app
app = FastAPI(title="fastapi-llm-starter", version="0.1.0")

# Boot log
log = get_logger(__name__)
log.info(
    f"Boot: provider={settings.LLM_PROVIDER}, model={settings.LLM_MODEL}, base={getattr(settings, 'LLM_BASE_URL', '')}"
)

# Middleware
app.add_middleware(RequestIdMiddleware)

# Routers
app.include_router(health_router, prefix="/health", tags=["health"])
app.include_router(chat_router, prefix="/v1/chat", tags=["chat"])
app.include_router(rag_router, prefix="/v1/rag", tags=["rag"])

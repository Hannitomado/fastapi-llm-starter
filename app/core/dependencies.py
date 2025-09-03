from fastapi import Header, HTTPException, status
from app.core.config import settings


def require_api_key(x_api_key: str = Header(...)):
    if x_api_key != settings.RAG_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Key",
        )
    return True

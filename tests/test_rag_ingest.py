from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings

client = TestClient(app)


def test_ingest_rejects_without_key():
    r = client.post("/v1/rag/ingest", json={"source": "s", "text": "hello"})
    assert r.status_code == 401


def test_ingest_accepts_with_key():
    r = client.post(
        "/v1/rag/ingest",
        headers={"X-API-KEY": settings.RAG_API_KEY},
        json={"source": "s", "text": "hello"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["chunks_added"] >= 1

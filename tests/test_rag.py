from fastapi.testclient import TestClient
from app.main import app


def test_rag_query_stub():
    client = TestClient(app)
    r = client.post("/v1/rag/query", json={"query": "hello", "top_k": 3})
    assert r.status_code == 200
    j = r.json()
    assert j["answer"] == "RAG not implemented yet."
    assert isinstance(j["citations"], list)

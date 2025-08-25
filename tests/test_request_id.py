from fastapi.testclient import TestClient
from app.main import app


def test_request_id_is_generated_when_missing():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200
    assert "X-Request-ID" in r.headers
    assert r.headers["X-Request-ID"] != ""


def test_request_id_is_propagated_when_present():
    client = TestClient(app)
    r = client.get("/health", headers={"X-Request-ID": "demo-123"})
    assert r.status_code == 200
    assert r.headers["X-Request-ID"] == "demo-123"

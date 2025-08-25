import os
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.mark.skipif(not os.getenv("OPENAI_API_KEY"), reason="No API key set")
def test_chat_smoke():
    client = TestClient(app)
    payload = {
        "system": "You are helpful.",
        "messages": [{"role": "user", "content": "Say hi in one word."}],
    }
    r = client.post("/v1/chat", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert "reply" in data and isinstance(data["reply"], str)

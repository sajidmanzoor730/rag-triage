from fastapi.testclient import TestClient
from triage.api import app
from triage.agent import investigate

def test_bounded_agent():
    result = investigate("mkdir missing directory", "An alien invented Python.")
    assert result["status"] == "unverified"
    assert sum(s.get("tool") == "retrieve" for s in result["steps"]) == 2
    assert result["steps"][-1]["decision"] == "stop"
    assert result["requires_human_review"]

def test_conversation(tmp_path, monkeypatch):
    monkeypatch.setenv("TRIAGE_DB", str(tmp_path / "chat.db"))
    monkeypatch.delenv("TRIAGE_ADMIN_TOKEN", raising=False)
    monkeypatch.delenv("TRIAGE_VIEWER_TOKEN", raising=False)
    client = TestClient(app)
    response = client.post("/api/chat", json={"diagnosis": {"query": "mkdir missing directory", "answer": "With parents=True, missing parent directories are created."}})
    assert response.status_code == 200
    body = response.json()
    assert body["diagnosis"]["status"] == "supported"
    session = body["session_id"]
    for message in ["why", "sources", "next", "retry"]:
        r = client.post("/api/chat", json={"session_id": session, "message": message})
        assert r.status_code == 200
        assert r.json()["diagnosis"]["status"] == "supported"
    assert client.post("/api/chat", json={"session_id": "unknown", "message": "why"}).status_code == 404

def test_semantic_opt_in_and_auth(monkeypatch):
    monkeypatch.setenv("TRIAGE_ADMIN_TOKEN", "test-admin")
    monkeypatch.setenv("TRIAGE_VIEWER_TOKEN", "test-viewer")
    monkeypatch.delenv("TRIAGE_ENABLE_SEMANTIC", raising=False)
    c = TestClient(app)
    data = {"query": "mkdir", "answer": "Path.mkdir creates a directory.", "mode": "semantic"}
    assert c.post("/api/diagnose", json=data, headers={"Authorization": "test-admin"}).status_code == 403
    assert c.post("/api/diagnose", json=data, headers={"Authorization": "Bearer test-viewer"}).status_code == 403
    assert c.post("/api/diagnose", json=data, headers={"Authorization": "Bearer test-admin"}).status_code == 503

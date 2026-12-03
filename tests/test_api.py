from fastapi.testclient import TestClient
from triage.api import app

def test_lifecycle(tmp_path, monkeypatch):
    monkeypatch.setenv("TRIAGE_DB", str(tmp_path / "test.db"))
    client = TestClient(app)
    assert client.get("/ready").status_code == 200
    payload = dict(query="reset", retrieved_ids=[0,-1], expected_ids=[0], corpus_size=1, latency_ms=20)
    response = client.post("/api/incidents", json=payload)
    assert response.status_code == 200
    incident = response.json()
    url = "/api/incidents/" + incident["id"]
    assert client.patch(url,json={"status":"resolved","note":"premature"}).status_code == 409
    assert client.patch(url,json={"status":"investigating","note":"reproduced"}).status_code == 200
    result = client.patch(url,json={"status":"resolved","note":"verified remediation"}).json()
    assert result["status"] == "resolved"
    assert len(result["history"]) == 2
    metrics = client.get("/api/metrics").json()
    assert metrics["simulated"]["queries"] == 1
    assert metrics["measured"]["queries"] == 0
    assert client.post("/api/incidents",json={}).status_code == 422

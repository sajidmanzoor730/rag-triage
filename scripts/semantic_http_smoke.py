"""Real HTTP smoke test; run only in model-enabled CI."""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import httpx

def main():
    with tempfile.TemporaryDirectory() as temp:
        env = dict(os.environ, TRIAGE_ENABLE_SEMANTIC="1", TRIAGE_DB=str(Path(temp)/"smoke.db"), TRIAGE_ADMIN_TOKEN="ci-smoke-only")
        with open(Path(temp)/"server.log", "w+") as log:
            proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "triage.api:app", "--host", "127.0.0.1", "--port", "8765"], env=env, stdout=log, stderr=log)
            rows = []
            try:
                with httpx.Client(base_url="http://127.0.0.1:8765", headers={"Authorization":"Bearer ci-smoke-only"}, timeout=600) as client:
                    for _ in range(100):
                        try:
                            if client.get("/ready", timeout=1).status_code == 200:
                                break
                        except httpx.RequestError:
                            pass
                        time.sleep(.2)
                    else:
                        raise RuntimeError("Server did not start")
                    def post(path, payload):
                        start = time.perf_counter()
                        r = client.post(path, json=payload)
                        elapsed = (time.perf_counter()-start)*1000
                        r.raise_for_status()
                        data = r.json()
                        rows.append({"endpoint":path, "elapsed_ms":elapsed, "response":data})
                        print(json.dumps(rows[-1]), flush=True)
                        return data
                    # Paraphrase forces the checker beyond exact match; confidence proves NLI scoring.
                    payload = {"query":"Path.mkdir missing parent directories parents=True", "answer":"Missing parent directories are created when parents=True is used.", "mode":"semantic"}
                    d = post("/api/diagnose", payload)
                    assert d["mode"] == "semantic"
                    assert d["status"] == "supported", d
                    assert any("confidence" in v for v in d["claims"]), d
                    assert d["evidence"]
                    chat = post("/api/chat", {"diagnosis":payload})
                    assert chat["diagnosis"]["status"] == "supported"
                    assert any("confidence" in v for v in chat["diagnosis"]["claims"])
                    for message in ("why","sources","retry"):
                        follow = post("/api/chat", {"session_id":chat["session_id"], "message":message})
                        assert follow["diagnosis"]["mode"] == "semantic"
                        assert follow["diagnosis"]["status"] == "supported"
                    out = Path("results/agent-http")
                    out.mkdir(parents=True, exist_ok=True)
                    (out/"run.json").write_text(json.dumps(rows, indent=2))
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                log.seek(0)
                print(log.read())
if __name__ == "__main__":
    main()

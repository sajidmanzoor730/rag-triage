import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4
from typing import Literal
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from triage.engine import diagnose, evaluate

app = FastAPI(title="RAG Triage", version="0.1.0")

class Trace(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    retrieved_ids: list[int] = Field(max_length=100)
    expected_ids: list[int] = Field(default_factory=list, max_length=100)
    corpus_size: int = Field(ge=0)
    latency_ms: float = Field(ge=0)
    budget_ms: float = Field(default=1000, gt=0)
    error: str = Field(default="", max_length=1000)
    context_echo: bool = False
    source: Literal["simulated", "measured"] = "simulated"

def db():
    conn = sqlite3.connect(os.getenv("TRIAGE_DB", "triage.db"))
    conn.execute("CREATE TABLE IF NOT EXISTS incidents (id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
    return conn

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/incidents")
def create(trace: Trace):
    data = trace.model_dump()
    record = {"id": str(uuid4()), "created_at": datetime.now(timezone.utc).isoformat(), "trace": data, "findings": diagnose(data)}
    with closing(db()) as conn, conn:
        conn.execute("INSERT INTO incidents VALUES (?, ?)", (record["id"], json.dumps(record)))
    return record

@app.get("/api/incidents")
def incidents():
    with closing(db()) as conn:
        return [json.loads(r[0]) for r in conn.execute("SELECT payload FROM incidents ORDER BY rowid DESC LIMIT 200")]

@app.get("/api/metrics")
def metrics():
    rows = incidents()
    return {s: evaluate([r["trace"] for r in rows if r["trace"]["source"] == s]) for s in ("simulated", "measured")}

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return Path(__file__).with_name("dashboard.html").read_text()

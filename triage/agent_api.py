import json
import os
from contextlib import closing
from uuid import uuid4
from typing import Literal
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from triage.auth import authorize
from triage.agent import investigate, reply

router = APIRouter()

class DiagnosisRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    answer: str = Field(max_length=4000)
    mode: Literal["baseline", "semantic"] = "baseline"

class ChatRequest(BaseModel):
    session_id: str | None = Field(default=None, max_length=36)
    message: str = Field(default="", max_length=500)
    diagnosis: DiagnosisRequest | None = None

def execute(query, answer, mode):
    if mode == "semantic" and os.getenv("TRIAGE_ENABLE_SEMANTIC") != "1":
        raise HTTPException(503, "Semantic mode is disabled; configure model dependencies and opt in.")
    try:
        return investigate(query, answer, mode)
    except Exception:
        raise HTTPException(503, "Diagnostic engine unavailable") from None

@router.post("/api/diagnose")
def diagnose_answer(body: DiagnosisRequest, request: Request):
    authorize(request, write=True)
    return execute(body.query, body.answer, body.mode)

@router.post("/api/chat")
def chat(body: ChatRequest, request: Request):
    from triage.api import db
    authorize(request, write=True)
    session_id = body.session_id or str(uuid4())
    with closing(db()) as conn, conn:
        conn.execute("CREATE TABLE IF NOT EXISTS agent_sessions (id TEXT PRIMARY KEY, payload TEXT NOT NULL, version INTEGER NOT NULL)")
        row = conn.execute("SELECT payload, version FROM agent_sessions WHERE id=?", (session_id,)).fetchone()
    if body.session_id and row is None:
        raise HTTPException(404, "Session not found")
    previous = json.loads(row[0]) if row else None
    if body.diagnosis:
        d = body.diagnosis
        result = execute(d.query, d.answer, d.mode)
        output = {"reply": result["recommendation"], "diagnosis": result}
    elif body.message.strip().lower() == "retry" and previous:
        result = execute(previous["query"], previous["answer"], previous["mode"])
        output = {"reply": result["recommendation"], "diagnosis": result}
    else:
        output = reply(body.message, previous)
    with closing(db()) as conn, conn:
        payload = json.dumps(output["diagnosis"])
        if row:
            updated = conn.execute("UPDATE agent_sessions SET payload=?, version=version+1 WHERE id=? AND version=?", (payload, session_id, row[1]))
            if updated.rowcount != 1:
                raise HTTPException(409, "Concurrent session update; retry")
        else:
            conn.execute("INSERT INTO agent_sessions VALUES (?, ?, 1)", (session_id, payload))
    return {"session_id": session_id, **output}

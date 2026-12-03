"""Bounded diagnostic tool orchestration, not an autonomous LLM planner."""
import json
import re
from functools import lru_cache
from pathlib import Path
from threading import Lock
from src.retrieve import retrieve
from src.check import check

_model_lock = Lock()

@lru_cache(maxsize=1)
def corpus():
    return json.loads((Path(__file__).resolve().parents[1] / "data/documents.json").read_text())

@lru_cache(maxsize=1)
def models():
    from src.hybrid import HybridRetriever
    from src.semantic import SemanticChecker
    return HybridRetriever(corpus()), SemanticChecker()

def classify_live(verdicts):
    # No gold relevance labels at inference time.
    if not verdicts:
        return "empty_answer"
    if any(v["verdict"] == "contradicted" for v in verdicts):
        return "contradicted"
    if any(v["verdict"] == "unsupported" for v in verdicts):
        return "unverified"
    return "supported"

def investigate(query, answer, mode="baseline"):
    trace = []
    def run(k):
        if mode == "semantic":
            with _model_lock:
                retriever, checker = models()
                docs = retriever.retrieve(query, k)
                verdicts = [checker.check(s, docs) for s in re.split(r"(?<=[.!?])\\s+", answer.strip()) if s]
        else:
            docs = retrieve(query, corpus(), k)
            verdicts = check(answer, docs)
        trace.extend([{"tool": "retrieve", "k": k, "document_ids": [d["id"] for d in docs]},
                      {"tool": "verify", "claim_count": len(verdicts), "mode": mode}])
        return docs, verdicts
    docs, verdicts = run(3)
    if classify_live(verdicts) == "unverified" and len(corpus()) > 3:
        trace.append({"decision": "expand_evidence", "reason": "At least one claim remains unsupported"})
        docs, verdicts = run(min(6, len(corpus())))
    status = classify_live(verdicts)
    actions = {"empty_answer": "Supply the answer to investigate.",
               "contradicted": "Review contradictory evidence before regenerating.",
               "unverified": "Abstain or inspect corpus coverage; retrieval failure is not proven.",
               "supported": "Retrieved evidence supports the checked claims; review sources."}
    trace.append({"decision": "stop", "status": status})
    return {"query": query, "answer": answer, "mode": mode, "status": status,
            "claims": verdicts, "evidence": docs, "steps": trace,
            "recommendation": actions[status], "requires_human_review": status != "supported"}

def reply(message, previous=None, mode="baseline"):
    """Explicit conversational intents; no invented generative model."""
    msg = message.strip()
    if msg.lower() in {"why", "why?", "sources", "sources?", "next", "next?", "retry"}:
        if not previous:
            return {"reply": "Start with a question and answer to diagnose.", "diagnosis": None}
        intent = msg.lower().rstrip("?")
        if intent == "retry":
            result = investigate(previous["query"], previous["answer"], mode)
            return {"reply": result["recommendation"], "diagnosis": result}
        if intent == "sources":
            return {"reply": "\n".join(d["source"] for d in previous["evidence"]) or "No evidence retrieved.", "diagnosis": previous}
        if intent == "why":
            return {"reply": "; ".join(v["sentence"] + ": " + v["verdict"] for v in previous["claims"]) or "No answer claims.", "diagnosis": previous}
        return {"reply": previous["recommendation"], "diagnosis": previous}
    return {"reply": "Submit a question and answer using the diagnose action. Then ask why, sources, next or retry.", "diagnosis": previous}

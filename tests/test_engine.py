from triage.engine import diagnose, evaluate

def trace(**kwargs):
    return dict(query="reset", retrieved_ids=[0], expected_ids=[0], corpus_size=3, latency_ms=20, budget_ms=1000, error="", context_echo=False) | kwargs

def test_healthy():
    assert diagnose(trace()) == []

def test_invalid_index():
    assert diagnose(trace(retrieved_ids=[0,-1]))[0]["code"] == "INVALID_INDEX"

def test_generation_stub():
    assert diagnose(trace(context_echo=True))[0]["code"] == "GENERATION_STUB"

def test_retrieval_miss():
    assert diagnose(trace(retrieved_ids=[1]))[0]["code"] == "RETRIEVAL_MISS"

def test_metrics():
    assert evaluate([trace(retrieved_ids=[1,0])]) == {"queries":1,"recall_at_k":1.0,"mrr":0.5}

def test_empty():
    assert evaluate([])["mrr"] is None

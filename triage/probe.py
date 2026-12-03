"""Execute a trusted local target and emit reproducible retrieval evidence."""
import argparse
import importlib.util
import json
import time
from pathlib import Path
import numpy as np
from triage.engine import diagnose, evaluate

def run(target):
    spec = importlib.util.spec_from_file_location("target_rag", Path(target)/"rag.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rag = module.rag
    cases = [("I lost my two factor authentication", [0]), ("How do I verify my identity?", [1]), ("What are Coinbase charges?", [2])]
    traces = []
    for query, expected in cases:
        start = time.perf_counter()
        trace = dict(query=query, expected_ids=expected, retrieved_ids=[], corpus_size=len(rag.docs), latency_ms=0, budget_ms=1000, error="", context_echo=False, source="measured")
        distances = []
        try:
            embedding = np.asarray(rag.model.encode([query]), dtype="float32")
            scores, ids = rag.index.search(embedding, 3)
            trace["retrieved_ids"] = ids[0].tolist()
            distances = scores[0].tolist()
            trace["context_echo"] = rag.generate_response(query).startswith("Based on help center:")
        except Exception as exc:
            trace["error"] = type(exc).__name__
        trace["latency_ms"] = (time.perf_counter()-start)*1000
        traces.append(trace)
        print(json.dumps({"trace": trace, "distances": distances, "findings": diagnose(trace)}))
    print(json.dumps({"metrics": evaluate(traces)}))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    run(parser.parse_args().target)

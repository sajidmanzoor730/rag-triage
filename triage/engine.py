from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    evidence: str
    remediation: str

def diagnose(trace):
    findings = []
    def add(code, severity, evidence, remediation):
        findings.append(asdict(Finding(code, severity, evidence, remediation)))
    ids = trace["retrieved_ids"]
    expected = set(trace["expected_ids"])
    if trace["error"]:
        add("PIPELINE_ERROR", "P1", trace["error"], "Inspect exception and index initialization.")
    if any(i < 0 or i >= trace["corpus_size"] for i in ids):
        add("INVALID_INDEX", "P1", "Out-of-range document ID", "Clamp k to corpus size and reject invalid IDs.")
    if expected and not expected.intersection(ids):
        add("RETRIEVAL_MISS", "P2", "No labeled relevant document retrieved", "Inspect corpus coverage and embedding rankings.")
    if trace["context_echo"]:
        add("GENERATION_STUB", "P2", "Response echoes context and query", "Implement a grounded generation adapter.")
    if trace["latency_ms"] > trace["budget_ms"]:
        add("LATENCY_BUDGET", "P3", "Measured latency exceeds configured budget", "Profile embedding and retrieval separately.")
    return findings

def evaluate(traces):
    labeled = [t for t in traces if t["expected_ids"]]
    if not labeled:
        return {"queries": 0, "recall_at_k": None, "mrr": None}
    recalls, ranks = [], []
    for t in labeled:
        expected = set(t["expected_ids"])
        valid = [i for i in t["retrieved_ids"] if 0 <= i < t["corpus_size"]]
        recalls.append(len(expected.intersection(valid)) / len(expected))
        ranks.append(next((1/(j+1) for j,i in enumerate(t["retrieved_ids"]) if i in expected and 0 <= i < t["corpus_size"]), 0))
    return {"queries": len(labeled), "recall_at_k": sum(recalls)/len(labeled), "mrr": sum(ranks)/len(labeled)}

def classify(chunks, verdicts, relevant):
    if not verdicts: return "empty_answer","No answer sentences","Inspect generation output."
    if not set(relevant).intersection(d["id"] for d in chunks): return "retrieval_miss","Relevant evidence absent","Improve retrieval or corpus coverage."
    if any(v["verdict"]=="contradicted" for v in verdicts): return "contradicted","Answer negates evidence","Regenerate using evidence."
    if any(v["verdict"]=="unsupported" for v in verdicts): return "unsupported","Claim not verified by retrieved evidence","Abstain or retrieve stronger evidence."
    return "healthy","All claims match evidence","No remediation required."

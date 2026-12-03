# Evaluation methodology

The 30 bundled cases are controlled fixtures, not independent production incidents. Exact-match checks are a deterministic baseline. Optional hybrid retrieval and NLI modules require model downloads and separate validation. Evaluate on held-out paraphrases, numerical contradictions, negation, conflicting evidence and unanswerable questions before claiming generalization.

Report per-class precision, recall, F1, confusion matrix, latency and all misses. Record model revision, corpus revision, hardware and thresholds. Gold relevance IDs are evaluation-only inputs; without them retrieval misses cannot be established with certainty.

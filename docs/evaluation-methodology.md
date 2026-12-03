# Evaluation methodology

The 30 bundled cases are controlled fixtures, not independent production incidents. Exact-match checks are a deterministic baseline. Optional hybrid retrieval and NLI modules require model downloads and separate validation. Evaluate on held-out paraphrases, numerical contradictions, negation, conflicting evidence and unanswerable questions before claiming generalization.

Report per-class precision, recall, F1, confusion matrix, latency and all misses. Record model revision, corpus revision, hardware and thresholds. Gold relevance IDs are evaluation-only inputs; without them retrieval misses cannot be established with certainty.

## Separate-corpus evaluation

The 20 newly authored cases and six different Python documentation summaries are frozen separately from the 30 development cases. They include four intentionally absent-source cases (corpus coverage failures). No checker changes were made using these cases before the initial evaluation. This is a new authored holdout, not an independently collected or third-party benchmark. Run both modes with --split heldout. CI publishes accuracy, hit@3, MRR, case latency, per-class metrics and individual predictions. Latency excludes model initialization and is environment-specific.

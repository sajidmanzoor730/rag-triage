# RAG Triage

RAG answers can fail because retrieval misses relevant evidence or generation makes unsupported claims.
RAG Triage separates these failures and suggests actionable fixes.

## Sample diagnosis
Illustrative output: query "Activation is optional"; retrieved d5, score 1.0, source https://docs.python.org/3/library/venv.html; answer "It is false that Activation is optional." → contradicted; fix: regenerate using evidence.

## Quick start
```sh
pip install -r requirements.txt
python -m src.run
```

## How it works
1. Retrieve ranked chunks and source URLs.
2. Check each answer sentence against retrieved evidence.
3. Classify the failure and recommend a fix.
4. Evaluate against labeled cases and write results.

```mermaid
flowchart LR
 Q[Question] --> R[Retrieve]
 R --> C[Check sentences]
 C --> F[Classify]
 F --> E[Evaluate and report]
```

## Failure categories
| Category | Example |
|---|---|
| healthy | Answer matches evidence |
| unsupported | Unrelated claim |
| contradicted | Explicit negation of evidence |
| retrieval_miss | Relevant document absent |
| empty_answer | No generated text |

## Results
30 labeled synthetic cases are included. Run the quick-start command to generate results/run.json and results/summary.md with the correct count, misses and confusion matrix. No verified score is claimed before execution.

## Limits
Small corpus of authored summaries linked to public Python documentation. Lexical retrieval and exact sentence matching are heuristics, not semantic entailment. Contradiction detection handles explicit negation only. Labels are available for offline evaluation, not production inference. The separate actual target uses a local embedding model and a generation stub.

## Next steps
Compare lexical and semantic retrievers on held-out cases, add semantic entailment and telemetry, and verify release tests.

## Operational console
Run docker compose up --build and open http://127.0.0.1:8000. The existing incident dashboard separates measured and simulated traces. To probe the unchanged private target, install requirements-probe.txt and run python -m triage.probe --target ../help-center-rag --endpoint http://127.0.0.1:8000. Only execute trusted target code.

See [architecture](docs/architecture.md), [runbook](docs/runbook.md) and [security](SECURITY.md).

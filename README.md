# RAG Triage

RAG answers can fail because retrieval misses relevant evidence or generation makes unsupported claims.
RAG Triage separates these failures and suggests actionable fixes.

## Sample diagnosis

Actual output from independent baseline reproduction (support-01):
```json
{
  "chunks": [
    {
      "id": "d1",
      "source": "https://docs.python.org/3/library/pathlib.html",
      "text": "Path.mkdir creates a directory. With parents=True, missing parent directories are created. With exist_ok=True, an existing directory does not cause FileExistsError.",
      "score": 0.26666666666666666
    },
    {
      "id": "d5",
      "source": "https://docs.python.org/3/library/venv.html",
      "text": "venv creates isolated Python environments. Activation is optional. The environment's Python executable can be invoked directly.",
      "score": 0.2
    },
    {
      "id": "d3",
      "source": "https://docs.python.org/3/library/sqlite3.html",
      "text": "SQLite supports parameter placeholders for binding values. A connection context manager commits or rolls back transactions but does not close the connection.",
      "score": 0.06666666666666667
    }
  ],
  "verdicts": [
    {
      "sentence": "With parents=True, missing parent directories are created.",
      "verdict": "supported",
      "source": "d1"
    }
  ],
  "predicted": "healthy",
  "reason": "All claims match evidence",
  "fix": "No remediation required."
}
```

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

Independent JavaScript reproduction of the Python baseline rules against repository data; Python runner execution not verified.

Right failure type in 20 of 30.

Misses:
- support-03: contradicted → unsupported
- support-08: contradicted → unsupported
- support-12: contradicted → unsupported
- support-16: healthy → retrieval_miss
- support-18: contradicted → unsupported
- support-19: unsupported → retrieval_miss
- support-22: contradicted → unsupported
- support-24: unsupported → retrieval_miss
- support-27: contradicted → retrieval_miss
- support-28: healthy → retrieval_miss

| Expected / predicted | contradicted | empty_answer | healthy | retrieval_miss | unsupported |
|---|---|---|---|---|---|
| contradicted | 0 | 0 | 0 | 1 | 5 |
| empty_answer | 0 | 6 | 0 | 0 | 0 |
| healthy | 0 | 0 | 10 | 2 | 0 |
| retrieval_miss | 0 | 0 | 0 | 0 | 0 |
| unsupported | 0 | 0 | 0 | 2 | 4 |

[Full output](results/run.json) · [Summary](results/summary.md)

## Limits
Small corpus of authored summaries linked to public Python documentation. Lexical retrieval and exact sentence matching are heuristics, not semantic entailment. Contradiction detection handles explicit negation only. Labels are available for offline evaluation, not production inference. The separate actual target uses a local embedding model and a generation stub.

## Next steps
Compare lexical and semantic retrievers on held-out cases, add semantic entailment and telemetry, and verify release tests.

## Operational console
Run docker compose up --build and open http://127.0.0.1:8000. The existing incident dashboard separates measured and simulated traces. An optional probe supports a separately supplied local example target implementing the expected FAISS interface. The public evaluation runs without that target. Only execute trusted target code.

See [architecture](docs/architecture.md), [runbook](docs/runbook.md) and [security](SECURITY.md).

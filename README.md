# RAG Triage

[![Tests](https://github.com/sajidmanzoor730/rag-triage/actions/workflows/ci.yml/badge.svg)](https://github.com/sajidmanzoor730/rag-triage/actions/workflows/ci.yml)

A lightweight diagnostic tool for investigating retrieval failures, unsupported claims and contradictions in retrieval-augmented generation (RAG).

## Sample diagnosis

**Question:** Our deployment fails because the parent directory is missing. How can mkdir handle nested paths?

| Retrieved source | Lexical score |
|---|---:|
| [d1](https://docs.python.org/3/library/pathlib.html) | 0.267 |
| [d5](https://docs.python.org/3/library/venv.html) | 0.200 |
| [d3](https://docs.python.org/3/library/sqlite3.html) | 0.067 |

**Answer:** With parents=True, missing parent directories are created.

**Verdict:** supported · **Diagnosis:** healthy  
**Reason:** All claims match evidence · **Action:** No remediation required.

From the recorded independent baseline reproduction, case support-01.

## Quick start

```bash
pip install -r requirements.txt
python -m src.run
```

Run tests with `python -m pytest -q`.

Optional semantic evaluation (requires model downloads): `pip install -r requirements-probe.txt` then `python -m src.run --mode semantic`. This mode is benchmarked separately.

## How it works

```mermaid
flowchart LR
 Q[Question and answer] --> R[Rank evidence]
 R --> C[Check claims]
 C --> F[Classify failure]
 F --> E[Report results]
```

The baseline ranks public-document summaries by lexical overlap, checks individual answer sentences, classifies the outcome and compares predictions with labeled evaluation cases.

## Failure categories

| Category | Meaning |
|---|---|
| healthy | Claims match retrieved evidence |
| unsupported | Evidence does not establish the claim |
| contradicted | Explicit negation of evidence |
| retrieval_miss | Labeled relevant document absent |
| empty_answer | No answer sentences |

## Results

**20/30 correct (66.7%)** on authored documentation-grounded support scenarios. The independent reproduction's aggregate result was confirmed by the actual Python runner in [GitHub Actions run #1](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47049153132), which reported 20 correct classifications. The downloadable workflow artifact contains the Python output; committed JSON is the earlier reproduction.

![Classification results](results/classification.svg)

| Case | Expected | Predicted |
|---|---|---|
| support-03 | contradicted | unsupported |
| support-08 | contradicted | unsupported |
| support-12 | contradicted | unsupported |
| support-16 | healthy | retrieval_miss |
| support-18 | contradicted | unsupported |
| support-19 | unsupported | retrieval_miss |
| support-22 | contradicted | unsupported |
| support-24 | unsupported | retrieval_miss |
| support-27 | contradicted | retrieval_miss |
| support-28 | healthy | retrieval_miss |

[Full run output](results/run.json) · [Confusion matrix](results/summary.md) · [Evaluation methodology](docs/evaluation-methodology.md)

## System architecture

The repository separates offline answer evaluation from operational incident triage. The two paths share a troubleshooting objective but are not yet a unified production pipeline.

```mermaid
flowchart TD
 subgraph Offline evaluation
 D[Public documentation corpus] --> R[Lexical or hybrid retrieval]
 Q[Labeled question and answer] --> R
 R --> V[Sentence matching or NLI]
 Q --> V
 V --> C[Failure classification]
 C --> O[JSON and evaluation metrics]
 end
 subgraph Operational triage
 T[Trusted local probe or trace] --> A[FastAPI]
 A --> E[Diagnostic rules]
 E --> S[(SQLite)]
 S --> M[Metrics and incident dashboard]
 end
```

### Engineering decisions

| Component | Implementation | Rationale and trade-off |
|---|---|---|
| Baseline retrieval | Token overlap, deterministic ranking | Cheap and reproducible; weak on paraphrases |
| Hybrid retrieval | MiniLM embeddings and reciprocal rank fusion | Combines semantic and lexical ranks without assuming comparable raw scores |
| Claim verification | Exact normalized sentence matching or DeBERTa NLI | Baseline is explainable; NLI can handle paraphrases but introduces model uncertainty |
| Classification | Ordered rules with evidence and remediation | Predictable precedence; gold relevance is available only in labeled evaluation |
| Persistence | SQLite transactions | Simple local deployment; not intended for distributed write-heavy workloads |
| Serving | FastAPI and Pydantic | Typed trace validation and interactive API documentation |

Hybrid retrieval uses reciprocal rank fusion with a rank constant of 60. The semantic checker evaluates evidence/claim pairs with a default confidence threshold of 0.8; these settings are implementation defaults, not independently calibrated operating points.

## Operational API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Process health |
| GET | /ready | Storage readiness |
| POST | /api/incidents | Validate trace and generate findings |
| GET | /api/incidents | List up to 200 recent incidents |
| PATCH | /api/incidents/{incident_id} | Record a lifecycle transition and note |
| GET | /api/metrics | Separate measured and simulated trace metrics |
| GET | /docs | Interactive OpenAPI documentation |

Start the console with Docker Compose, then submit a deliberately degraded example trace:

```bash
curl -X POST http://127.0.0.1:8000/api/incidents \\
  -H 'Content-Type: application/json' \\
  -d '{"query":"Reset account access","retrieved_ids":[0],"expected_ids":[1],"corpus_size":3,"latency_ms":1200,"source":"simulated"}'
```

This is an example fault injection, not a captured production incident. The incident workflow supports open, investigating and resolved states; invalid transitions return HTTP 409. State updates and audit notes are persisted transactionally.

## Repository layout

```text
src/                  Offline retrieval, verification and classification
triage/               Trace diagnostics, API, local probe and dashboard
data/                 Documentation corpus and labeled evaluation cases
results/              Recorded baseline outputs and visualization
tests/                Regression and API tests
docs/                 Architecture, runbook and evaluation methodology
.github/workflows/    Tests and reproducible evaluation
```

## Evaluation and reproducibility

The baseline evaluation contains 30 authored documentation-grounded cases. Each case includes a question, answer, relevant document identifiers and expected failure category. The runner records ranked evidence, sentence verdicts, predicted category, reason and remediation. The confusion matrix and per-class metrics expose errors that aggregate accuracy can hide.

The verified baseline achieved 20/30 correct classifications; all 12 tests passed in the associated CI run. Contradiction recall was zero on the six expected contradiction cases, so the baseline should not be treated as a dependable contradiction detector. Semantic evaluation is a separate experiment, and its verified results show a regression.

## Security and deployment boundaries

The console is designed for local use. Docker Compose binds to loopback. The API supports optional bearer-token admin/viewer authorization when tokens are configured; it does not enforce tenant isolation. The dashboard and probe require further token integration for authenticated mode. Do not expose it directly to the internet or submit confidential customer traces. The optional local probe imports trusted target code and does not automatically apply remediation. See [SECURITY.md](SECURITY.md) and the [runbook](docs/runbook.md).

## Comparative model evaluation

| Mode | Correct | Accuracy |
|---|---:|---:|
| Lexical + exact matching | 20/30 | 66.7% |
| Hybrid + NLI (initial) | 17/30 | 56.7% |
| Hybrid + NLI (revised development set) | 27/30 | 90.0% |

The semantic experiment completed successfully but regressed by 10 percentage points. The deterministic baseline remains the default. See [semantic output](results/semantic/run.json), [error analysis](results/semantic/summary.md) and [CI evidence](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47064385996).

The revised checker improved development-set accuracy to 90%; [recorded output](results/semantic/revised/run.json) and [error analysis](results/semantic/revised/summary.md). The same cases informed the revision, so this is not held-out performance.

## Limits

Small corpus; lexical retrieval and exact sentence matching are limited heuristics. Gold relevance labels are evaluation inputs, not available in ordinary production requests. The current dataset has no expected retrieval-miss cases. The initial semantic experiment underperformed the baseline; the revised checker improved the development-set score. These results do not establish production performance.

## Next steps

A separate 20-case authored holdout with six new documentation summaries is now included. Run `python -m src.run --split heldout` and `python -m src.run --mode semantic --split heldout`. Its CI results, including retrieval quality and latency, must be reviewed separately before release. No independent third-party benchmark is claimed.

## Operational console

```bash
docker compose up --build
```

Open http://127.0.0.1:8000 for the local incident dashboard. The public evaluation requires no private repository. An optional probe supports a separately supplied trusted local example target.

[Architecture](docs/architecture.md) · [Runbook](docs/runbook.md) · [Security](SECURITY.md)

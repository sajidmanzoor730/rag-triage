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

Optional semantic evaluation: install `requirements-probe.txt` and run `python -m src.run --mode semantic`. This downloads public models and writes separate results.

Optional semantic evaluation (requires model downloads): `pip install -r requirements-probe.txt` then `python -m src.run --mode semantic`. This mode is not yet benchmarked.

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

## Limits

Small corpus; lexical retrieval and exact sentence matching are limited heuristics. Gold relevance labels are evaluation inputs, not available in ordinary production requests. The current dataset has no expected retrieval-miss cases. Optional semantic and hybrid evaluation is integrated but has not yet been validated; baseline results exclude these models. These results do not establish production performance.

## Next steps

Validate the integrated optional semantic mode, expand held-out evaluation coverage and compare retrieval quality and latency.

## Operational console

```bash
docker compose up --build
```

Open http://127.0.0.1:8000 for the local incident dashboard. The public evaluation requires no private repository. An optional probe supports a separately supplied trusted local example target.

[Architecture](docs/architecture.md) · [Runbook](docs/runbook.md) · [Security](SECURITY.md)

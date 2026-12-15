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

From the recorded Python baseline execution, case support-01 ([run output](results/run.json)).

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

**90% development accuracy (27/30) and 95% separate authored holdout accuracy (19/20)** with the revised hybrid retrieval and NLI checker. Both evaluation modes were executed on December 3, 2026 against commit `b861ba8176671b2532cad6e5a2beee92b4ab3b41`. [Baseline CI](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47069005359) and [semantic CI](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47069005375) succeeded. Committed rows and metrics are extracted from actual Python runner logs, not estimated; JSON formatting may differ from the downloadable artifacts.

| Evaluation | Correct | Accuracy | Hit@3 | MRR | Mean case ms |
|---|---:|---:|---:|---:|---:|
| Development baseline | 20/30 | 66.7% | 79.17% | 0.639 | 0.056 |
| Development revised semantic | 27/30 | 90.0% | 95.83% | 0.875 | 28.075 |
| Holdout baseline | 16/20 | 80.0% | 75.00% | 0.750 | 0.050 |
| Holdout revised semantic | 19/20 | 95.0% | 75.00% | 0.750 | 45.955 |

Mean case latency includes retrieval and verification, excludes model loading, and is specific to the CI environment. Hit@3 and MRR include intentionally missing relevant sources in their denominator, but exclude empty-answer cases and cases without relevance labels.

### Recorded evidence

| Evaluation | Predictions | Metrics | Confusion matrix and misses |
|---|---|---|---|
| Development baseline | [JSON](results/run.json) | [Metrics](results/metrics.json) | [Summary](results/summary.md) |
| Development semantic | [JSON](results/semantic/revised/run.json) | [Metrics](results/semantic/revised/metrics.json) | [Summary](results/semantic/revised/summary.md) |
| Holdout baseline | [JSON](results/heldout/baseline/run.json) | [Metrics](results/heldout/baseline/metrics.json) | [Summary](results/heldout/baseline/summary.md) |
| Holdout semantic | [JSON](results/heldout/semantic/run.json) | [Metrics](results/heldout/semantic/metrics.json) | [Summary](results/heldout/semantic/summary.md) |

### Remaining semantic errors

| Case | Expected | Predicted |
|---|---|---|
| support-03 | contradicted | unsupported |
| support-16 | healthy | retrieval_miss |
| support-18 | contradicted | unsupported |
| holdout-09 | unsupported | contradicted |

The baseline misses all six development contradictions and all four holdout contradictions. The revised semantic checker detects four of six and four of four respectively, but falsely labels one unsupported holdout claim as contradicted. See [evaluation methodology](docs/evaluation-methodology.md) for dataset construction and boundaries.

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

## Agent-based diagnostic workflow

A bounded, rule-directed agent connects the retrieval and claim-verification modules to FastAPI. It selects an evidence expansion step when claims remain unsupported, stops after at most two rounds and returns a trace, source evidence and recommended human action. The conversational API stores session state in SQLite and supports why, sources, next and retry follow-ups.

- POST /api/diagnose — question and answer diagnosis, baseline or opt-in semantic NLI.
- POST /api/chat — start a diagnostic conversation or follow up using a session ID.

See [agent architecture and usage](docs/agent.md). This is a task-oriented conversational workflow, not a generative LLM agent or autonomous remediation system. The existing evaluation scores do not measure agent performance. A [real semantic HTTP smoke test](results/agent-http/summary.md) passed for diagnosis, chat and follow-ups; it is a single paraphrase scenario, not an agent accuracy benchmark.

### Real semantic HTTP request and response

The following request was executed against a running Uvicorn server with real MiniLM and DeBERTa model inference enabled. To reproduce locally, install `requirements-probe.txt`, set `TRIAGE_ENABLE_SEMANTIC=1`, and start `uvicorn triage.api:app --host 127.0.0.1` (include an admin bearer token if authentication is configured).

```bash
curl -X POST http://127.0.0.1:8000/api/diagnose \
  -H 'Content-Type: application/json' \
  -d '{"query":"Path.mkdir missing parent directories parents=True","answer":"Missing parent directories are created when parents=True is used.","mode":"semantic"}'
```

Recorded HTTP 200 response excerpt (one of three evidence documents shown; other unchanged response fields omitted):

```json
{
  "mode": "semantic",
  "status": "supported",
  "claims": [
    {
      "sentence": "Missing parent directories are created when parents=True is used.",
      "verdict": "supported",
      "source": "d1",
      "confidence": 0.9982926249504089
    }
  ],
  "evidence": [
    {
      "id": "d1",
      "source": "https://docs.python.org/3/library/pathlib.html",
      "text": "Path.mkdir creates a directory. With parents=True, missing parent directories are created. With exist_ok=True, an existing directory does not cause FileExistsError.",
      "score": 0.03278688524590164
    }
  ],
  "steps": [
    {
      "tool": "retrieve",
      "k": 3,
      "document_ids": [
        "d1",
        "d2",
        "d5"
      ]
    },
    {
      "tool": "verify",
      "claim_count": 1,
      "mode": "semantic"
    },
    {
      "decision": "stop",
      "status": "supported"
    }
  ],
  "recommendation": "Retrieved evidence supports the checked claims; review sources.",
  "requires_human_review": false
}
```

The confidence value is the model score for **one tested claim**, not overall accuracy or calibrated reliability.

### HTTP integration results — measured in CI

| Request | Elapsed time |
|---|---:|
| First diagnosis, including lazy model initialization | 9.71 s |
| Warm semantic chat diagnosis | 102.20 ms |
| Explanation follow-up (stored state) | 3.32 ms |
| Sources follow-up (stored state) | 3.12 ms |
| Warm semantic retry | 94.69 ms |

[Green CI run](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47079037875) · [Full recorded responses](results/agent-http/run.json) · [Summary](results/agent-http/summary.md) · [Provenance](results/agent-http/provenance.json).

These timings were measured in a single CI run and are not production latency or throughput targets. The test exercises one authored paraphrase scenario, real NLI scoring, persistence and conversational follow-ups. It is an integration smoke test, not a scale or agent accuracy benchmark.

## Operational API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Process health |
| GET | /ready | Storage readiness |
| POST | /api/diagnose | Diagnose a question and answer with optional real NLI |
| POST | /api/chat | Start or continue a persisted diagnostic conversation |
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
results/              Recorded baseline, semantic and holdout outputs
tests/                Regression and API tests
docs/                 Architecture, runbook and evaluation methodology
.github/workflows/    Tests and reproducible evaluation
```

## Evaluation and reproducibility

The baseline evaluation contains 30 authored documentation-grounded cases. Each case includes a question, answer, relevant document identifiers and expected failure category. The runner records ranked evidence, sentence verdicts, predicted category, reason and remediation. The confusion matrix and per-class metrics expose errors that aggregate accuracy can hide.

The development set informed semantic checker revision; the 20-case holdout uses six separate documentation summaries and includes four intentionally absent-source cases. Both modes were evaluated on both sets. All four result directories include per-case predictions, metrics, confusion matrices, class-level precision/recall/F1 and provenance. The baseline remains the default for deterministic, low-cost reproduction.

## Security and deployment boundaries

The console is designed for local use. Docker Compose binds to loopback. The API supports optional bearer-token admin/viewer authorization when tokens are configured; it does not enforce tenant isolation. The dashboard and probe require further token integration for authenticated mode. Do not expose it directly to the internet or submit confidential customer traces. The optional local probe imports trusted target code and does not automatically apply remediation. See [SECURITY.md](SECURITY.md) and the [runbook](docs/runbook.md).

## Comparative model evaluation

The initial hybrid + NLI experiment scored 17/30 (56.7%), below the lexical baseline of 20/30 (66.7%). Its [historical output](results/semantic/run.json), [summary](results/semantic/summary.md) and [CI run](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47064385996) are preserved. The revised checker improved development classification to 27/30 (90%) and scored 19/20 (95%) on the separately authored holdout. The initial semantic experiment was not evaluated on that holdout.

## Limits

- **Dataset size and independence:** 30 synthetic, authored development cases and 20 separately authored synthetic holdout cases over small Python documentation-summary corpora. The development cases informed revision. The holdout was frozen before initial evaluation, but is not independently collected, representative production traffic or a third-party benchmark. Small class counts make recall estimates uncertain.
- **Baseline:** lexical ranking and normalized exact sentence matching remain intentionally simple and miss paraphrased contradictions.
- **Semantic engine:** MiniLM hybrid retrieval with reciprocal rank fusion and DeBERTa NLI improves classification but does not guarantee factual correctness. Thresholds and token-overlap gating are not independently calibrated; numerical, multi-hop, conflicting or out-of-domain evidence may fail. Three development errors and one holdout error remain.
- **Retrieval diagnosis:** gold relevant-document IDs are provided by labeled evaluation fixtures; ordinary production requests lack this oracle. A missing labeled source may reflect corpus coverage rather than ranking failure. The holdout retrieval metrics did not improve with semantic mode.
- **Cost and latency:** model downloads and initialization are excluded from reported case timings. Semantic inference is substantially slower than the baseline; no throughput, load or hardware-generalization claim is made.
- **Agent and conversation:** bounded rule-directed tool orchestration, not LLM-based tool selection, generative planning, open-ended dialogue or autonomous remediation. The semantic HTTP smoke test covers one scenario only; no scale validation or independent agent benchmark is claimed.
- **Operational scope:** the offline evaluator remains separate from operational trace evaluation; the new diagnostic API reuses retrieval and claim-verification code, but does not constitute a production RAG pipeline. No live customer incidents, tenant isolation, production-scale validation or automatic remediation are claimed.

## Release scope

The v1.0 release scope is frozen around reproducible offline evaluation, the local incident console and the bounded diagnostic conversation API. The separate optional private-target probe is not part of public release validation: its CI run could not check out the private target repository and performed no inference. No private-target validation is claimed. The public benchmark and semantic HTTP smoke test do not depend on the private repository.

## Operational console

```bash
docker compose up --build
```

Open http://127.0.0.1:8000 for the local incident dashboard. The public evaluation requires no private repository. An optional probe supports a separately supplied trusted local example target.

[Architecture](docs/architecture.md) · [Runbook](docs/runbook.md) · [Security](SECURITY.md)

## Investigating a regression

Compare the retrieved source IDs and scores before comparing final verdicts. Keep baseline and semantic-mode results separate, and record the failing case ID so the diagnosis can be reproduced.

<!-- Maintenance verification guidance -->
**How to verify:** Keep evaluation labels fixed when comparing two runs. If a development case is used to tune a rule, report it as a development result rather than independent evidence. For each changed verdict, record whether the source evidence or the verdict logic changed.

# RAG Triage | AI Reliability Workbench

Evidence-driven diagnostics for a FAISS / Sentence Transformers RAG target. Detect retrieval misses, invalid indices, pipeline errors, generation stubs and latency breaches; investigate and resolve incidents with an audit trail.

## Quick start
```sh
docker compose up --build
```
Open http://127.0.0.1:8000. Select simulated evidence and run a fault from the laboratory. The dashboard includes retrieval quality, severity, lifecycle and latency charts. API documentation: /docs.

## Actual target evaluation
Clone your existing help-center-rag repository separately (requires access if private). The target is never modified.
```sh
pip install -r requirements-probe.txt
python -m triage.probe --target ../help-center-rag --endpoint http://127.0.0.1:8000
```
Select measured evidence in the dashboard. The first run may download the embedding model. Only execute trusted local code. The three labeled queries match the original target corpus ordering; update labels if the corpus changes.

## Architecture
See [architecture](docs/architecture.md), [incident runbook](docs/runbook.md) and [security](SECURITY.md).

## Testing
```sh
pip install -r requirements.txt
python -m pytest -q
```
CI is configured to run unit and API tests. No benchmark or passing CI result is asserted here.

## Limitations
Local single-operator application with SQLite; not a public multi-tenant service. Source labels are caller-declared. Charts summarize the latest 200 records, latency the latest 30. The target returns a context echo, so answer groundedness is not measured. Authentication, distributed tracing, PostgreSQL and production load validation remain future work.

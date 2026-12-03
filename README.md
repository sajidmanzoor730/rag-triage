# RAG Triage

Diagnostic workbench for a FAISS / Sentence Transformers help-center RAG pipeline. Separates retrieval failures from generation failures using ranked evidence, reproducible probes and incident records.

## Run locally
```sh
pip install -r requirements.txt
uvicorn triage.api:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000 for the dashboard or /docs for the API. For actual target probes, clone your existing help-center-rag repository locally and set TARGET_PATH to its directory before starting. The target is not modified. Only run trusted target code.

## Architecture
Browser → FastAPI → diagnostic rules → SQLite incident store. Offline target adapter → FAISS and embedding model → retrieval traces → evaluation metrics.

## Scope
The target currently returns a formatted context echo rather than a real Gemini answer. The adapter measures actual retrieval rankings and latency; it does not claim to measure LLM groundedness. Demo traces are explicitly simulated. No production benchmarks are claimed.

## Evaluation
`python -m triage.probe --target /path/to/help-center-rag` runs labeled probes against the actual target. First execution may download the embedding model. `pytest -q` runs deterministic unit tests without model downloads.

## Security
Local single-user workbench, not an authenticated multi-tenant service. Do not expose to the internet or submit customer data. No remote code fetching. Target execution is opt-in.

# Semantic HTTP smoke test

[Successful CI run](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47079037875), tested commit `57245bca5811d7e16e0a7b64ddd8bd1d00ea6ea9`. Real Uvicorn HTTP requests with MiniLM and DeBERTa, no model mocks. One authored paraphrase and follow-ups; not a generalization benchmark.

| Request | Status | Elapsed ms |
|---|---|---:|
| Diagnose (cold) | supported | 9708.47 |
| Chat diagnosis (warm) | supported | 102.20 |
| Why | supported | 3.32 |
| Sources | supported | 3.12 |
| Retry | supported | 94.69 |

NLI confidence: 0.9982926249504089. Cold request includes lazy model initialization; follow-ups why and sources reuse state.

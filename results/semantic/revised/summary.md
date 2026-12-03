# Revised semantic evaluation

27/30 correct (90%). Extracted from actual runner JSON in [CI run 47065076084](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47065076084), commit `714dc5f6b8d48a8a135023de117e00a531102cd4`. Development-set result, not independent validation.

| Expected / predicted | contradicted | empty_answer | healthy | retrieval_miss | unsupported |
|---|---|---|---|---|---|
| contradicted | 4 | 0 | 0 | 0 | 2 |
| empty_answer | 0 | 6 | 0 | 0 | 0 |
| healthy | 0 | 0 | 11 | 1 | 0 |
| retrieval_miss | 0 | 0 | 0 | 0 | 0 |
| unsupported | 0 | 0 | 0 | 0 | 6 |

## Errors

- support-03: contradicted → unsupported
- support-16: healthy → retrieval_miss
- support-18: contradicted → unsupported

# Semantic evaluation

17/30 correct (56.7%). Source: [CI run](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47064385996).

| Expected / predicted | contradicted | empty_answer | healthy | retrieval_miss | unsupported |
|---|---|---|---|---|---|
| contradicted | 5 | 0 | 0 | 0 | 1 |
| empty_answer | 0 | 6 | 0 | 0 | 0 |
| healthy | 4 | 0 | 5 | 1 | 2 |
| retrieval_miss | 0 | 0 | 0 | 0 | 0 |
| unsupported | 5 | 0 | 0 | 0 | 1 |

## Errors

- support-01: healthy → unsupported
- support-02: healthy → unsupported
- support-03: contradicted → unsupported
- support-04: unsupported → contradicted
- support-06: healthy → contradicted
- support-09: unsupported → contradicted
- support-14: unsupported → contradicted
- support-16: healthy → retrieval_miss
- support-19: unsupported → contradicted
- support-23: healthy → contradicted
- support-26: healthy → contradicted
- support-28: healthy → contradicted
- support-29: unsupported → contradicted

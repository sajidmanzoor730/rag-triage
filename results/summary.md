# development baseline evaluation

20/30 correct (66.7%). Reconstructed without changing prediction rows or metrics from the actual Python runner JSON lines in [CI run 47069005359](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47069005359), tested commit `b861ba8176671b2532cad6e5a2beee92b4ab3b41`. JSON is reserialized from logs rather than downloaded as a byte-identical artifact.

Hit@3: 79.17%; MRR: 0.639; mean case processing: 0.056 ms (excludes model loading).

| Expected / predicted | contradicted | empty_answer | healthy | retrieval_miss | unsupported |
|---|---|---|---|---|---|
| contradicted | 0 | 0 | 0 | 1 | 5 |
| empty_answer | 0 | 6 | 0 | 0 | 0 |
| healthy | 0 | 0 | 10 | 2 | 0 |
| retrieval_miss | 0 | 0 | 0 | 0 | 0 |
| unsupported | 0 | 0 | 0 | 2 | 4 |

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| contradicted | 0.000 | 0.000 | 0.000 | 6 |
| empty_answer | 1.000 | 1.000 | 1.000 | 6 |
| healthy | 1.000 | 0.833 | 0.909 | 12 |
| retrieval_miss | 0.000 | 0.000 | 0.000 | 0 |
| unsupported | 0.444 | 0.667 | 0.533 | 6 |

## Misclassifications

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

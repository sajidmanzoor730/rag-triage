# development semantic evaluation

27/30 correct (90.0%). Reconstructed without changing prediction rows or metrics from the actual Python runner JSON lines in [CI run 47069005375](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47069005375), tested commit `b861ba8176671b2532cad6e5a2beee92b4ab3b41`. JSON is reserialized from logs rather than downloaded as a byte-identical artifact.

Hit@3: 95.83%; MRR: 0.875; mean case processing: 28.075 ms (excludes model loading).

| Expected / predicted | contradicted | empty_answer | healthy | retrieval_miss | unsupported |
|---|---|---|---|---|---|
| contradicted | 4 | 0 | 0 | 0 | 2 |
| empty_answer | 0 | 6 | 0 | 0 | 0 |
| healthy | 0 | 0 | 11 | 1 | 0 |
| retrieval_miss | 0 | 0 | 0 | 0 | 0 |
| unsupported | 0 | 0 | 0 | 0 | 6 |

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| contradicted | 1.000 | 0.667 | 0.800 | 6 |
| empty_answer | 1.000 | 1.000 | 1.000 | 6 |
| healthy | 1.000 | 0.917 | 0.957 | 12 |
| retrieval_miss | 0.000 | 0.000 | 0.000 | 0 |
| unsupported | 0.750 | 1.000 | 0.857 | 6 |

## Misclassifications

- support-03: contradicted → unsupported
- support-16: healthy → retrieval_miss
- support-18: contradicted → unsupported

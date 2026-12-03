# heldout semantic evaluation

19/20 correct (95.0%). Reconstructed without changing prediction rows or metrics from the actual Python runner JSON lines in [CI run 47069005375](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47069005375), tested commit `b861ba8176671b2532cad6e5a2beee92b4ab3b41`. JSON is reserialized from logs rather than downloaded as a byte-identical artifact.

Hit@3: 75.00%; MRR: 0.750; mean case processing: 45.955 ms (excludes model loading).

| Expected / predicted | contradicted | empty_answer | healthy | retrieval_miss | unsupported |
|---|---|---|---|---|---|
| contradicted | 4 | 0 | 0 | 0 | 0 |
| empty_answer | 0 | 4 | 0 | 0 | 0 |
| healthy | 0 | 0 | 4 | 0 | 0 |
| retrieval_miss | 0 | 0 | 0 | 4 | 0 |
| unsupported | 1 | 0 | 0 | 0 | 3 |

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| contradicted | 0.800 | 1.000 | 0.889 | 4 |
| empty_answer | 1.000 | 1.000 | 1.000 | 4 |
| healthy | 1.000 | 1.000 | 1.000 | 4 |
| retrieval_miss | 1.000 | 1.000 | 1.000 | 4 |
| unsupported | 1.000 | 0.750 | 0.857 | 4 |

## Misclassifications

- holdout-09: unsupported → contradicted

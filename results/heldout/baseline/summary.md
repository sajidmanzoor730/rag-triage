# heldout baseline evaluation

16/20 correct (80.0%). Reconstructed without changing prediction rows or metrics from the actual Python runner JSON lines in [CI run 47069005359](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47069005359), tested commit `b861ba8176671b2532cad6e5a2beee92b4ab3b41`. JSON is reserialized from logs rather than downloaded as a byte-identical artifact.

Hit@3: 75.00%; MRR: 0.750; mean case processing: 0.050 ms (excludes model loading).

| Expected / predicted | contradicted | empty_answer | healthy | retrieval_miss | unsupported |
|---|---|---|---|---|---|
| contradicted | 0 | 0 | 0 | 0 | 4 |
| empty_answer | 0 | 4 | 0 | 0 | 0 |
| healthy | 0 | 0 | 4 | 0 | 0 |
| retrieval_miss | 0 | 0 | 0 | 4 | 0 |
| unsupported | 0 | 0 | 0 | 0 | 4 |

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| contradicted | 0.000 | 0.000 | 0.000 | 4 |
| empty_answer | 1.000 | 1.000 | 1.000 | 4 |
| healthy | 1.000 | 1.000 | 1.000 | 4 |
| retrieval_miss | 1.000 | 1.000 | 1.000 | 4 |
| unsupported | 0.500 | 1.000 | 0.667 | 4 |

## Misclassifications

- holdout-05: contradicted → unsupported
- holdout-06: contradicted → unsupported
- holdout-07: contradicted → unsupported
- holdout-08: contradicted → unsupported

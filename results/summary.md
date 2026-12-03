# Evaluation

Independent JavaScript reproduction of the Python baseline rules against repository data; Python runner execution not verified.

Right failure type in 20 of 30.

Misses:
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

| Expected / predicted | contradicted | empty_answer | healthy | retrieval_miss | unsupported |
|---|---|---|---|---|---|
| contradicted | 0 | 0 | 0 | 1 | 5 |
| empty_answer | 0 | 6 | 0 | 0 | 0 |
| healthy | 0 | 0 | 10 | 2 | 0 |
| retrieval_miss | 0 | 0 | 0 | 0 | 0 |
| unsupported | 0 | 0 | 0 | 2 | 4 |

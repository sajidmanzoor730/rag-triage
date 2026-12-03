# Incident runbook

1. Record the target revision, query, corpus version and retrieval ranks.
2. Check index initialization and invalid document IDs.
3. Compare retrieved IDs with independently labeled relevance judgments.
4. Separate retrieval misses from generation failures.
5. Reproduce with the smallest possible fixture.
6. Recommend remediation in the target repository; do not mutate it automatically.
7. Re-run the same probes and compare metrics before closing the incident.

Simulated faults are not production incidents. Retrieval metrics are not answer-groundedness metrics.

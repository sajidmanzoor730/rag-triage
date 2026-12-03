# Architecture

```mermaid
flowchart LR
  T[Trusted local target] --> P[Offline retrieval probe]
  P --> E[Diagnostic rules]
  U[Operator dashboard] --> A[FastAPI]
  A --> E
  E --> S[(SQLite incident store)]
  S --> M[Evaluation metrics]
  M --> A
```

## Design decisions
- Read-only target integration: remediation is recommended, never applied automatically.
- Deterministic rules: findings carry evidence and remediation, without an LLM hallucinating root causes.
- SQLite: transactional persistence for a single operator. PostgreSQL is the appropriate migration when multiple workers or high write concurrency are required.
- Measured and simulated traces remain separate. Source is caller-declared, not cryptographically attested.
- The target is a retrieval prototype; generation groundedness cannot be evaluated until a real generation component exists.

## Deployment boundary
Loopback-only Docker Compose deployment. Authentication, tenant isolation, rate limiting and distributed workers are required before public service deployment.

## Incident lifecycle
Open -> investigating -> resolved -> open. Every transition records a timestamp and note. Invalid transitions return HTTP 409. SQLite BEGIN IMMEDIATE serializes concurrent updates.

# RAG Triage v1.0 release notes

## Scope
- Hybrid retrieval with MiniLM and reciprocal rank fusion, DeBERTa sentence-level NLI verification, and a deterministic baseline.
- Reproducible offline evaluation: baseline 20/30 (66.7%), revised semantic 27/30 (90%); separate authored holdout baseline 16/20 (80%), revised semantic 19/20 (95%).
- FastAPI diagnostic and chat endpoints, SQLite session state, evidence citations and bounded rule-directed execution traces.
- [Actual semantic HTTP CI](https://github.com/sajidmanzoor730/rag-triage/actions/runs/47079037875) passed for one authored paraphrase scenario and follow-ups; full responses and measured CI timings in [results/agent-http](results/agent-http/).
- The optional private-target probe was not validated because checkout failed; it is outside public release validation.

## Limits
Small synthetic authored datasets, no independent production benchmark, no LLM-based tool selection or generative planning, no production-scale validation. No new feature work planned for this release. See README for detailed limits.

The presence of these release notes is not evidence that a Git tag or GitHub Release has been published.

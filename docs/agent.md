# Conversational diagnostic agent

A bounded, rule-directed agent invokes retrieval and claim-verification tools, expands evidence once when a claim is unsupported, and returns a structured action recommendation and trace. It does not use a generative LLM planner, perform external actions or automatically modify incidents. The conversational interface supports explicit follow-up intents and SQLite-backed session state. This is task-oriented conversational AI, not open-ended natural-language dialogue.

## Try it

Start the existing Docker Compose stack. POST to /api/diagnose with {"query":"mkdir missing directory","answer":"With parents=True, missing parent directories are created."}. For a conversation, POST the same object under the "diagnosis" key to /api/chat. Reuse the returned session_id with {"session_id":"...","message":"sources"}; supported follow-ups are why, sources, next and retry.

For optional real NLI inference outside Docker, install requirements-probe.txt, set TRIAGE_ENABLE_SEMANTIC=1 and start uvicorn triage.api:app --host 127.0.0.1. Set mode to semantic in the diagnosis request. Default Docker image includes only baseline dependencies. Model availability is not assumed; failures return 503 rather than silently falling back.

## Boundaries

At most two retrieval and verification rounds per diagnosis. Model inference is serialized inside a process. No gold relevance labels are supplied; unsupported claims are unverified, not proven retrieval failures. The existing offline benchmark is unchanged and does not validate the new conversational workflow. Session IDs are opaque, not tenant authorization. Shared admin access can access sessions if IDs are known. Session retention, request rate limits, distributed locking, arbitrary conversation intent understanding, generative synthesis and production deployment are not implemented. Do not send confidential data. Human review is recommended for unverified or contradicted claims; even supported claims are not guaranteed true.

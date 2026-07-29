# Testing

## Commands

```bash
pytest -q
ruff check .
ruff format --check .
python -m compileall -q voice_booking tests scripts
python scripts/repository_guard.py all
```

## Suite Design

The suite uses only fictional branches, experiences, customers, references, URLs, and session IDs. It reproduces behavioural failure modes rather than private transcripts.

Coverage includes transcript normalisation, intent priority, conversation memory, FAQ interruptions, recommendation rejection, participant arithmetic, availability, booking idempotency, payment transitions, CRM consistency, handoff, termination, session isolation, OpenAPI, and privacy controls.

No test contacts a network service.

# API

All examples use synthetic values.

## `GET /health`

Returns local demo status.

```json
{"status": "healthy", "mode": "synthetic-demo"}
```

## `POST /chat`

Accepts:

```json
{
  "session_id": "DEMO-SESSION-001",
  "message": "What rooms do you have at East Branch?"
}
```

Returns the customer response plus safe structured diagnostics:

```json
{
  "response": "The fictional experiences at East Branch are ...",
  "intent": "catalogue",
  "state": {},
  "route": "information",
  "tool": null,
  "tool_status": null,
  "loop_guard_activated": false,
  "escalation": false
}
```

Errors: `422` for missing, empty, or oversized fields.

## `POST /vapi/chat`

Demonstrates a voice-transport-safe slim response:

```json
{"response": "Hello. I can answer questions ..."}
```

No real voice provider is configured.

## `POST /demo/reset/{session_id}`

Deletes one synthetic in-memory session.

## `GET /demo/bookings`

Returns local mock bookings and the provider call count.

## `GET /demo/crm`

Returns masked mock CRM records and persistence call count.

## `POST /demo/payment/{booking_id}`

Accepts:

```json
{"paid": true}
```

Returns `404` for an unknown synthetic booking. No payment is processed.

## Generated Documentation Routes

FastAPI also exposes:

- `GET /openapi.json`
- `GET /docs`
- `GET /redoc`

These are local framework-generated documentation endpoints, not provider integrations.

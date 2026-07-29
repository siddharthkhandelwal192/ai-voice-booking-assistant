# Architecture

## Design Goals

- deterministic decisions for booking, payment, and handoff;
- provider-neutral interfaces;
- persistent per-session context;
- answer-first routing;
- idempotent external effects;
- safe local execution without private services.

## Components

| Component | Responsibility |
| --- | --- |
| FastAPI transport | Validates requests and exposes full and slim chat contracts |
| Normaliser | Applies explicit aliases and constrained fuzzy matching |
| Intent detector | Prioritises handoff, complaint, cancellation, direct information, and booking |
| Conversation service | Updates state, selects route, and produces voice-safe responses |
| Session store | Isolates state by session ID |
| Availability provider | Returns fictional deterministic slots |
| Booking provider | Creates one synthetic reservation per idempotency key |
| Payment provider | Reports pending or paid state |
| CRM provider | Persists one masked synthetic record |

## Trust Boundaries

Provider protocols define the boundary where a real deployment would authenticate and validate third-party responses. The portfolio edition implements only local mocks and contains no tenant-specific adapter.

## Diagrams

Mermaid source is under `docs/diagrams/source/`; SVG and PNG assets are under `docs/assets/diagrams/`.

### Implemented Runtime

![Layered system architecture](assets/diagrams/overall-system.png)

### Routing and State

![Latest-intent routing](assets/diagrams/router-planner.png)

![Conversation state machine](assets/diagrams/booking-state.png)

### Booking, Payment, and CRM

![Availability and booking](assets/diagrams/availability-booking.png)

![Payment-state transition](assets/diagrams/payment-flow.png)

![Privacy-safe CRM persistence](assets/diagrams/crm-flow.png)

### Safety and Runtime Boundaries

![Terminal escalation](assets/diagrams/escalation-flow.png)

![Constrained transcript normalisation](assets/diagrams/transcript-normalization.png)

![Local deployment topology](assets/diagrams/local-deployment.png)

### Conceptual Extension

The following diagram is a future-facing design exploration inspired by layered multi-agent systems. It is not part of the implemented public runtime.

![Conceptual multi-agent expansion blueprint](assets/diagrams/conceptual-agent-blueprint.png)

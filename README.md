![AI Voice Booking Assistant portfolio cover](docs/assets/readme-hero.png)

# AI Voice Booking Assistant

A production-style conversational booking platform that combines deterministic intent routing, persistent session state, safe provider abstractions, and regression-tested booking workflows.

> **Portfolio edition:** This is a sanitised, generic demonstration derived from work on a production-style voice-booking system. Company credentials, customer data, private infrastructure, proprietary provider contracts, and operational details have been removed or replaced. Publication approval applies only to this portfolio edition; the private internal repository remains confidential.

## Problem Statement

Voice booking is more than speech-to-text plus a chatbot. Customers interrupt, correct details, reject recommendations, ask unrelated questions mid-booking, speak participant counts naturally, and expect the system to avoid duplicate reservations and false payment claims. This edition demonstrates how deterministic state transitions and provider boundaries address those risks.

## What the System Does

- accepts sequential customer turns through `/chat` and a slim `/vapi/chat`-style endpoint;
- normalises only high-confidence speech variants while preserving negation;
- prioritises direct questions and handoff requests over stale pending actions;
- remembers participants, branch, experience, date, time, contact state, and rejected options;
- recommends and compares fictional experiences;
- searches deterministic mock availability;
- creates idempotent synthetic reservations;
- tracks `RESERVED` and `CONFIRMED` payment states;
- writes one synthetic CRM record per booking;
- keeps escalation and conversation-end states terminal.

## Demonstrated Capabilities

| Area | Demonstration |
| --- | --- |
| Conversation | Answer-first routing, information-only mode, interruption/resume |
| State | Corrections, participant totals and deltas, session isolation |
| Speech | Exact aliases, constrained fuzzy matching, negation preservation |
| Recommendation | Acceptance, rejection, exclusion, comparison |
| Booking | Availability, slot selection, late contact collection, idempotency |
| Payment | Synthetic URL, bounded state transition, truthful pending status |
| CRM | Mock persistence with phone masking and duplicate prevention |
| Safety | Human handoff, terminal escalation, no post-call output |

## High-Level Architecture

![Sanitised architecture overview](docs/assets/diagrams/overall-system.png)

```mermaid
flowchart LR
    Customer["Customer"] --> Voice["Voice provider"]
    Voice --> API["FastAPI transport"]
    API --> Normalizer["Transcript normalizer"]
    Normalizer --> Router["Deterministic router"]
    Router --> State["Conversation state"]
    Router --> Availability["Availability provider"]
    Router --> Booking["Booking provider"]
    Booking --> Payment["Payment provider"]
    Booking --> CRM["CRM provider"]
    Router --> Handoff["Human handoff"]
    State --> Response["Voice-safe response"]
```

The public edition uses local in-memory mocks for every provider. See [Architecture](docs/Architecture.md).

## Key Engineering Challenges

1. **Latest-intent priority:** a parking, pricing, cancellation, or handoff question must not be overridden by an earlier booking prompt.
2. **State continuity:** direct answers must preserve booking details so the customer can resume naturally.
3. **Transcript uncertainty:** known aliases can be corrected, but low-confidence phrases must remain untouched.
4. **Arithmetic safety:** “two adults and two kids” is four; relative changes apply once; explicit totals override.
5. **Side-effect safety:** booking, CRM, and payment operations require idempotent keys and truthful state.
6. **Loop prevention:** internal diagnostics never become customer-facing messages.

## Conversation-State Design

The session store retains validated entities and workflow state. Raw customer messages and full responses are not exposed in public state payloads. Phone numbers are masked.

![Conversation state diagram](docs/assets/diagrams/booking-state.png)

See [Conversation State](docs/ConversationState.md).

## Transcript Normalisation

The normaliser uses:

1. exact canonical entities;
2. a small explicit alias dictionary;
3. constrained fuzzy matching at a high threshold;
4. unchanged negation and correction language.

The synthetic examples use fictional phrases such as “Miss Tree Manor” → “Mystery Manor”. Low-confidence phrases are not autocorrected.

## Booking Workflow

The booking flow asks only for missing fields, searches availability, waits for a selected slot, then collects contact information. The booking provider uses the session ID as an idempotency key.

![Availability and booking flow](docs/assets/diagrams/availability-booking.png)

## Payment Abstraction

The mock booking provider returns a synthetic checkout URL. The payment provider reports:

```text
NONE → RESERVED → CONFIRMED
```

The assistant never reports confirmation while payment remains pending.

![Payment flow](docs/assets/diagrams/payment-flow.png)

## CRM Abstraction

The mock CRM stores one masked record per synthetic booking. Duplicate booking confirmations do not create duplicate CRM rows.

![CRM persistence flow](docs/assets/diagrams/crm-flow.png)

## Human Handoff

Explicit human requests, post-visit refund complaints, and cancellation requests enter a terminal handoff state. Normal qualification stops and collected context remains available.

![Human escalation flow](docs/assets/diagrams/escalation-flow.png)

## Reliability and Idempotency

- duplicate transport delivery does not apply participant deltas twice;
- one session creates at most one booking;
- one booking creates at most one CRM record;
- payment polling does not recreate side effects;
- session IDs isolate conversation state;
- terminal handoff and end states cannot restart booking.

## Testing Strategy

The public suite contains synthetic equivalents for the private regression lessons:

- transcript aliases and low-confidence matching;
- negation and rejected recommendations;
- direct-answer priority and interruption/resume;
- exact totals, mixed groups, additions, removals, and overrides;
- availability, slot selection, contact timing, and booking idempotency;
- payment-state transitions and CRM consistency;
- handoff, termination, diagnostic suppression, and session isolation;
- OpenAPI and slim voice-transport contracts.

```bash
make test
make quality
```

See [Testing](docs/Testing.md), [Test Suite Inventory](docs/TestSuiteInventory.md), and [Public Test Sanitisation](docs/PublicTestSanitisation.md).

## Local Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
make demo
```

Open:

- API docs: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

## Demo Mode

All locations, experiences, prices, slots, customers, booking references, payment URLs, and CRM records are fictional. The demo never contacts a real customer, booking system, CRM, payment gateway, voice provider, Redis instance, or PostgreSQL database.

![Synthetic booking conversation](docs/assets/screenshots/sample-conversation.png)

## API Documentation

Public endpoints are documented in [API](docs/API.md). FastAPI also generates OpenAPI and Swagger documentation from the running app.

![Synthetic local Swagger view](docs/assets/screenshots/swagger.png)

## Project Structure

```text
voice_booking/   deterministic domain and API
tests/           sanitised behavioural regressions
docs/            architecture, case study, security, and test mapping
scripts/         asset, statistics, and repository-safety tooling
.github/         CI, CodeQL, Dependabot, and PR controls
```

![Project directory overview](docs/assets/screenshots/directory-overview.png)

## Screenshots and Diagrams

All images are generated from synthetic local data and contain no desktop metadata, private paths, credentials, production URLs, or customer records. Diagram source lives in `docs/diagrams/source/`.

## Known Limitations

- in-memory state is for local demonstration, not horizontal scaling;
- mock providers do not prove third-party delivery behaviour;
- no real speech transcription or audio latency is measured;
- fuzzy matching is deliberately narrow;
- existing-booking modification is represented by safe handoff rather than a public provider contract.

See [Known Limitations](docs/KnownLimitations.md).

## Future Roadmap

- persistent demo storage;
- multilingual transcript normalisation;
- returning-customer workflows;
- rescheduling and cancellation abstractions;
- richer observability dashboards;
- load and fault-injection harnesses.

## Security and Privacy

- variable names only in `.env.example`;
- no production service defaults;
- synthetic PII only;
- fresh Git history;
- secret, privacy, and infrastructure scans in CI;
- public-release scope is limited to this sanitised portfolio edition.

Run `python scripts/repository_guard.py all` before every commit.

## License

This sanitised portfolio edition is available under the MIT License. See [LICENSE](LICENSE) for details.

Publication scope and confidentiality boundaries are recorded in the [Public Release Review](docs/PublicReleaseReview.md).

## Author Contribution Statement

This portfolio edition highlights my contributions to backend architecture, conversational state management, booking workflows, integration logic, production debugging, and regression testing during an AI voice-agent internship project. It has been sanitised and generalised for public demonstration. The original project was a broader team effort, and this edition does not claim sole authorship of the company system or represent the exact production source repository.

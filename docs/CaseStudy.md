# Case Study

## Engineering Problem

Conversational booking systems fail when state, intent, and side effects are treated as one free-form response problem. A customer can change participant totals, reject a recommendation, ask about parking, resume booking, request a person, or repeat a transport-delivered utterance.

## Why Deterministic Routing

Booking success, payment status, and escalation are business facts. Deterministic routing gives those decisions explicit priority and makes them testable. Optional language generation can improve wording, but it must not invent facts.

## State Challenges

The design separates validated entities from the latest customer request. Direct questions do not erase booking state. Explicit totals replace old totals; relative updates apply once. Escalation and call ending are terminal.

## Speech Variation

Exact names are matched first. A small alias list handles known synthetic speech variants. Constrained fuzzy matching uses a high threshold, and negation remains in the text so “I do not want” cannot become selection.

## Recommendation and Rejection

Recommendations are selected from the current fictional branch and exclude rejected experiences. Comparison questions interrupt pending confirmation and receive a direct answer.

## Safe Booking Creation

The provider receives a session-derived idempotency key. Repeated confirmation returns the same synthetic booking instead of creating a duplicate.

## Payment Verification

Payment state is independent from booking creation:

```text
reservation created → RESERVED
payment provider reports paid → CONFIRMED
```

No payment is performed in this repository.

## CRM Consistency

CRM persistence is keyed by booking ID. The mock stores one masked record and ignores duplicate writes.

## Human Escalation

Explicit human requests, cancellation, and post-visit refund complaints stop normal qualification and preserve context for a teammate.

## Debugging Method

The regression process identifies the first incorrect decision, records state before and after, adds a deterministic reproducer, fixes the root cause, and reruns the authoritative suites.

## Regression Strategy

Private transcripts and provider contracts are not copied. Synthetic tests reproduce the same behavioural categories: aliases, negation, intent switches, memory, arithmetic, repetition, idempotency, payment state, CRM consistency, isolation, and terminal routing.

## Lessons

- state must be explicit;
- latest intent must outrank pending workflow;
- direct answers should not reset progress;
- side effects require idempotency;
- customer-facing responses must match provider truth;
- regression scenarios are production knowledge and must be preserved.

All examples and metrics in this edition are synthetic or test-suite results.

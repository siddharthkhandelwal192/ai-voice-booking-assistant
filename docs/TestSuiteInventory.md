# Public Test Suite Inventory

The latest machine-readable result is `artifacts/test-portfolio-final.json`.

Latest result: **133 passed, 0 failed, 0 skipped; 133 collected**.

| Suite | Tests | Purpose | Regression source | Critical behaviour | Authoritative | CI | Optional infrastructure |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| `test_transcript_normalisation.py` | 14 | Alias and constrained fuzzy matching | Speech variation | Canonical entities, negation, confidence | Yes | Yes | No |
| `test_participant_arithmetic.py` | 21 | Totals, deltas, mixed groups, phone normalisation | Conversation corrections | Arithmetic and duplicate delivery safety | Yes | Yes | No |
| `test_direct_answers_and_interruptions.py` | 13 | FAQ and information-only flow | Conversation recovery | Answer-first routing and state continuity | Yes | Yes | No |
| `test_recommendation_and_rejection.py` | 8 | Recommendation acceptance, rejection, comparison | Sales regressions | Exclusion and intent switching | Yes | Yes | No |
| `test_availability_and_booking.py` | 10 | Slot search and booking lifecycle | Booking regressions | Missing-field order, contact timing, idempotency | Yes | Yes | No |
| `test_payment_crm_and_idempotency.py` | 8 | Payment and CRM state | Integration incidents | Truthfulness and duplicate prevention | Yes | Yes | No |
| `test_handoff_termination_and_isolation.py` | 11 | Handoff, end state, isolation | Safety regressions | Terminal routing and no state leakage | Yes | Yes | No |
| `test_api_contract.py` | 8 | FastAPI and OpenAPI contracts | Transport regressions | Validation and slim response contract | Yes | Yes | No |
| `test_synthetic_regression_matrix.py` | 34 | Broad scenario matrix | Combined acceptance coverage | Direct routes, memory, natural language, diagnostics | Yes | Yes | No |
| `test_repository_privacy.py` | 6 | Repository publication guard | Confidentiality audit | Secrets, PII, synthetic configuration, closed gate | Yes | Yes | No |

There are no skipped tests and no test requires a private service.

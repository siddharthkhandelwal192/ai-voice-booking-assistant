# GitHub Release Guide

## Suggested Metadata

- **Repository name:** `ai-voice-booking-assistant`
- **Visibility:** public only after approval
- **Description:** `Sanitised production-style FastAPI voice-booking backend with deterministic state, provider mocks, idempotency, and regression tests.`
- **Topics:** `fastapi`, `python`, `voice-ai`, `conversational-ai`, `state-machine`, `booking-system`, `pytest`, `openapi`, `idempotency`, `portfolio`
- **Homepage:** leave blank until an approved public demo exists
- **Social preview:** `docs/assets/social-preview.png`

## Suggested Release

- **Title:** `AI Voice Booking Assistant — Portfolio Edition v1.0`
- **Notes:** Fresh-history sanitised edition with fictional data, local provider mocks, 133 passing regressions, diagrams, OpenAPI docs, CI, and no private service dependency. Publication rights remain pending approval.

## Branch Protection

Protect `main` with:

- pull request required;
- one approving review;
- required `Public Portfolio CI` and `CodeQL`;
- dismissal of stale approvals;
- conversation resolution required;
- force pushes and deletions disabled;
- linear history preferred;
- administrators included where policy permits.

## Before Creating a Remote

1. Approve `PUBLICATION_APPROVAL_CHECKLIST.md`.
2. Replace CODEOWNERS and security-contact placeholders.
3. Select and approve a licence.
4. Run a clean-clone verification.
5. Re-run dependency, secret, privacy, history, and metadata scans.

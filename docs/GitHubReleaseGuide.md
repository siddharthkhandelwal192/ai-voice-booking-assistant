# GitHub Release Guide

## Repository Metadata

- **Repository name:** `ai-voice-booking-assistant`
- **Visibility:** public
- **Default branch:** `main`
- **Description:** `Privacy-safe FastAPI voice-booking backend demonstrating conversation state, recommendations, idempotent booking, payment transitions, CRM consistency and regression testing.`
- **Topics:** `python`, `fastapi`, `voice-ai`, `conversational-ai`, `state-machine`, `pytest`, `payments`, `crm`, `booking-system`, `artificial-intelligence`
- **Homepage:** leave blank until an approved public demo exists
- **Social preview:** `docs/assets/social-preview.png`

## Release Metadata

- **Tag:** `v1.0.0`
- **Title:** `AI Voice Booking Assistant — Portfolio Edition v1.0.0`
- **Notes file:** `RELEASE_NOTES.md`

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

1. Confirm the authenticated GitHub account and intended owner.
2. Replace the CODEOWNERS and security-contact placeholders with approved public contact details.
3. Run the complete clean-clone verification.
4. Re-run dependency, licence, secret, privacy, history, and metadata scans.
5. Confirm the private internal repository remains unchanged and unconfigured for public access.

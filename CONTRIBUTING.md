# Contributing

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Standards

- Use branches such as `feat/short-name`, `fix/short-name`, or `docs/short-name`.
- Keep deterministic booking and payment decisions separate from response wording.
- Add a regression for every corrected conversation failure.
- Use only fictional sample data.
- Never add private provider contracts, production endpoints, credentials, or customer records.

## Pull Requests

Run `make quality` and `make test`. Explain any changed test ID, assertion, or skip. A pull request may not remove critical coverage without a documented equivalent replacement.

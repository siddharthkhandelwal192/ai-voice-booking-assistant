.PHONY: demo test quality assets

demo:
	python -m uvicorn voice_booking.api:app --reload --host 127.0.0.1 --port 8000

test:
	pytest -q

quality:
	ruff check .
	ruff format --check .
	python -m compileall -q voice_booking tests scripts
	python scripts/repository_guard.py all

assets:
	python scripts/generate_assets.py
	python scripts/repository_statistics.py

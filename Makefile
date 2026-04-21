.PHONY: install run migrate migration test lint format build backfill-booking-totals

install:
	uv sync

run:
	uv run uvicorn src.main:app --host 0.0.0.0 --port 8005 --reload

migrate:
	uv run alembic upgrade head

migration:
	uv run alembic revision --autogenerate -m "$(msg)"

test:
	uv run pytest tests/ -v --cov=src --cov-report=term-missing

lint:
	uv run ruff check src/ tests/

format:
	uv run ruff format src/ tests/

build:
	docker build -t petpulse:latest .

backfill-booking-totals:
	uv run python scripts/backfill_booking_totals.py

compose-up:
	docker compose up --build -d

compose-down:
	docker compose down

compose-logs:
	docker compose logs -f

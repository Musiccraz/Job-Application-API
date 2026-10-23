.PHONY: install lint test migrate seed run

install:
	uv sync

lint:
	uv run ruff check .
	uv run ruff format --check .

test:
	uv run pytest --cov=app --cov-report=term-missing --cov-fail-under=80

migrate:
	uv run alembic upgrade head

seed:
	uv run python -m app.db.seed

run:
	uv run uvicorn app.main:app --reload
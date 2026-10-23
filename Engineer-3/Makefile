install:
	uv sync

lint:
	uv run ruff check
	uv run ruff format --check .

run:
	uv run uvicorn app.main:app --reload

migrate:
	uv run alembic upgrade head

seed:
	uv run python -m app.db.seed

test:
	uv run pytest --cov=app --cov-report=term-missing --cov-fail-under=80
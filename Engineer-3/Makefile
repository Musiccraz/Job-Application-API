.PHONY: install lint test migrate-local seed-local run build up down logs exec migrate seed

# ----- local (no Docker) -----
install:
	uv sync

lint:
	uv run ruff check .
	uv run ruff format --check .

test:
	uv run pytest --cov=app --cov-report=term-missing --cov-fail-under=80

migrate-local:
	uv run alembic upgrade head

seed-local:
	uv run python -m app.db.seed

run:
	uv run uvicorn app.main:app --reload

# ----- Docker -----
build:
	docker compose build

up:
	docker compose up -d --wait

down:
	docker compose down

logs:
	docker compose logs -f

exec:
	docker compose exec app sh

migrate:
	docker compose exec app alembic upgrade head

seed:
	docker compose exec app python -m app.db.seed
# Job Application Tracker API

A FastAPI backend for tracking job applications, companies, interview stages and notes,
with JWT auth, async SQLAlchemy, Alembic migrations, background reminders,
structured JSON logging and health checks.

## Setup

```
make install
copy .env.example .env
```

Generate a secret and put it in `.env` as `JWT_SECRET_KEY`:

```
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

## Run

```
make migrate     # create the database tables
make seed        # sample companies, a demo user and applications
make run         # start the API on http://127.0.0.1:8000
```

Interactive docs: http://127.0.0.1:8000/docs
Demo login: `demo@example.com` / `DemoPass123`

## Test and lint

```
make test        # runs the tests and enforces 80% coverage
make lint
```

## Main endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | /auth/register | Create an account |
| POST | /auth/login | Get a JWT |
| GET | /auth/me | Current user |
| GET, POST | /companies | List and create companies |
| GET, POST | /applications | List (paginated, filterable) and create |
| GET, PATCH, DELETE | /applications/{id} | Read, update, delete one |
| PUT | /applications/{id}/notes | Set or clear notes |
| GET, POST | /applications/{id}/stages | List and add interview stages |
| PATCH, DELETE | /applications/{id}/stages/{stage_id} | Update or delete a stage |
| POST | /reminders/run | Start reminder processing (202) |
| GET | /reminders | List reminder logs |
| GET | /health | Liveness |
| GET | /readiness | Readiness, checks the database |

List filters: `skip`, `limit`, `status`, `company_id`, `q` (search by role).

## Rules worth knowing

- Users only see their own applications. Other users' records return 404.
- Status moves: Applied to Interview, Rejected or Withdrawn. Interview to Offer, Rejected or Withdrawn.
  Offer to Rejected or Withdrawn. Rejected and Withdrawn are final (409 otherwise).
- Reminders are created for applications in Applied for 7+ days, one per 7-day period.
- Every response has an `X-Trace-ID` header that matches the `trace_id` in the JSON logs.

## Database

See [docs/db-diagram.md](docs/db-diagram.md).
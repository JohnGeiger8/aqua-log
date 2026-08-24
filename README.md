# AquaLog

AquaLog is a local-first aquarium management application for tracking tanks, livestock, water parameters, maintenance, stocking plans, and recurring care tasks. The MVP is designed for a single owner and multiple related tanks, while keeping the data model ready for future multi-user support.

## Current status

The FastAPI backend and initial database schema are under active development. The planned Angular frontend is not yet present in this clone. AI-assisted trend analysis and disease-photo diagnosis are future ideas, not part of the MVP.

## Architecture

- **API:** FastAPI, with one router per resource under `backend/routers/`
- **Persistence:** SQLAlchemy and Alembic; SQLite by default, with a PostgreSQL-compatible schema
- **Schemas:** Pydantic request and response models under `backend/schemas/`
- **Business logic:** service modules under `backend/services/`
- **API contract:** [`docs/api_spec.md`](docs/api_spec.md)
- **Data model and durable decisions:** [`docs/data_model.md`](docs/data_model.md)

The API uses `/api/v1` and returns the envelope `{ "data": ..., "error": null }` for successful responses.

## Backend setup

Python 3.11 or newer is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
```

Run migrations, seed the local database, and start the API from the backend directory:

```bash
cd backend
alembic upgrade head
python seed.py
uvicorn main:app --reload
```

Then open `http://127.0.0.1:8000/docs` or check `http://127.0.0.1:8000/api/v1/health`.

To use a database other than the default `backend/aqualog.db`, set `DATABASE_URL` before running migrations or the application.

## Verification

There is not yet an automated test suite. Before considering a documentation-only change complete:

```bash
cd backend
python -m compileall .
```

For behavior changes, add focused tests as the relevant feature is implemented and verify the health endpoint locally.

## Documentation map

- [`docs/data_model.md`](docs/data_model.md) — schema, relationships, and data-model decisions
- [`docs/api_spec.md`](docs/api_spec.md) — endpoint and payload contract
- [`CLAUDE.md`](CLAUDE.md) — historical project context; `README.md` and `docs/` are the durable project truth
- [`AGENTS.md`](AGENTS.md) — operating instructions for coding agents

## Scope boundaries

The MVP intentionally excludes authentication, mobile apps, community features, hardware integrations, and AI/ML features. Keep routers thin, put business logic in services, and avoid SQLite-specific design choices that would impede a later PostgreSQL migration.

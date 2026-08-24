# AquaLog — Project Context for Claude Code

## What This Is

AquaLog is a personal aquarium management web app. It tracks water parameters, livestock, stocking plans, maintenance history, and recurring tasks (both tank-specific and general household tasks like pet medication schedules).

The primary user is the developer — a serious planted freshwater hobbyist with a 55-gallon display tank and a 20-gallon sump. The app is self-hosted and local-first.

Long-term goals include AI-powered features (parameter trend analysis, disease photo diagnosis via computer vision) and potential release to the broader aquarium hobby community.

---

## Tech Stack

| Layer      | Technology                                      |
|------------|-------------------------------------------------|
| Frontend   | Angular (latest stable)                         |
| Backend    | FastAPI (Python)                                |
| Database   | SQLite (MVP) — schema designed to migrate to PostgreSQL |
| ORM        | SQLAlchemy with Alembic for migrations          |
| Hosting    | Self-hosted, cheap VPS (Railway or Render)      |

---

## Project Structure

```
aqua-log/
├── CLAUDE.md               ← This file
├── docs/
│   ├── data_model.md       ← Full database schema and design decisions
│   ├── api_spec.md         ← All FastAPI endpoints, request/response shapes
│   └── features/           ← Per-feature specs (added as features are built)
├── backend/
│   ├── main.py             ← FastAPI app entry point
│   ├── models/             ← SQLAlchemy models (one file per table/resource)
│   ├── routers/            ← FastAPI routers (one file per resource)
│   ├── schemas/            ← Pydantic request/response schemas
│   ├── services/           ← Business logic (alerts, next_due_at computation, etc.)
│   ├── db.py               ← Database connection and session management
│   └── seed.py             ← Seeds default user and tank on first run
└── frontend/
    ├── src/
    │   ├── app/
    │   │   ├── core/       ← Services, interceptors, guards
    │   │   ├── shared/     ← Shared components, pipes, directives
    │   │   └── features/   ← Feature modules (one folder per feature)
    │   └── environments/
    └── angular.json
```

---

## Key Architecture Decisions

**Single user, multi-user-ready schema.** MVP has one hardcoded default user seeded at startup. Every database table includes `user_id` so adding auth later requires only middleware + a login UI — no schema migration.

**Multi-tank-ready schema, single tank for MVP.** Tanks have `parent_tank_id` and `tank_role` (display/sump/refugium/quarantine/standalone). The MVP user has one display tank and one sump. The sump appears as a subordinate component on the display tank's dashboard — maintenance and tasks for both are grouped together.

**One row per parameter reading.** `parameter_readings` stores one row per parameter type per session (not one row per full test session). This makes per-parameter queries and charting straightforward.

**Stored `next_due_at` on recurring tasks.** Computed and stored on each task completion rather than derived on every read. Simplifies "what's due today" queries.

**Rule-based alerts only (MVP).** Alerts are derived at request time by comparing the most recent reading per parameter against configured thresholds. No ML for MVP — that comes later.

**Alerts are not stored.** `GET /tanks/{id}/alerts` computes and returns current violations on demand. No alerts table.

**Soft deletes for tanks and recurring tasks only.** All other resources are hard-deleted. Livestock uses a `status` field (`active`/`removed`) rather than deletion.

---

## API Conventions

- Base URL: `/api/v1`
- All responses use a standard envelope: `{ "data": ..., "error": null }`
- Timestamps are ISO 8601 UTC strings
- `recorded_at` / `performed_at` / `completed_at` are user-supplied; `created_at` / `updated_at` are server-set
- See `docs/api_spec.md` for all endpoints

---

## Database

- SQLite for MVP (file-based, zero-config)
- SQLAlchemy ORM with Alembic migrations
- A default user and default tank are seeded on first run (`seed.py`)
- All tables use UUID primary keys
- Schema designed to migrate to PostgreSQL without changes (avoid SQLite-specific syntax)

---

## What's In Scope for MVP

- Tank profile (display + sump)
- Water parameter logging with charts
- Rule-based parameter alerts with configurable thresholds
- Livestock tracking
- Stocking queue (planned future additions)
- Maintenance log
- Recurring task tracker (tank-specific and general)

## What's NOT In Scope for MVP

- Auth / login / registration
- AI/ML features (trend analysis, disease diagnosis, chat)
- Mobile app
- Multi-user support (schema ready, UI/API not built)
- Fish compatibility checking
- Hardware / smart home integrations
- Community or sharing features

---

## Coding Conventions

- Python: follow PEP 8, use type hints everywhere
- FastAPI: one router file per resource in `backend/routers/`, registered in `main.py`
- Pydantic schemas in `backend/schemas/` separate from SQLAlchemy models
- Business logic (alert computation, `next_due_at` calculation, etc.) lives in `backend/services/`, not in routers
- Angular: use standalone components, signals for state where appropriate, Angular HttpClient for API calls
- No `any` types in TypeScript
- Feature modules in `frontend/src/app/features/` — one folder per MVP feature

---

## Running Locally

> Update this section as the project is set up.

```bash
# Backend
cd backend
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn main:app --reload

# Frontend
cd frontend
npm install
ng serve
```

# Agent operating guide

## Read first

1. `README.md`
2. `docs/data_model.md`
3. `docs/api_spec.md`
4. The relevant models, schemas, router, service, and migration for the requested change

`README.md`, `docs/`, source code, migrations, and tests are the project truth. Treat `CLAUDE.md` as supporting historical context; do not put new architecture only in this file.

## Working rules

- Preserve the single-user MVP while keeping the existing multi-user-ready schema.
- Keep route handlers thin; business logic belongs in `backend/services/`.
- Keep Pydantic schemas separate from SQLAlchemy models.
- Use type hints and follow existing FastAPI response and error conventions.
- Do not introduce authentication, AI/ML features, or new infrastructure unless the task explicitly requires it.
- Do not add dependencies or rewrite existing migrations without explicit approval.
- Keep changes small and do not modify unrelated uncommitted work.

## Commands

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
alembic upgrade head
python seed.py
uvicorn main:app --reload
```

Current baseline verification:

```bash
cd backend
python -m compileall .
```

## Completion checks

- Relevant code compiles and any applicable tests pass.
- API or data-model changes are reflected in `docs/api_spec.md` or `docs/data_model.md`.
- A new schema change has an Alembic migration and does not rely on SQLite-only behavior without an explicit decision.
- No secrets, local databases, virtual environments, caches, or generated files are committed.
- Report commands run, results, and any validation that could not be completed.

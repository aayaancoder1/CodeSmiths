# CodeSmiths backend

The FastAPI service lives in `app/`. From the repository root, generate an isolated local `.env` with `node backend/create-phase4-env.mjs`, then run `docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml up -d --build --wait`. The migration container applies Alembic migrations before the API and worker start. The API is at `http://127.0.0.1:18002`.

For local Python tests, install Python 3.12 and uv, then run `uv sync --directory backend --locked --python 3.12 --group dev`. The virtual environment is `backend/.venv`; set `PYTHONPATH=backend` when running tests from the repository root. The root README lists the verification commands.

This is an isolated development stack. Phase 5 production hardening remains in progress; do not connect real organizational data or publicly deploy it.

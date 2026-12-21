# Developer guide

This is a reproducible **fictional-data** local setup. It is not a production deployment recipe. Run commands from the repository root in PowerShell unless a step says otherwise.

## Prerequisites and first start

Install a working Docker Desktop Linux engine and Compose (tested with v5.8.1), Node.js `^20.19.0 || >=22.12.0` as required by locked Vite (tested with v24.19.0), Python 3.12 and `uv`. Start Docker Desktop before Compose. The first-run generator creates an ignored `.env` with random local credentials and refuses to overwrite an existing one:

```powershell
node backend/create-phase4-env.mjs
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml config --quiet
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml up -d --build --wait
npm ci
npm run dev -- --host 127.0.0.1 --port 43179
```

The browser uses `http://127.0.0.1:43179`; the local API is `http://127.0.0.1:18002`. Compose starts PostgreSQL, Redis, Qdrant, Neo4j, migration, API and worker. Migration runs before the API and worker. To check health, run `docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml ps` and open `/ready` on the API. The model key is optional; without it, upload, indexing, source search and graph remain usable, while generated answers report unavailability. See `audit/phase4/LOCAL_SETUP.md` for safe test-key injection.

If `.env` already exists, do not rerun the generator. Inspect variable **names**, never paste secret values into an issue or log. The generator writes `P4_POSTGRES_PASSWORD`, `P4_REDIS_PASSWORD`, `P4_NEO4J_PASSWORD`, `SECRET_KEY` and matching local connection settings. The runtime overlay supplies container hostnames and storage paths. Staging adds `FRONTEND_ORIGIN=https://codesmiths.test:18443` and mounts ignored local files for signing, optional Gemini and metrics tokens. The core settings and production-default rejection logic are in `backend/app/config/config.py`.

## Tests and build

```powershell
uv sync --directory backend --locked --python 3.12 --group dev
$env:PYTHONPATH='backend'
backend/.venv/Scripts/python.exe -m pytest backend/tests audit/phase4/tests -q --disable-warnings --tb=line
npm run lint
npm run build
```

`npm ci` and `uv sync --locked` consume the committed lockfiles. Hosted `.github/workflows/verify.yml` repeats clean dependency installation, backend tests, lint/build, browser smoke, secret scan, staging configuration checks and fixable-high scans on fresh backend and frontend images. The staging-config job includes the frontend image gate; its name is broader than that one check. Review every job before merging.

## Repository map

| Path | Purpose |
| --- | --- |
| `src/` | React routes, themes and workspace UI. |
| `backend/app/api/` | Active FastAPI endpoints. |
| `backend/app/services/`, `backend/app/workers/` | Ingestion, authorization, retrieval, grounded answers and durable indexing. |
| `backend/app/models/`, `backend/alembic/` | Authoritative data model and migrations. |
| `backend/compose.phase4.yml`, `backend/compose.staging.yml` | Local runtime and isolated staging overlays. |
| `demo/northstar/` | Fictional dossier, questions and browser verification script. |
| `learning/` | Progressive codebase handbook. |
| `audit/phase1/` through `audit/phase6/` | Assessment, design, implementation and release evidence. |

Older experimental GraphRAG and agent modules remain in the repository. Check `backend/app/main.py` and `src/routes/AppRoutes.jsx` before assuming a module is mounted in the current product.

## Common failures

| Symptom | Check |
| --- | --- |
| Docker pipe not found | Start Docker Desktop's Linux engine, then rerun `docker info`. |
| Compose says variable missing | Generate the ignored root `.env` on first setup; do not fill with production credentials. |
| API `/ready` is 503 | Inspect Compose service health and migration result; PostgreSQL/Redis must be healthy and Qdrant/Neo4j reachable. |
| Upload succeeded but search is empty | Wait for the indexing job's **completed** state; check its failure message, active version and source permissions. |
| Source search works but Ask cannot generate | The optional Gemini test key may be absent or provider access unavailable. Do not present a generated answer as successful without seeing it. |
| Browser rejects local HTTPS | Trust only the disposable staging CA described in the staging guide; do not disable TLS verification for a real deployment. |
| Frontend build fails after dependency changes | Re-run `npm ci` against the lockfile and inspect Node version; do not edit generated `node_modules`. |

Use `audit/phase5/OPERATIONS_RUNBOOK.md` for outage and restore procedures. Stop services without deleting named volumes if you intend to keep your synthetic workspace; `down -v` removes those volumes.

# CodeSmiths

CodeSmiths is a development-stage organizational knowledge workspace. In an authenticated local workspace, users can upload documents, wait for indexing, search source passages, explore extracted relationships, ask questions, and inspect cited evidence. A separate public demo shows the interface without accessing workspace data.

**Readiness:** Phase 4 is an isolated development baseline. Phase 5 hardening is in progress. Do not use real organizational data or deploy publicly. See [Phase 4 limitations](audit/phase4/KNOWN_LIMITATIONS.md) and [implementation evidence](audit/phase4/IMPLEMENTATION_REPORT.md).

## What works locally

- Account registration, revocable sessions, workspace owner/member invitations, document permissions, and owner audit access.
- Validated TXT, Markdown, PDF and DOCX upload, durable indexing jobs, local embeddings, tenant-scoped passage search, document replacement/history/preview and deletion. PDF and DOCX have isolated HTTP verification; DOCX also has browser verification.
- Provenance-bearing graph relationships from explicit statements in documents, scoped to accessible sources.
- Saved inquiries and optional Gemini 2.5 Flash answers with source quotes. The app abstains when evidence is insufficient and reports model unavailability honestly. Exact quotation is checked against the passage supplied to the model; semantic support for every generated claim is not independently proved.
- Responsive light and dark interfaces for the real workspace and labeled demo.

External connector sync remains disabled. File upload is the only working integration. Hosted CI now checks tests, builds, browser smoke, dependencies, secrets, application code and the backend image. An independent security review and isolated cold backup/restore drill are recorded under [Phase 5](audit/phase5/OUTSTANDING_CHECKLIST.md). Aggregate monitoring, production deployment controls and a verified account-recovery channel remain incomplete.

## Local setup

Use Docker Desktop and the isolated Compose files. From the repository root in PowerShell:

```powershell
node backend/create-phase4-env.mjs
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml up -d --build --wait
npm ci
npm run dev -- --host 127.0.0.1 --port 43179
```

The environment generator is for first setup and refuses to overwrite `.env`. It creates random local-only credentials; review the generated variable names before setting optional services. Compose applies database migrations before starting the API and worker. The frontend runs at `http://127.0.0.1:43179`; the API binds to `127.0.0.1:18002`. Compose uses separate local volumes and loopback-only ports. Never commit `.env` or use production credentials in this stack.

Gemini is optional for startup and indexing. A test key must be provided to the isolated API container for generated answers; follow the exact key-handling steps in [local setup](audit/phase4/LOCAL_SETUP.md). The worker receives no Gemini key.

## Verification

```powershell
uv sync --directory backend --locked --python 3.12 --group dev
$env:PYTHONPATH='backend'
backend/.venv/Scripts/python.exe -m pytest backend/tests audit/phase4/tests -q --disable-warnings --tb=line
npm run lint
npm run build -- --outDir audit/phase5/build
```

The [Phase 4 test report](audit/phase4/TEST_RESULTS.md) records live HTTP, retrieval and Playwright journeys. `audit/phase4/tests/live_model_eval.py` uses only disposable synthetic documents for model evaluation. Phase 1–3 reports remain under `audit/`.

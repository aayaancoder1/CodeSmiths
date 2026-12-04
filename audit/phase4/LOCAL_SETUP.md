# Phase 4 isolated local environment

The disposable stack uses Compose project `codesmiths-phase4-local`, separate volumes, and loopback ports: PostgreSQL 15432, Redis 16379, Qdrant 16333, Neo4j 17687, and API 18002. The generated root `.env` contains local random credentials and is ignored by Git. Never use shared or production data.

From the repository root in PowerShell:

```powershell
node backend/create-phase4-env.mjs
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml up -d --build --wait
$env:PYTHONPATH='backend'
audit/phase1/runtime/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
npm run dev -- --host 127.0.0.1 --port 43179
```

The environment generator refuses to overwrite an existing `.env`; on later starts, omit that first command. Apply migrations through `0007_workspace_invitations` before using the API. The worker runs in Compose. `/health` and `/ready` returned 200 in the isolated test. The frontend uses its local API proxy. Stop with `docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml down`; retain volumes unless intentionally discarding this synthetic environment.

## Optional live model verification

Live Phase 4 verification used a securely configured test key inside the isolated API container. To repeat source-backed generation, obtain a key in your own Google AI Studio account and enter it only in the terminal running these commands:

```powershell
$env:GEMINI_API_KEY = Read-Host 'Gemini test API key' -MaskInput
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml up -d --no-deps --force-recreate api
```

Run the source-backed Ask journey in the local synthetic workspace, then clear the variable with `Remove-Item Env:GEMINI_API_KEY` and recreate the API container. The key goes only to the local API container and Google's Gemini API when generation is requested; the worker receives an empty key. Do not paste or commit the key. Without it, ingestion, indexing, vector search, graph inspection, and no-evidence abstention work; an evidence-backed Ask returns an honest service-unavailable response. The narrow live evaluation and remaining quality limits are documented in `AI_EVALUATION_REPORT.md`.

`test_graph_rag.py` performs a global graph delete. It refuses to run without `P4_DISPOSABLE_GRAPH=1` and the isolated Neo4j URL. Never run it against a shared graph. Windows Application Control blocks local `lxml` import for DOCX; the container is used for runtime parsing. TXT ingestion and parser tests are verified.

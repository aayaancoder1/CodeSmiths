# Phase 4 local environment (in progress)

The Phase 4 stack is isolated under Docker Compose project `codesmiths-phase4-local`. It uses separate named volumes and loopback-only ports. The generated root `.env` is ignored by Git and contains local-only random credentials. Do not copy it into reports or commits.

From the repository root:

```powershell
node backend/create-phase4-env.mjs  # first setup only; refuses to overwrite .env
docker compose --env-file .env -f backend/compose.phase4.yml up -d --wait
$env:PYTHONPATH=(Get-Location).Path + ';' + (Join-Path (Get-Location).Path 'backend')
audit/phase1/runtime/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
```

On 2 December 2026 the Docker engine was available (29.8.2). After Docker registry access was restored, all four isolated containers started healthy: PostgreSQL at `127.0.0.1:15432`, Redis at `127.0.0.1:16379`, Qdrant at `127.0.0.1:16333`, and Neo4j at `127.0.0.1:17687` (browser UI at `127.0.0.1:17474`). PostgreSQL `pg_isready`, authenticated Redis `PING`, and Qdrant `/healthz` passed. Migration `0001_initial` is current. The full FastAPI process started on `127.0.0.1:18001`; both `/health` and `/ready` returned 200. This verifies service connectivity, not ingestion or AI correctness.

The optional DOCX dependency is unavailable in this Windows Python environment because Application Control blocks `lxml`'s binary module. Its import is deferred until a DOCX is actually parsed; TXT, Markdown and PDF startup paths remain available. All 16 existing parser tests passed. The existing FastAPI `TestClient` health tests stalled and were interrupted; live HTTP health/readiness checks above were used instead.

The root `test_graph_rag.py` contains a global graph deletion. It now refuses to run unless `P4_DISPOSABLE_GRAPH=1` and `NEO4J_URI=bolt://127.0.0.1:17687` are both set. It has not been executed.

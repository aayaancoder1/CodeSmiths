# Phase 4 local environment (in progress)

The Phase 4 stack is isolated under Docker Compose project `codesmiths-phase4-local`. It uses separate named volumes and loopback-only ports. The generated root `.env` is ignored by Git and contains local-only random credentials. Do not copy it into reports or commits.

From the repository root:

```powershell
node backend/create-phase4-env.mjs  # first setup only; refuses to overwrite .env
docker compose --env-file .env -f backend/compose.phase4.yml up -d --wait
$env:PYTHONPATH=(Get-Location).Path + ';' + (Join-Path (Get-Location).Path 'backend')
audit/phase1/runtime/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
```

On 2 December 2026 the Docker engine was available (29.8.2). After Docker registry access was restored, all four isolated containers started healthy: PostgreSQL at `127.0.0.1:15432`, Redis at `127.0.0.1:16379`, Qdrant at `127.0.0.1:16333`, and Neo4j at `127.0.0.1:17687` (browser UI at `127.0.0.1:17474`). PostgreSQL `pg_isready`, authenticated Redis `PING`, and Qdrant `/healthz` passed. Migrations through `0004_document_jobs` are applied. The full FastAPI process started on `127.0.0.1:18002`; `/health` and `/ready` returned 200.

The local HTTP journey in `audit/phase4/tests/auth_http_smoke.py` passed against the isolated API: account registration and login, session revocation, forged tenant headers, two same-title uploads with persisted originals, tenant-scoped document listing, and cross-workspace job status denial. Uploads return a real pending indexing job ID. The PostgreSQL-backed claim/retry test passed. `audit/phase4/tests/indexing_http_smoke.py` passed the upload → durable claim → local FastEmbed vector → Qdrant upsert → completed job journey. A separate Qdrant test verified that a tenant-filtered search finds the synthetic chunk and a different tenant filter returns no result. The continuously running local worker consumed the remaining synthetic jobs; PostgreSQL reported five completed indexing jobs and Qdrant reported five points at that check. The model runs locally without an AI API key.

From the repository root, run the API and worker in separate terminals after starting Compose and applying migrations:

```powershell
$env:PYTHONPATH='backend'
audit/phase1/runtime/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 18002
```

```powershell
$env:PYTHONPATH='backend'
audit/phase1/runtime/Scripts/python.exe -m app.workers.document_index
```

This verifies ingestion and vector indexing, not ACL-safe retrieval, graph provenance, grounded answers, or AI execution. Ask, stats, and graph API routes intentionally return 503 to authenticated callers until those paths enforce document ACLs and tenant-scoped retrieval. The worker currently handles only document indexing. Real data must not be used until remaining security and lifecycle work is completed.

The optional DOCX dependency is unavailable in this Windows Python environment because Application Control blocks `lxml`'s binary module. Its import is deferred until a DOCX is actually parsed; TXT, Markdown and PDF startup paths remain available. All 16 existing parser tests passed. The existing FastAPI `TestClient` health tests stalled and were interrupted; live HTTP health/readiness checks above were used instead.

The root `test_graph_rag.py` contains a global graph deletion. It now refuses to run unless `P4_DISPOSABLE_GRAPH=1` and `NEO4J_URI=bolt://127.0.0.1:17687` are both set. It has not been executed.

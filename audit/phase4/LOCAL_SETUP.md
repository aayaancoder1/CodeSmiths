# Phase 4 local environment (in progress)

The Phase 4 stack is isolated under Docker Compose project `codesmiths-phase4-local`. It uses separate named volumes and loopback-only ports. The generated root `.env` is ignored by Git and contains local-only random credentials. Do not copy it into reports or commits.

From the repository root:

```powershell
node backend/create-phase4-env.mjs  # first setup only; refuses to overwrite .env
docker compose --env-file .env -f backend/compose.phase4.yml up -d --wait
$env:PYTHONPATH=(Get-Location).Path + ';' + (Join-Path (Get-Location).Path 'backend')
audit/phase1/runtime/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
```

On 2 December 2026 the Docker engine was available (29.8.2), and the cached `postgres:16` image started healthy on `127.0.0.1:15432`. Migration `0001_initial` applied successfully to the disposable database. Redis, Qdrant and Neo4j could not be pulled: Docker Desktop could not resolve `registry-1.docker.io`. Restore Docker Desktop DNS/proxy access, then verify with `docker pull redis:7-alpine` and rerun the Compose command. Do not substitute shared containers or production services.

The root `test_graph_rag.py` contains a global graph deletion. It now refuses to run unless `P4_DISPOSABLE_GRAPH=1` and `NEO4J_URI=bolt://127.0.0.1:17687` are both set. It has not been executed.

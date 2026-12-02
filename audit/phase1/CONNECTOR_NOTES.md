# Connector Agent — static integration assessment

Scope: read-only code inspection; no external service calls, credentials, database changes, or application edits. Findings below are static unless explicitly marked otherwise.

## Actual runtime boundaries

- The documented entry point is `python demo_server.py` (root cwd). It registers only the ask module, which actually exposes `/api/ask`, `/api/stats`, `/api/graph`, plus demo `/health` (`demo_server.py:50-58`). Its module docstring incorrectly says only ask and health. It deliberately avoids PostgreSQL/Celery dependencies (`demo_server.py:2-6`).
- Full ingestion API uses `app.main:app` with `backend` importable and repository root also importable for `backend.*` AI imports (`backend/app/main.py:5-23,111-118`). A candidate root command is `python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000`. Startup verification belongs to the parent runtime review.
- Frontend is React 18, not the README React 19 badge (`package.json:14-16`). `npm run dev` uses port **3000**, not README's 5173 (`vite.config.js:7-12`). Dev proxy forwards `/api` only to localhost:8000; full ingestion endpoints are `/documents`, `/connectors`, `/permissions`, `/audit`, `/jobs`, not under `/api` (`backend/app/main.py:111-118`). Existing UI does not call those routes.
- Backend composition is materially incomplete: `backend/docker-compose.yml:3-24` starts PostgreSQL and Redis only. No application/worker, Qdrant, Neo4j, reverse proxy, TLS, probes or deployment pipeline are defined there. README separately suggests Qdrant/Neo4j Docker commands, without persistent volumes. No Dockerfile, CI YAML, requirements.txt or Python lock file was found by filename inventory (root package-lock.json exists).

## External dependencies and configuration

| Dependency | Purpose / configuration | Assessment |
|---|---|---|
| PostgreSQL | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`; config.py:32-47 | Required for full ingestion API; local Compose volume exists. Defaults are development credentials, not production-safe. |
| Redis | `REDIS_HOST`, `REDIS_PORT`, `REDIS_DB`, `REDIS_PASSWORD`; config.py:49-59 | Celery broker/results and indexing Pub/Sub; default no authentication, Compose publishes host port. |
| Celery worker | `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`; celery_app.py:5-26 | Task discovery exists; worker process must run separately. Candidate: `python -m celery -A app.jobs.celery_app:celery_app worker --loglevel=info` from backend with root on PYTHONPATH; Windows pool compatibility unverified. |
| Qdrant | ask.py:76 and 150 | Hardcoded localhost:6333 and `company_brain_demo`; API key and remote URL cannot be supplied to this route through settings. |
| Neo4j | `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`; ask.py:82-86 | Actual DB integration; weak development fallback password exists. Values must be supplied through process environment on demo path; no general dotenv loading there. |
| Sentence Transformers | provider imported at ask.py:71-75 | Local model inference, model acquisition/cache required. No cloud key; package absent from Poetry manifest. |
| Gemini | `GEMINI_API_KEY`; synthesis.py:10-35 | Genuine remote generation using fixed model `gemini-2.5-flash`. Reads process env or cwd `.env` with simplistic line parsing. Missing key throws on synthesis. No request deadline, retry/backoff, cost limit, or model configuration. SDK package absent from manifest. |
| Google Drive / Notion / Slack / Jira | connector config dictionaries | Mock adapters; supplying credentials does not make them real integrations. |

`backend/pyproject.toml:6` declares a README not present in backend. Manifest includes FastAPI, SQLAlchemy, asyncpg, Alembic, Celery, Redis, parsing libraries, JWT/cryptography and prometheus-client, but omits sentence-transformers, qdrant-client, neo4j, google-generativeai needed by AI runtime. Alembic uses a synchronous PostgreSQL URL (`backend/alembic/env.py:23,46`) but manifest only declares asyncpg; sync DBAPI installation is another reproducibility gap. README's `pip install -r requirements.txt` points to an absent file, and its alternative AI pip command omits the full ingestion stack. Python dependency constraints are not a reproducible resolved environment. The frontend lint script references ESLint without an ESLint dependency (`package.json:9,18-26`).

## Connector feature classification

| Feature | Static classification | Evidence / consequence |
|---|---|---|
| File upload conversion | Implemented; end-to-end unverified | file_upload.py:42-53 constructs ConnectorDocument from real bytes; `fetch_documents` returns configured objects, and health returns constant true (:21-40). |
| Google Drive sync | Mocked | google_drive.py:14-17 simulates auth; :24-55 returns hardcoded fake PDF/DOCX byte streams; those are not valid files and are expected to fail real parsers. Health always true (:64-67). |
| Notion sync | Mocked | notion.py:21-53 returns two fixed Markdown docs; incremental cutoff hardcoded (:55-59); health always true. |
| Slack export | Mocked | slack_export.py:22 onward returns one hardcoded chat document; export path is merely read/logged, no archive parsing. |
| Jira export/API | Mocked | jira_export.py:21-39 returns one hardcoded ticket; health always true (:47-49). |
| Connector registry/listing | Implemented; end-to-end unverified | api/connectors.py:15-23 exposes names; it does not prove operational connections. |
| Async connector sync | Partially implemented | api/connectors.py:48-62 commits syncing state then dispatches Celery; broker failure leaves stale state. Read-then-write exclusion is not atomic. |
| Indexing publication | Implemented publisher, integration unfinished | events/publisher.py:53-69 synchronously publishes Redis Pub/Sub from async function. Search for subscribe/listen and channel usage found no consumer under backend/app or backend/brain; events can be dropped with no subscriber and no durable retry/outbox. |

## UI service boundary

- Actual fetch calls exist for chat, stats and graph (`src/services/chatService.js:15-24`, dashboardService.js:10-21, graphService.js:15-20).
- Chat omits session and tenant identity from request body; backend defaults tenant; chat history returns a timed greeting, not persisted conversations (`chatService.js:19,40-52`).
- Dashboard ingestions are fixed three filenames, independent of actual database state (`dashboardService.js:29-34`).
- Document inspection returns hardcoded unrelated security prose for arbitrary document IDs (`documentService.js:10-27`).
- Admin permission update resolves success without a request (`adminService.js:28-33`); contributors are fixed fixture data. Analytics metrics and percentiles are entirely fixed (`analyticsService.js:10-36`).
- Graph response is real if dependencies work, but topology endpoint fetches every node/relationship without tenant filtering or pagination (`backend/app/api/ask.py:313-354`). Frontend filtering is client-side after the full download (`graphService.js:60-65`).

## Prioritized findings

1. **Critical — unauthenticated/global graph exposure.** Demo server has no identity middleware; `/api/graph` returns all properties of all nodes/relationships, and stats aggregates all tenants (`ask.py:261,271,275,329,341`). Full app middleware does not add filters to these queries. Treat graph endpoint as a cross-tenant data exposure path; live exploit not attempted.
2. **High — caller-chosen tenant.** Ask request accepts any string tenant and defaults to demo tenant (`ask.py:20-22,149-157`); UI does not convey authenticated identity. Retrieval tenant filters alone do not authenticate the caller.
3. **High — disconnected ingestion/indexing boundary.** Redis Pub/Sub publisher has no registered consumer found; successful ingestion cannot establish availability in the demo Qdrant collection. Preserve service abstractions but create a durable, tested wiring contract in Phase 4.
4. **High — operational status can mislead.** `/api/stats` returns ONLINE even if both count queries fail (`ask.py:258-290`); missing LLM key is not checked until synthesis. `/health` confirms only process liveness, full `/ready` checks only PostgreSQL/Redis (`api/health.py:16-39`). Dashboard static file list can still imply successful indexing.
5. **High — unreproducible installation.** Missing Python requirements/lock and AI dependencies, missing sync migration DBAPI, missing referenced backend README. Consolidate actual install/start recipes and run clean-environment CI.
6. **Medium — blocking API work.** async ask handlers directly call synchronous model loading, embedding, Qdrant, Neo4j, and Gemini (`ask.py:127-162`); synchronous Redis publish also runs in async context. Heavy initialization is shared mutable global state; claimed GIL thread-safety (:62) is not a general concurrency lock. No shutdown closes Neo4j/resources.
7. **Medium — raw errors returned to clients.** ask.py:140,220,321,352 and health.py:25,36 include exception strings. Return stable public errors and correlation IDs while retaining sanitized diagnostic detail in logs.
8. **Medium — portability/configuration drift.** config.py:74 embeds an absolute developer Windows storage path; settings rate limit (:77) has no middleware enforcement observed. API version setting is unused in router prefixes. Cwd-dependent `.env` handling differs across components.
9. **Medium — sync reliability.** Commit-before-dispatch can strand syncing state; task retries create new job records (`jobs/tasks.py:41-46,74-79`), and success is returned even when ingestion stats contain errors (:62-63). No beat schedule registers documented cleanup; no cleanup task was run.
10. **Low — documentation overclaim.** README calls product enterprise-grade and asserts graph reasoning/citations without demonstrated production controls; it also lists implemented-but-unwired hybrid retrieval/agent workflows as future work. Clearly distinguish demo, subsystem libraries and shipped functionality.

## History context

Read-only `git log` shows early architecture/context/plan commits, separate backend/frontend/AI/agent contribution streams, and explicit deterministic planner, mock tool adapters and in-memory audit commits. Recent July 6, 2026 commits primarily add screenshots and completion report. This supports a hackathon integration history: modular subsystem engineering followed by a narrower demo integration, rather than a single completed enterprise deployment. History inspection was metadata only; no credentials were printed or recorded.

## Preserve

Preserve the standardized connector document/permission interface, real file conversion, tenant-aware ingestion repositories, explicit connector job tracking, typed API contracts, separate liveness/readiness concept, and genuine Qdrant/Neo4j/Gemini integration adapters. Complete and verify their cross-boundary contracts before expanding integrations.

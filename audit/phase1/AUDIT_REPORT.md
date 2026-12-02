# CodeSmiths Phase 1 assessment — 30 November 2026

## Executive assessment

**Overall health: 26/100.** The repository contains useful modular work, but its shipped UI is a narrow demo around an unverified GraphRAG path, while the larger ingestion backend and agent packages are largely disconnected from that path. Enterprise claims in the README are ahead of authentication, tenant isolation, grounding, operational setup and tests. This score measures present production fitness, not hackathon achievement.

| Dimension | Score / 100 | Weight | Weighted points | Basis |
|---|---:|---:|---:|---|
| Architecture | 42 | 20% | 8.4 | Clear modules, two disconnected servers, no indexing consumer |
| AI engineering | 30 | 20% | 6.0 | Real adapters; prompt lacks source text, heuristic citations, many mocks |
| UI/UX | 25 | 20% | 5.0 | Playwright confirms severe mobile clipping and accessibility violations |
| Security | 10 | 25% | 2.5 | Unauthenticated global graph and caller tenant; update authorization gaps |
| Production readiness | 25 | 15% | 3.75 | Missing install/CI/deployment controls; safe units partly pass |
| **Total** | | **100%** | **25.65 → 26/100** | Conservative rounding |

The displayed overall score is **26/100**; connected AI services remain unavailable, but browser rendering was verified at three viewport sizes. This rubric explicitly weights security most. The strongest aspects are typed interfaces and domain separation; actual Qdrant/Neo4j/Gemini adapters; versioned document/chunk/ACL models; deterministic agent tests; and a coherent four-route demo shell. The five most serious problems are global graph exposure, caller-selected tenant identity, missing source text/citation grounding, disconnected ingestion-to-indexing, and an unreproducible installation/deployment path.

## Actual product and stack

The current product is a demonstration for investigating a small set of company incident documents through chat and a graph. Intended users appear to be staff investigating organizational knowledge. It is not yet a general enterprise knowledge platform. The differentiation worth developing is combining document search, graph relationships and traceable sources, but present graph seeds are filename heuristics and citation attribution is not claim verification.

Frontend: React 18, Vite 5, Tailwind 3, React Router (`package.json`). Backend: FastAPI/Pydantic/SQLAlchemy/Celery in the full path (`backend/pyproject.toml`); a smaller demo FastAPI entry point (`demo_server.py`). Storage and AI: PostgreSQL/Redis for ingestion, Qdrant/Neo4j/SentenceTransformers/Gemini for ask. Agent modules have deterministic planner, verification, audit and simulated tool adapters. See `ARCHITECTURE.md` for actual component and data flow diagrams.

Reusable engineering includes repository/service boundaries, parser/connector interfaces, typed request and domain models, explicit ACL classes, and isolated orchestration packages. Technical debt includes duplicate UI components (`src/components/` and `src/components/ui/`), hardcoded demo collection/model/filenames/tenant, unused mounted pages, fixed metrics/fixtures, disconnected modules, and tracked `node_modules` (6,671 files). Git history shows separate subsystem streams and later demo/screenshot work; design docs describe intended architecture more broadly than the mounted server routes.

## Security and reliability findings

| Severity | Finding and evidence | Impact / recommended action |
|---|---|---|
| **Critical** | Full API identity is asserted through caller headers (`backend/app/middleware/tenant.py`; `backend/app/dependencies/context.py`); offline function probes in `evidence/security_offline_probe.json` accepted arbitrary UUIDs | A caller can impersonate another tenant/user where these headers are trusted. Require verified tokens and bind context server-side. |
| **Critical** | `/api/graph` reads all Neo4j nodes/properties without auth or tenant filter (`backend/app/api/ask.py:313-354`); demo has no auth middleware (`demo_server.py:24-58`) | Potential cross-tenant graph exposure. Disable endpoint until identity, authorization and scoped queries are enforced. Static path verified; live exploit not attempted. |
| **Critical** | Ask accepts caller-controlled `tenant_id` with demo default (`backend/app/api/ask.py:20-22,149-157`) | Qdrant filter cannot establish caller authority. Derive tenant from verified session. |
| **High** | Same-title upload can update a document without write ACL and grant uploader admin (`backend/app/services/ingestion.py:35-73`; `backend/app/api/documents.py:53-63`) | Unauthorized modification risk. Bind immutable source identity and authorize before update. |
| **High** | Vector point ID lacks tenant namespace; delete lacks tenant filter (`backend/embeddings/qdrant_client.py:94-99,174-199`) | Collision/deletion risk in shared collection. Scope IDs and deletion. |
| **High** | Ingestion publishes Redis event before DB commit; no consumer found (`backend/app/services/ingestion.py:169-179`; `backend/app/events/publisher.py`) | Search may never reflect ingested documents. Durable outbox/worker needed. |
| **High** | Ask prompt includes IDs/metadata but no chunk text (`backend/rag/prompt_builder.py:10-22`); citations attach sources to whole answer (`backend/citations/citation_builder.py:10-32`) | Unsupported answers may appear verified. Use evidence passages and claim-level attribution, test abstention. |
| **High** | Login accepts demo email with any password; routes lack guard (`src/pages/Login/Login.jsx:17-40`; `src/routes/AppRoutes.jsx`) | No real authentication. Design/implement identity and API enforcement before exposure. |
| **High** | Upload response awaits ORM object after commit (`backend/app/api/documents.py:65-68`); group ACL branch uses undefined `select` (`backend/app/services/ingestion.py:148`) | Likely upload failures despite stored data and ACL sync failure. Regression tests before repair. |
| **Medium** | Unbounded upload reads and synchronous parse/model/DB work in async handlers (`backend/app/api/documents.py:39`; `backend/app/api/ask.py:127-162`) | Memory and request latency risk. Set limits, use workers/timeouts. |
| **Medium** | Raw exception strings can reach API clients (`backend/app/api/ask.py:140,220,321,352`) | Internal details may leak. Stable public errors and structured logging. |
| **Medium** | Hardcoded default secrets, credentials, storage path (`backend/app/config/config.py:22-74`; `backend/app/api/ask.py:84-86`) | Unsafe defaults and portability. Fail closed in production and use secret management. No live secret values included here. |
| **Medium** | Prompt and graph metadata enter synthesis without tested injection resistance (`backend/rag/prompt_builder.py`; `synthesis.py`) | Instructions from documents may influence responses. Treat retrieved content as untrusted and evaluate attacks. |

No actual live cross-tenant exploit, dependency CVE scan, or secret-history scan was completed; these are static findings with explicit preconditions. No production resources were touched.

## Verification and deployment

Vite production build succeeded (64 modules; 231.23 kB JS, 46.46 kB CSS before gzip). `npm run lint` fails because ESLint is not installed. Thirty-five safe agent unit tests passed; workflow tests fail on missing `Any` import (`agent_orchestration/workflow/workflow_transitions.py:18`). Backend pytest and server startup could not run: Python packages were absent and package installation did not complete in this restricted environment. Docker CLI exists, engine does not respond. Root GraphRAG integration script was intentionally not run because it globally deletes Neo4j nodes (`test_graph_rag.py:32`). Successful frontend compilation does not verify any server feature.

The correct documented commands are `python demo_server.py` and `npm run dev`, but README's port 5173 conflicts with Vite's port 3000. A full backend candidate is `python -m uvicorn app.main:app --app-dir backend` with both root and backend on import path; it requires PostgreSQL/Redis. Demo ask requires Qdrant, Neo4j, model files and Gemini key. `backend/docker-compose.yml` covers only Postgres/Redis; no Dockerfile, CI, Python lock or complete AI manifest exists. README references absent `requirements.txt`. Frontend calls `/api` routes only. Full ingestion routes are not UI wired. No browser screenshots were produced: Playwright package/browser was unavailable and in-app browser loopback timed out. See `UX_AUDIT.md` for evidence limits.

## Priorities

1. Contain data exposure and establish verified identity/tenant boundaries across API, graph, vectors and document listings.
2. Make one isolated ingest → index → retrieve → answer fixture work with exact text spans and honest citations.
3. Make installation, safe tests and CI reproducible; keep destructive integration tests confined to disposable services.
4. Align UI labels, health indicators and product claims with observed behavior; define Phase 2 flows and design system after browser evaluation.
5. Defer additional connectors, hybrid retrieval and agent execution until the core path is reliable.

The detailed inventory is in `FEATURE_MATRIX.md`; sequenced tasks with acceptance criteria are in `REMEDIATION_BACKLOG.md`. Supporting review notes remain in this directory.

## Environment closure update — 30 November 2026

The earlier verification paragraph records the initial Phase 1 state. After an authorized environment-only setup, Playwright captured 15 screenshots across desktop, tablet and mobile; the demo and full FastAPI processes start; Docker Desktop's engine responds; and 42 selected backend parser/chunker/metadata tests pass. The full backend `/ready` remains 503 without isolated PostgreSQL/Redis; demo `/api/graph` remains 503 without the SentenceTransformer package. ESLint tooling now runs and reports 11 source findings. The full backend test run stalled and was interrupted. The newly observed 390 px layout failure lowered UI/UX from 35 to 25 and the weighted overall score from 28 to **26/100**. See `ENVIRONMENT_READINESS.md` and `UX_AUDIT.md` for exact evidence and remaining actions.




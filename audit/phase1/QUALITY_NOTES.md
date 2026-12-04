# Quality, deployment, and history notes (Phase 1)

Scope: repository inspection plus safe local checks on 2026-11-30. No application source changed. These results do not establish that connected database or AI workflows work.

## Verification performed

- Frontend production bundle: `node node_modules/vite/bin/vite.js build --outDir audit/phase1/build` succeeded (64 modules, 231.23 kB JS and 46.46 kB CSS before gzip). This establishes compilation only.
- `npm run lint` fails at launch because `eslint` is not installed, although `package.json:9` advertises a lint script. No ESLint dependency is listed in `package.json:12-28`.
- Python 3.12 in the host and the isolated audit environment have no `pytest`, so backend pytest suite could not be run. Python 3.12 also lacks the backend runtime packages in the default environment. This is an installation blocker, not a test failure.
- Safe, dependency-light agent tests run with `python -m unittest discover -s agent_orchestration/<module>/tests -p 'test_*.py' -v`: planner 7/7, confirmation 8/8, verification 6/6, tool executor 7/7, audit 7/7 pass (35 total). Workflow tests fail during import: `agent_orchestration/workflow/workflow_transitions.py:18` annotates `Any` without importing it. `unittest discover -s agent_orchestration` finds zero tests because the nested directories are not discovered that way; individual directories were invoked.
- Root integration scripts were not run: `test_graph_rag.py:32` issues `MATCH (n) DETACH DELETE n`, which would delete all Neo4j nodes if pointed at a live instance. `test_qdrant.py` and related scripts depend on external services. This is a material test safety issue.
- Docker CLI is installed, but `docker info` cannot connect to Docker Desktop's Linux engine. No database or worker health was verified.

## Test coverage and quality

- Backend tests exist for API health, middleware, parsing, metadata, chunking, file uploads, and permissions (`backend/tests/`). They use `pytest` and many mocked collaborators (`backend/tests/conftest.py:59-69`). No coverage report, frontend component/browser test suite, or repeatable end-to-end test is present in the tracked tree.
- The readiness tests can pass without proving readiness: `backend/tests/test_api_health.py:53-54` accepts either 200 or 503 for the supposedly healthy case, and `:68-69` only asserts a successful response conditionally.
- `package.json:9` promises linting but omits the tool; no JS test script is defined (`package.json:6-11`).
- No tracked `.github` workflow files were found (`git ls-files '.github/**'` returned zero). There is no CI quality gate or deployment workflow in the repository.
- `node_modules` is tracked (6,671 files), while `.gitignore:1` only excludes `.env`. This bloats history, risks platform-specific dependency artifacts, and means running Vite changes tracked cache files. During this assessment, Vite altered tracked `node_modules/.vite/deps` entries; these are tooling side effects, not application edits.

## Installation and deployment

- README startup says `python demo_server.py` and `npm run dev` (`README.md:514,533`); its claimed frontend URL is port 5173 (`README.md:540`), but `vite.config.js:7` sets port 3000. The frontend started locally at `http://127.0.0.1:3000/`.
- README instructs `pip install -r requirements.txt` (`README.md:470`), but no root requirements file is tracked. Backend Poetry manifest (`backend/pyproject.toml`) covers the larger FastAPI service, yet does not declare the GraphRAG runtime packages such as sentence-transformers, Qdrant, Neo4j, or Gemini. No Poetry lockfile is tracked.
- `backend/docker-compose.yml:3-28` defines only Postgres and Redis. Qdrant, Neo4j, backend, frontend, and Celery worker are absent from Compose. Default Postgres credentials are embedded in the Compose example (`:8-11`).
- `backend/alembic/env.py:22` uses a synchronous Postgres URL for migrations, while `backend/pyproject.toml:14` declares `asyncpg` but no synchronous Postgres driver. A clean Poetry install cannot run online migrations as configured.
- `backend/app/config/config.py:69` uses an absolute Windows storage path from a different machine; local upload persistence is unlikely to be portable.
- `demo_server.py:37-47` supplies only health and GraphRAG ask routes. The frontend also calls `/api/stats` and `/api/graph` in its services; demo service launch alone cannot support those screens.

## History and documentation

- Recent history shows a July 2026 hackathon integration and demo conversion (`git log -15`): multiple merges followed by `feat: convert application into production GraphRAG demo` and screenshot/README commits. There is no evidence in those commits of automated release gates.
- `README.md` describes a wider product than the runnable demo, including enterprise dashboard, source inspection, monitoring, and multi-hop citation claims. Treat those as aspirations until connected runtime verification. Existing architecture docs are useful design intent but must be reconciled with the code path actually mounted in each server.

## Recommended action

1. **High:** Add a safe, reproducible test command and CI; fix the workflow import error and strengthen readiness assertions. Keep destructive integration setup isolated to disposable databases.
2. **High:** Provide lockable, complete backend and demo dependency manifests, a working environment example without live secrets, and a setup guide that names both server modes and their required services.
3. **Medium:** Add ESLint dependency/configuration, frontend tests for real workflows, and browser smoke checks.
4. **Medium:** Remove tracked generated dependency/cache artifacts in a later authorized implementation phase and expand ignore rules. Do not conflate this recommendation with an audit-phase code change.

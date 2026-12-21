# CodeSmiths

**Follow an answer back to what your team knows.** CodeSmiths is an organizational knowledge workspace for uploading documents, finding related passages, asking questions and inspecting the evidence behind a response. Its graph makes explicit relationships between named systems and teams navigable. The current release candidate is designed for a restricted demonstration with fictional data.

| Light workspace | Dark mobile workspace |
| --- | --- |
| ![Signed-in documents in the light theme](audit/phase6/screenshots/workspace-documents-light-1440.png) | ![Signed-in documents in the dark theme at mobile width](audit/phase6/screenshots/workspace-documents-dark-390.png) |

The project began as a **team hackathon GraphRAG prototype**. The current authenticated product, evidence interface, ingestion worker, security controls and release checks were built during a later multi-phase rebuild. The [engineering case study](audit/phase6/CASE_STUDY.md) traces the original limitations and subsequent decisions.

## What you can do

- Create an isolated workspace, invite members and manage document permissions.
- Upload TXT, Markdown, PDF or DOCX files; track durable indexing jobs; inspect versions and previews.
- Search authorized source passages and ask optional Gemini 2.5 Flash questions. Answers expose inspectable source quotes and abstain when evidence is insufficient.
- Explore relationships extracted from explicit document statements, with source provenance.
- Revisit saved conversations; use the separate, clearly labeled account-free tour without uploading data.

The tour is illustrative. The signed-in workspace uses the actual backend. External connector sync and forgotten-password recovery are disabled; they are not simulated as working features.

## How an answer is built

```mermaid
flowchart LR
  Upload[Validated upload] --> PG[(PostgreSQL: versions, ACL, jobs)]
  PG --> Worker[Indexing worker]
  Worker --> Q[(Qdrant vectors)]
  Worker --> N[(Neo4j sourced relations)]
  Ask[Signed-in question] --> Retrieve[Tenant-filtered retrieval]
  Q --> Retrieve
  N --> Retrieve
  Retrieve --> Guard[PostgreSQL active-version and ACL recheck]
  Guard --> Model[Optional Gemini answer]
  Model --> Quote[Exact source-quote validation]
  Quote --> UI[Answer and source inspector]
```

PostgreSQL is authoritative for identity, permissions, versions and conversation history. Redis holds transient rate-limit and worker state. Qdrant and Neo4j are derived discovery indexes; neither grants access. The API rechecks every candidate passage before it reaches the model or user. Exact quote validation rejects invented citations but cannot prove every generated claim logically follows from a valid quote. The [architecture guide](audit/phase6/ARCHITECTURE.md) traces ingestion, workers, embeddings, graph, retrieval, auth and staging against source files.

**Stack:** React, Vite, FastAPI, SQLAlchemy, PostgreSQL, Redis, Qdrant, Neo4j, a local sentence embedding model, optional Gemini 2.5 Flash, Caddy, Docker Compose and Playwright.

## Run locally with fictional data

Prerequisites: Docker Desktop with the Linux engine and Compose (tested with v5.8.1), Node.js `^20.19.0 || >=22.12.0` as required by the locked Vite package (tested with v24.19.0), npm and Python 3.12 with `uv` for tests. From the repository root in PowerShell:

```powershell
node backend/create-phase4-env.mjs
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml up -d --build --wait
npm ci
npm run dev -- --host 127.0.0.1 --port 43179
```

Open `http://127.0.0.1:43179`; the API is loopback-only at `127.0.0.1:18002`. The environment generator refuses to overwrite `.env` and creates random local credentials. Compose runs migrations before the API and worker. Gemini is **optional** for startup, upload, indexing and source search. To test generated answers, use the isolated key-handling procedure in [local setup](audit/phase4/LOCAL_SETUP.md); never commit or print a key. For trusted local HTTPS and private data-service networks, use the [isolated staging guide](audit/phase5/DEPLOYMENT_GUIDE.md), which is distinct from a public deployment.

The [Northstar Operations dossier](demo/northstar/README.md) provides four fictional documents, representative questions and a repeatable staging check. It exercises upload, indexing, semantic search, a sourced graph, one optional live answer and an empty outsider workspace. The static tour does not load those files into a real account.

## Verify

```powershell
uv sync --directory backend --locked --python 3.12 --group dev
$env:PYTHONPATH='backend'
backend/.venv/Scripts/python.exe -m pytest backend/tests audit/phase4/tests -q --disable-warnings --tb=line
npm run lint
npm run build
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.staging.yml config --quiet
```

Hosted CI also runs browser smoke, secret checks and freshly built backend/frontend runtime image vulnerability gates. The [Phase 6 visual review](audit/phase6/VISUAL_REVIEW.md) includes 20 rendered screenshots, a repeatable Playwright check and its limits. See [Phase 5 test results](audit/phase5/TEST_RESULTS.md) for the broader regression evidence.

## Evidence and readiness

The Phase 5 baseline scored **69/100** on the original weighted production-fitness rubric, up from **26/100** at Phase 1. Hosted PR #53 passed six Verify jobs, including **164 backend tests**. A 40-question synthetic retrieval corpus measured equal vector-only and graph-assisted recall at five; it did **not** establish a graph retrieval lift. A separate nine-question selected live review made seven Gemini calls and manually found seven supported claims with exact citations. These small samples do not establish general answer accuracy, security or operating cost. The Phase 6 Northstar demonstration adds one live, sourced answer and an isolated-workspace probe, not a broad evaluation.

Local development and isolated staging are suitable for **fictional data**. A restricted, access-controlled synthetic portfolio demonstration can use the tested isolated setup. Public exposure and real organizational data are **not ready**: no approved host/domain, publicly trusted certificate, managed production secrets, target-specific offsite restore or alert delivery exists. The locally trusted staging CA is not a public certificate. See [release planning](audit/phase6/RELEASE_GUIDE.md), [Phase 5 known limitations](audit/phase5/KNOWN_LIMITATIONS.md) and [security review](audit/phase5/SECURITY_REVIEW.md).

## Explore the project

| Goal | Start here |
| --- | --- |
| Understand the implementation | [Architecture diagrams](audit/phase6/ARCHITECTURE.md) and [codebase walkthrough](learning/CODEBASE_WALKTHROUGH.md) |
| Learn the AI path | [AI pipeline](learning/AI_PIPELINE.md) and [evaluation evidence](audit/phase5/AI_EVALUATION_REPORT.md) |
| Review security and operations | [Security architecture](learning/SECURITY_ARCHITECTURE.md), [operations runbook](audit/phase5/OPERATIONS_RUNBOOK.md) |
| Reproduce the demo | [Synthetic dossier](demo/northstar/README.md) and [verification record](audit/phase6/DEMO_VERIFICATION.md) |
| Study the whole codebase | [Project mastery roadmap](learning/LEARNING_ROADMAP.md), exercises and interview questions in `learning/` |

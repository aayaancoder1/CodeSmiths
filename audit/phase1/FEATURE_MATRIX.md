# Feature matrix

Status means **Working** only when verified end to end; code presence alone is insufficient. `Static` in evidence means inspected but not run with dependencies.

| Feature | Status | Evidence | Issues | Recommended action | Priority |
|---|---|---|---|---|---|
| Login | Mocked | `src/pages/Login/Login.jsx:17-40` | Email only, arbitrary password; routes unguarded | Real session and route/API enforcement | Critical |
| Dashboard metrics | Unverified | `src/services/dashboardService.js:10-21` | Backend requires Qdrant/Neo4j; global totals | Tenant scoped metrics and readiness | High |
| Dashboard ingestion list | Mocked | `dashboardService.js:29-34` | Fixed three documents | Query actual authorized documents | High |
| Chat history/session | Mocked | `src/services/chatService.js:40-52`; `Chat.jsx:157-174` | Fixed greeting and session | Persist conversations | Medium |
| Ask/GraphRAG | Unverified | `backend/app/api/ask.py:127-185` | Missing services/key; weak grounding | Isolated end to end fixture | High |
| Citations | Partially working | `backend/citations/citation_builder.py:10-32` static | Sources attached without claim evidence | Span/claim verification | High |
| Knowledge graph canvas | Unverified | `src/pages/KnowledgeGraph/KnowledgeGraph.jsx:38-105` | Live endpoint unavailable; mouse-only drag | Test connected interaction and touch/keyboard | Medium |
| Graph API | Broken security | `backend/app/api/ask.py:313-354` static | Unauthenticated global data | Enforce identity and tenant filter | Critical |
| How It Works | Working as static content | `src/pages/HowItWorks/HowItWorks.jsx` static | Some claims exceed actual integration | Align copy to shipped behavior | Medium |
| Search, analytics, admin, document viewer | Unimplemented in navigation | `src/routes/AppRoutes.jsx:17-36` | Page files exist but no routes | Connect or remove from product scope | Medium |
| File upload | Broken by static path | `backend/app/api/documents.py:65-68` | Response can fail after commit | Regression test and repair | High |
| Text/PDF/DOCX parse | Partially working | `backend/app/parser/` static | No OCR; PDF skips errors; DOCX order lost | Extraction quality and provenance | Medium |
| Chunking | Partially working | `backend/app/chunking/chunker.py:64-138` static | Separator and offset corruption possible | Preserve exact source spans | High |
| Metadata | Partially working | `backend/app/metadata/extractor.py`; ingestion:93-103 | Most fields not persisted | Define contract and persist | Medium |
| Connector registry/jobs | Partially working | `backend/app/api/connectors.py` static | Dispatch/commit recovery gaps | Durable job state | Medium |
| Drive/Notion/Slack/Jira connectors | Mocked | `backend/app/connectors/` | Fixture content and constant health | Build genuine integrations after core works | Medium |
| ACL engine | Partially working | `backend/app/permissions/engine.py` static | List leakage; upload authorization gaps | End to end adversarial tests | Critical |
| Indexing delivery | Unimplemented | Redis publisher; no consumer found | Ingested text not searchable | Durable index worker | High |
| Vector storage/search | Unverified | `backend/embeddings/qdrant_client.py` static | Shared collection and caller tenant | Isolated integration test | High |
| Graph extraction | Mocked | `backend/graph/*extractor.py` | Returns empty arrays | Implement or remove claim | Medium |
| BM25/hybrid/rerank/evaluation | Mocked | `backend/retrieval/`, `rerank/`, `evaluation/` | Fixed outputs, not routed | Replace with measurable code or remove | Medium |
| Agent planner/workflow | Partially working | `agent_orchestration/`; 35 safe unit tests pass | Workflow import fails; tools simulate | Wire safely after core product | Low |
| Frontend build | Working | Vite build succeeded | Compilation only | CI build gate | Medium |
| Frontend lint | Broken | `npm run lint` | ESLint absent | Add dependency/config | Medium |

**Closure update (30 November 2026):** The last row's tooling blocker is resolved: ESLint and React plugins are installed and configured. `npm run lint` now runs but fails on 1 source error and 10 warnings. Playwright verifies the mounted route renders and the simulated login journey; it does not upgrade backend or connected AI feature statuses. See `ENVIRONMENT_READINESS.md` and `UX_AUDIT.md`.

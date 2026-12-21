# Codebase walkthrough

Read these in dependency order. File names are relative to the repository root.

| Area | Entry points and important files | What to inspect |
| --- | --- | --- |
| Browser routes | `src/routes/AppRoutes.jsx`, `src/layouts/MainLayout/MainLayout.jsx`, `src/layouts/AuthLayout/AuthLayout.jsx` | Which screens require a session and which are the account-free tour. |
| Browser state and API | `src/context/SessionContext.jsx`, `src/services/workspaceApi.js`, `src/theme/ThemeProvider.jsx` | Session restoration, error handling, persistent theme preference. |
| Browser workflows | `src/pages/Documents/WorkspaceDocuments.jsx`, `src/pages/Chat/Chat.jsx`, `src/pages/KnowledgeGraph/` | Upload/job status, ask/history/citation inspector, authorized graph view. |
| API setup | `backend/app/main.py`, `backend/app/config/config.py`, `backend/app/db/session.py` | Mounted routers, startup validation, database sessions and environment configuration. |
| Identity | `backend/app/api/auth.py`, `backend/app/dependencies/auth.py`, `backend/app/models/auth.py` | Registration, session cookie, rotation, invitations, workspace membership. |
| Documents | `backend/app/api/documents.py`, `backend/app/services/upload_validation.py`, `backend/app/services/ingestion.py`, `backend/app/models/document.py` | Validation, parsing, versioning, chunk storage and access checks. |
| Async indexing | `backend/app/services/job_queue.py`, `backend/app/workers/document_index.py`, `backend/app/services/vector_index.py`, `backend/app/graph/provenance.py` | Committed jobs, leases, embedding, Qdrant writes and relation provenance. |
| Retrieval and answers | `backend/app/api/ask.py`, `backend/app/services/evidence_search.py`, `backend/app/services/graph_intelligence.py`, `backend/app/services/grounded_answer.py` | Candidate retrieval, PostgreSQL/ACL rechecks, prompt construction and exact citation validation. |
| Conversations | `backend/app/api/conversations.py`, `backend/app/models/conversation.py` | User ownership, pagination, saved messages and citation visibility after permission changes. |
| Operations | `backend/compose.phase4.yml`, `backend/compose.phase4.runtime.yml`, `backend/compose.staging.yml`, `backend/Dockerfile.phase4`, `backend/Dockerfile.frontend`, `.github/workflows/` | Private networks, locked images, health, runtime scans and hosted gates. |

Run focused tests as you read. `backend/tests/` covers current service contracts; `audit/phase4/tests/` carries additional regression checks; `audit/phase5/tests/` contains bounded staging and evaluation scripts. Some older experimental packages still exist. Verify an entry point is mounted in `backend/app/main.py` or `src/routes/AppRoutes.jsx` before describing it as a shipped capability.

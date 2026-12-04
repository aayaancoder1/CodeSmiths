# Learning guide

To trace a user question, start at `backend/app/api/ask.py`, then follow `services/evidence_search.py` for passage retrieval, `services/graph_intelligence.py` for relationship context, and `services/grounded_answer.py` for optional generation and citation validation. The UI implementation lives under `src/` and the live browser journey in `audit/phase4/verify-live-frontend.mjs`.

To trace ingestion, begin at `backend/app/api/documents.py`, then `services/upload_validation.py`, `services/file_storage.py`, `services/job_queue.py`, `workers/document_index.py`, `services/ingestion.py`, `services/vector_index.py`, and the parser/chunker modules. PostgreSQL migrations live under `backend/alembic/versions/`; `LOCAL_SETUP.md` starts a disposable stack.

To inspect isolation, begin with `dependencies/auth.py`, `services/permission.py`, `api/permissions.py`, and tests named `test_*acl*`, `test_auth_*`, `test_graph_acl.py`, and `membership_http_smoke.py`. For the measured limits, read `RETRIEVAL_EVALUATION.md` and `KNOWN_LIMITATIONS.md` before making product claims.

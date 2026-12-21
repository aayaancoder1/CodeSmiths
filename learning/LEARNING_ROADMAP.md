# Learn CodeSmiths from the running system inward

The goal is to explain and defend the implementation without an assistant. Work in order; each stage ends with something you can verify yourself. Use only fictional data in local or isolated staging.

| Stage | Read | Do | You should be able to explain |
| --- | --- | --- | --- |
| 1. Product and boundary | `README.md`, `src/routes/AppRoutes.jsx`, `audit/phase6/ARCHITECTURE.md` | Open the account-free tour and a signed-in workspace; identify which screens use synthetic static content. | What is live, what is illustrative, and why both exist. |
| 2. Identity and data model | `backend/app/api/auth.py`, `backend/app/dependencies/auth.py`, `backend/app/models/` | Trace a request from cookie to workspace identity; inspect how an inaccessible document is rejected. | Why tenant identity must come from a verified session. |
| 3. Ingestion | `backend/app/api/documents.py`, `backend/app/services/ingestion.py`, `backend/app/workers/document_index.py` | Upload one fictional TXT file, poll its job, inspect its version and preview. | Why a successful upload is not yet searchable. |
| 4. Retrieval and AI | `backend/app/services/evidence_search.py`, `backend/app/services/grounded_answer.py`, `backend/app/graph/provenance.py` | Search for a known fact, ask a question, open its source quote; repeat with no evidence. | What exact citation checks prove and what they cannot prove. |
| 5. Operations | `backend/compose.staging.yml`, `audit/phase5/OPERATIONS_RUNBOOK.md`, `.github/workflows/` | Validate Compose, run the safe test suite and inspect hosted checks. | How service health, image scanning, backup and rollback support a release. |
| 6. Critical review | `audit/phase1/AUDIT_REPORT.md`, Phase 5 reports, `audit/phase6/DEMO_VERIFICATION.md` | Recompute the weighted fitness score and list every unverified claim. | Why a polished demo is distinct from real-data production readiness. |

Study the system with `SYSTEM_OVERVIEW.md`, then use `CODEBASE_WALKTHROUGH.md` as a map. The remaining chapters explain the AI path, storage, security and trade-offs. Use `HANDS_ON_EXERCISES.md` for practical work and `INTERVIEW_QUESTIONS.md` to rehearse concise technical answers.

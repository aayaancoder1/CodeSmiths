# Hands-on exercises

Use a disposable local stack and the fictional files in `demo/northstar/`. Do not use real organizational data. Record your prediction, observed result and explanation for each exercise. Keep code edits on your own branch and run the focused tests before reverting or committing them.

## 1. Trace a request without changing code

Register a local workspace, upload `01-incident-review.txt`, and wait for completed indexing. Locate the browser upload call in `src/pages/Documents/WorkspaceDocuments.jsx`, the endpoint in `backend/app/api/documents.py`, the version/chunk write in `backend/app/services/ingestion.py`, and the worker claim in `backend/app/workers/document_index.py`. Draw the order of commits and indexing actions. Explain why the upload response is not a search-readiness guarantee.

## 2. Add a test for an unsupported graph sentence

In a focused test, give `extract_supported_relations` an implicit sentence such as “Atlas Checkout's authorization records live in Meridian Ledger.” Predict zero relations. Compare it with “Atlas Checkout depends on Meridian Ledger.” Keep the extractor conservative unless you can prove a new pattern's provenance and false-positive behavior. Run the graph-related backend tests.

## 3. Debug a missing search result

Ask a question immediately after upload, then after indexing. If still missing, inspect the job status, active document version, query similarity floor and `PermissionEngine` check in `backend/app/services/evidence_search.py`. Do not lower the floor just to make one fixture pass; compare answerable and unrelated examples.

## 4. Exercise permission revocation

In an isolated test workspace, give a member read access to a fictional file, retrieve a passage, then revoke access. Re-run source search and open any saved citation in conversation history. Identify the read-path rechecks in `backend/app/api/conversations.py` and add a focused regression if one is missing. Never test with a different user's real workspace.

## 5. Test abstention and citation honesty

Ask for the revenue loss from INC-274. The incident review explicitly has no figure. Record the actual response; inspect any cited quote. Then read `_validated_answer` in `backend/app/services/grounded_answer.py` and write a unit case with an unknown source ID or a quote absent from the supplied passage. Explain why exact quote checks still cannot prove all claims.

## 6. Verify release controls

Run frontend lint/build, backend tests and staging Compose config validation from `README.md`. Inspect `.github/workflows/` for the six hosted jobs and both runtime image scan gates. Compare a local-CA certificate with the requirements for a publicly trusted certificate. Describe the backup/restore evidence and missing production RPO/RTO in `audit/phase5/DEPLOYMENT_GUIDE.md`.

## 7. Defend a change

Choose one small defect, write its failing focused test, implement the fix, review the diff, run verification, and create a conventional commit. In your notes, cite the exact before/after behavior and any remaining risk. This is the workflow used to keep the project reviewable.

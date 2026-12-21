# Interview questions and answer checkpoints

Try answering aloud before opening the linked code. A strong answer names an implementation, its evidence and its limit.

1. **What does CodeSmiths do today?** Distinguish the static account-free tour from authenticated ingestion, search, graph, optional answer and citations. Use `src/routes/AppRoutes.jsx` and `backend/app/main.py`.
2. **Why use PostgreSQL and Qdrant together?** PostgreSQL is authoritative for tenant, version and ACL; Qdrant supplies vector candidates. Trace `backend/app/services/evidence_search.py`.
3. **What makes an indexing job durable?** Explain committed `Job` rows, lease claim/renew/finish and retry behavior in `backend/app/services/job_queue.py` and `backend/app/workers/document_index.py`.
4. **What exactly is a “grounded” answer here?** Describe authorized source passages, exact quote validation and the remaining semantic-entailment gap in `backend/app/services/grounded_answer.py`.
5. **How does a document become a graph edge?** Show an explicit relation pattern, source quote and offsets in `backend/app/graph/provenance.py`. State what the extractor misses.
6. **Did GraphRAG improve retrieval?** The 40-question synthetic evaluation measured equal recall and slightly lower combined precision. Explain why the graph may still help exploration without claiming a measured lift.
7. **How is workspace isolation enforced?** Start at session-derived identity, then tenant filters, PostgreSQL active-version checks, ACLs and conversation citation rechecks. Use `backend/app/dependencies/auth.py` and `backend/app/api/conversations.py`.
8. **What happens when Gemini is unavailable?** Source search remains available; no-evidence requests abstain without a call; provider failures produce a controlled unavailable state. Identify where each path is handled.
9. **What did you measure?** Give the Phase 5 denominators: 164 hosted backend tests on PR #53, 40 retrieval questions, nine selected live questions and seven actual model calls. Explain why that is not broad production proof.
10. **What is the most important performance bottleneck?** Explain the repeated-chunk embedding optimization, the 178.9 KB distinct-text 32.58 s result, and why warm-cache timing does not isolate all causes.
11. **Would you deploy this publicly today?** No approved host/domain/public TLS or target-specific managed secrets, backup and alerting. The local-CA staging certificate is not public trust. Name the exact release gates you would require.
12. **Which original defects changed your architecture?** Compare Phase 1 caller-chosen tenants, unscoped graph, unsupported citations and mobile clipping with the current control and UI paths.

After each answer, show the source file or report. If a claim is based only on a test fixture, say so.

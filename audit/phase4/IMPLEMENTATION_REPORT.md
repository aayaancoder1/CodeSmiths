# Phase 4 implementation report

## Verdict

**Phase 4 local development baseline verified; not production ready.** Authentication, tenant-scoped ingestion/retrieval, document and membership lifecycle, graph provenance, persistent inquiries and audit access work in local tests. A securely configured test key enabled live Gemini answers and an authenticated browser journey with inspected citations. Semantic entailment and broad adversarial/model reliability remain unverified. Do not put real organizational data into a public deployment.

## Delivered

- PostgreSQL users, workspaces, owner/member roles, hashed one-use invitations, session revocation, document ACLs, and owner-only audit views.
- Validated upload, durable original storage, document versions, explicit replacement, preview, soft deletion, current-index retry and bounded worker leases. The worker parses, chunks, embeds locally, and writes tenant-scoped Qdrant points and provenance-bearing Neo4j relationships; replacement removes stale vectors and graph edges.
- ACL-filtered evidence retrieval, inspectable source quotes/offsets, conservative graph extraction, no-evidence abstention, and live Gemini answer generation guarded by quote/source-ID validation.
- Real frontend onboarding, overview, documents, graph, saved Ask history, execution details, member invitations and grant/revoke controls. Public demo remains labeled and separate.
- Disposable six-service Compose stack, migrations through `0007`, browser journeys, backend and security regressions, and local synthetic retrieval evaluation.

## Decisions and boundaries

Existing API and frontend architecture were extended rather than rewritten. Connector sync stays disabled until credential custody and authorization are designed. Only file upload is advertised as working. The current exact-quote check verifies quotation provenance, not whether a generated claim follows from its source. Phase 5 deployment, CI, observability, backup and infrastructure work has not started.

See `ARCHITECTURE.md`, `ARCHITECTURAL_DECISIONS.md`, `TEST_RESULTS.md`, and `KNOWN_LIMITATIONS.md` for the details and evidence.

## Revised Phase 1 rubric

| Dimension | Phase 1 | Now | Weight | Why the score changed |
| --- | ---: | ---: | ---: | --- |
| Architecture | 42 | 65 | 20% | One working local API/worker/ingestion path and explicit contracts; deployment architecture remains unfinished |
| AI engineering | 30 | 55 | 20% | Live synthetic Gemini, two-document citations and narrow safety checks; inconsistent abstention, no broad quality or graph recall lift |
| UI/UX | 25 | 72 | 20% | Real desktop/mobile journeys, truthful states and accessible evidence controls; pagination and full content coverage remain |
| Security | 10 | 52 | 25% | Authenticated tenancy and ACL regression coverage; no independent/adversarial production assessment |
| Production readiness | 25 | 38 | 15% | Reproducible isolated stack and test suite; CI, operations and deployment controls remain Phase 5 |
| **Weighted total** | **26** | **57** | **100%** | **57.1 rounded**; this is still below production fitness |

# Remediation backlog (Phases 2–6)

Complexity: S (days), M (roughly a week), L (multiple weeks). These are proposals, not audit-phase changes.

| Phase | Priority | Task / rationale | Dependencies | Complexity | Acceptance criteria |
|---|---|---|---|---|---|
| 2 Product design/UX | Critical | Define real user, tenant, workspace, sign-in and access-denied journeys; current login is simulated | Identity provider/product decision | M | Journey/state maps cover login, upload, ask, citation review and denial; claims match actual capability |
| 2 | High | Complete desktop/tablet/mobile browser audit; rendering was blocked here | Playwright/browser and fixture backend | M | Screenshots of every mounted screen and key states; keyboard, touch, contrast and overflow findings recorded |
| 2 | High | Establish visual system and navigation; brand/component drift exists | Journey decisions | M | Approved tokens, responsive layouts, component and content spec |
| 2 | Medium | Design evidence and failure presentation | Grounding contract | S | Designs distinguish source passages, unsupported answers and outages |
| 3 Frontend | Critical | Replace simulated login and guard routes | Phase 2 design, Phase 4 auth API | L | Arbitrary password fails; route and API authorization tests pass |
| 3 | High | Connect truthful dashboard, chat sessions and graph states | Scoped backend contracts | M | No hardcoded indexed files, fake sessions or misleading online status |
| 3 | High | Accessible responsive graph controls | Phase 2 design, scoped graph API | M | Keyboard/equivalent list and touch operation verified at narrow widths |
| 3 | Medium | Consolidate duplicate UI components and dead routes | Design system | M | One supported component set; unused pages routed or removed deliberately |
| 4 Backend reliability | Critical | Authenticate identity and enforce tenant/ACL in graph, ask, vectors, documents and jobs | Identity model | L | Two-tenant adversarial tests prove no read/write/delete crossover |
| 4 | Critical | Wire durable ingestion → indexing → retrieval | PostgreSQL, worker, Qdrant, Neo4j fixtures | L | Upload becomes searchable; retries idempotent; restart does not lose work |
| 4 | High | Repair upload response, update authorization, group ACL, transaction order | Scoped regression tests | M | Same-title, group ACL, response-after-commit and rollback cases pass |
| 4 | High | Preserve exact chunk text/spans and validate claim citations | Indexing contract | L | Known fixture yields passage-backed answer; unsupported question abstains |
| 4 | Medium | Replace filename graph seeds and extractor placeholders or remove claims | Real indexing | L | Generic documents produce provenance-bearing, tenant-scoped graph links |
| 4 | Medium | Bound upload/model/LLM operations | Queue/cost policy | M | Size/time limits and failure tests prevent worker starvation |
| 5 Production hardening | High | Complete locked install and disposable integration stack | Stable Phase 4 dependencies | M | Clean checkout starts services and migrations; destructive tests cannot reach shared DB |
| 5 | High | CI for frontend build/lint/tests, backend units/integration/security | Test fixtures | M | Fresh CI green; workflow import and readiness assertions repaired |
| 5 | High | Deployment, secrets, backup, logs, metrics and alerts | Platform choice | L | Staging with TLS, managed secrets, probes, restore drill, request tracing |
| 5 | Medium | Vulnerability and prompt-injection evaluations | Locked deps, real RAG | M | Findings triaged; tenant/injection regressions run in CI |
| 6 Portfolio launch | High | Rewrite README/case study from measured behavior | Staging/benchmarks | M | Clean setup works; screenshots current; claims supported by tests/metrics |
| 6 | Medium | Safe reproducible demo dataset and tour | Stable product | M | Reset cannot affect shared data or expose credentials |

Security containment is prerequisite to any public preview. Never run `test_graph_rag.py` against a shared Neo4j database: it executes a global delete.

## Phase 4 progress — 4 December 2026

The original table records the Phase 1 plan. Local Phase 4 work now covers authenticated identity, owner/member invitations, document ACLs, bounded upload, durable lease-based indexing, local embeddings, tenant-filtered vector retrieval, provenance-bearing graph relations, document replacement/versions/deletion, persisted inquiries, exact-quote citation validation, and real frontend workflows. The isolated stack and 106-test suite pass; live browser upload/search/graph/member journeys pass. Details: `../phase4/IMPLEMENTATION_REPORT.md` and `../phase4/TEST_RESULTS.md`.

At the earlier Phase 4 checkpoint, AI acceptance was **partial** because no external test key was available. Graph retrieval did not improve recall in the small synthetic evaluation. Phase 5 retains CI, deployment, TLS/secrets, backups, observability, rate limits, load tests, independent security review and broader AI evaluation. No Phase 5 implementation has begun.

## Phase 4 live-model closure — 4 December 2026

A securely configured local test key enabled synthetic Gemini answers and a browser journey with inspected citations. Single-source, two-document and relationship answers were observed with exact source quotes; one prompt injection was ignored or abstained, conflicts abstained in observed successful calls, and restricted callers received no passages. A citation field mismatch was fixed. This closes the **connectivity and narrow live verification** blocker, while intermittent extra abstention/503, semantic entailment, broad adversarial evaluation and production controls remain open. The revised weighted score is 57/100; see `../phase4/AI_EVALUATION_REPORT.md`.

## Phase 3 closure — 2 December 2026

Completed frontend work: persistent light/dark/system theme, brand and entry, guided synthetic onboarding, responsive navigation, truthful overview, Ask/error/source-ID inspection, labeled synthetic Documents and Graph explorers, accessible mobile drawer, and corrected architecture copy. Evidence: `audit/phase3/IMPLEMENTATION_REPORT.md`, `UX_REVIEW.md`, `TEST_RESULTS.md` and screenshots. Build, lint, 98-screen capture and mobile axe checks pass.

Still outstanding for Phase 4: real authentication and workspace provisioning; tenant/ACL enforcement; durable upload→index→retrieve flow; passage-backed citations; scoped graph; real workspace onboarding, sessions, activity and integration contracts. Phase 5 retains isolated CI/infrastructure, deployment security, observability and adversarial testing. Phase 3's truthful demo UI does not satisfy these backend acceptance criteria.

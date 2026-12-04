# Product strategy — proposed for approval

## Product truth and boundaries

CodeSmiths should help a team answer a question about its own documents and inspect why an answer was given. Its distinctive promise is a chain from question to source passage and, when supported, related entities. The present app is a GraphRAG demo, not a secure enterprise platform. The mounted UI has login, dashboard, chat, graph and explanation; login, history and indexed source cards are simulated. The underlying parser, chunker, ACL models and adapter code are reusable engineering, yet ingestion is not connected to query indexing. Live answer quality, graph traversal and citations remain unverified end to end (`audit/phase1/AUDIT_REPORT.md`, `FEATURE_MATRIX.md`).

The product positioning proposed for future releases is **an evidence workspace for organizational knowledge**. The immediate product job is “find the answer, inspect the evidence, and know when the system cannot answer.” This replaces the present emphasis on database names and model claims in the main journey. Technical detail belongs in an optional trace, where specialists can evaluate retrieval and graph paths. It must never act as a substitute for source evidence.

## Users and jobs

| User | Responsibility | Primary job | Trust requirement |
|---|---|---|---|
| Investigator / operations lead | Resolve incidents, reconstruct decisions | Ask what happened and compare supporting records | Document passages, timestamps and uncertainty |
| Knowledge owner | Maintain reference material | Add, review, replace and retire documents | Explicit ingestion status and version lineage |
| Workspace administrator | Control membership and sources | Set access, inspect failures and integrations | Tenant boundaries, auditability and permission previews |
| Technical reviewer | Diagnose answer quality | Inspect retrieved chunks and graph relations | Optional trace with IDs, timing and missing-evidence flags |

These are design personas inferred from the incident-oriented demo and backend model. They require product validation before implementation. A casual general-purpose chatbot persona is not the primary target.

## Value proposition and personality

Core value: a faster path from scattered incident records to an answer that a colleague can verify. Personality: calm, precise, candid about uncertainty, and operationally trustworthy. Copy should use “Sources,” “Documents,” “Answer,” and “Connections” before “Qdrant,” “BFS,” or “GraphRAG.” The latter terms are available in a technical detail view. Do not show “verified” or “indexed” unless the system has actually checked those conditions.

## Priorities and capability labels

| Horizon | Experience | Status entering Phase 2 | Reason |
|---|---|---|---|
| Preserve and clarify | Question composer, answer panel, source list, graph explorer | UI exists; live path unverified | These are recognizable parts of CodeSmiths |
| Required backend remediation | Authentication, tenant-aware search/graph, ingestion-to-index delivery, evidence passages, real status and history | Unsafe, incomplete or disconnected | Release gates from Phase 1 |
| Proposed first release | Workspace overview, document management, evidence inspection, status and permissions | Design proposal | Makes the current AI path usable and auditable |
| Later / conditional | External connectors, agent runs, advanced retrieval trace, cross-document timelines | Mocked or unimplemented | Do not advertise before runtime and safety tests |

The first coherent release should focus on **ask → inspect evidence → open document**, with upload as a second path once reliable indexing exists. A workspace cannot be called enterprise-ready until the critical identity, ACL and graph scoping findings in `audit/phase1/SECURITY_NOTES.md` are resolved.

## Success measures to validate later

Task measures: time from question to a supported source passage; fraction of answers that explicitly abstain when evidence is absent; completion rate for first document upload; and time to recognize a failed ingestion. Guardrail measures: unauthorized retrieval rate must be zero in two-tenant tests, citation support must be measured on a fixture corpus, and false “ready/indexed” states must be zero. These are proposed measures, not existing telemetry.

## Approval decisions

Approve or revise: the evidence-workspace positioning; the investigator/knowledge-owner/admin personas; whether workspace creation ships in the first release; the degree of technical trace exposed to end users; and whether the graph is a primary route or a contextual drill-down. No backend or frontend implementation is authorized by this document.

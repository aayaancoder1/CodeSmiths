# Design decisions you should be able to defend

| Decision | Reason and evidence | Cost or limit |
| --- | --- | --- |
| Keep an account-free tour separate from a signed-in workspace | A visitor can understand the product without creating an account. Tour material is visibly synthetic, while uploads and AI answers use a verified session. | The tour cannot prove backend behavior; use the Northstar dossier for a live demonstration. |
| Use an Evidence Ledger visual identity with independently curated light and dark themes | Phase 1 browser review found severe mobile clipping and a generic interface. Phase 3 established the product identity, and Phase 6 screenshots show usable selected states in both themes. | Selected axe and viewport checks do not cover every assistive technology or state. |
| Keep jobs durable in PostgreSQL | Indexing can outlive an HTTP request; committed jobs and leases survive transient Redis interruption and support retries. | Worker throughput and recovery still depend on operational tuning. |
| Treat Qdrant and Neo4j as derived indexes | Semantic candidates and relationships are useful but cannot grant access. The database and ACL engine recheck every returned source. | Multiple stores require version cleanup, backup and consistency checks. |
| Extract only explicit graph relations | A quote and offsets make each edge inspectable. | Implicit organizational relationships will be missed; the 40-question evaluation did not show a graph retrieval lift. |
| Accept exact citations, then state the semantic limit | Unknown source IDs and invented quotations are rejected before display. | A valid quote can still fail to support the model's wording; human or stronger semantic evaluation remains useful. |
| Keep Gemini optional | Local setup, indexing and source search remain useful without paid model calls or credentials. | A generated answer needs a configured external provider and can fail or be rate limited. |
| Keep public release separate from local staging | A private loopback proxy with a local CA verifies the architecture without exposing data or buying infrastructure. | Public TLS, managed secrets, recovery and host controls must be validated on an approved target. |

Use `audit/phase1/AUDIT_REPORT.md`, `audit/phase5/IMPLEMENTATION_REPORT.md`, `audit/phase5/AI_EVALUATION_REPORT.md` and `audit/phase6/DEMO_VERIFICATION.md` as evidence. When challenged, give the observation and its denominator, then state what it cannot establish.

# Databases and storage

CodeSmiths uses several stores because it needs different operations. PostgreSQL is the system of record; all other indexes can be rebuilt from versioned source data, although doing so has operational cost.

| Store | Current responsibility | Read/write example | Key risk |
| --- | --- | --- | --- |
| PostgreSQL | Users, workspaces, memberships, revocable sessions, document versions/chunks, permissions, durable jobs, conversations and audit records | `backend/app/models/`, `backend/app/repositories/`, `backend/app/api/conversations.py` | Losing it loses authoritative metadata and history; backups and migrations matter. |
| Redis | Login/registration rate-limit state and worker heartbeat | `backend/app/services/auth_rate_limit.py`, `backend/app/workers/document_index.py` | Transient state is lost on restart; durable jobs must remain elsewhere. |
| Qdrant | Vector points for semantically similar passages, keyed back to chunks | `backend/app/services/vector_index.py`, `backend/app/services/evidence_search.py` | Stale or incorrect payloads must never grant access; PostgreSQL and ACL checks follow retrieval. |
| Neo4j | Explicit entity relationships with source quote and offsets | `backend/app/graph/provenance.py`, `backend/app/services/graph_intelligence.py` | Graph facts can become stale across version changes; provenance and replacement are necessary. |
| File volume | Original uploaded files and preview/recovery material | `backend/app/services/file_storage.py`, `backend/app/api/documents.py` | Storage loss or unauthorized reads require separate backup and access controls. |

`Document`, `DocumentVersion` and `Chunk` in `backend/app/models/document.py` separate a logical file from immutable version history and searchable passages. The worker indexes only active versions. On replacement, it writes new vectors/relationships and removes superseded ones; read paths still require an active PostgreSQL version, so stale index entries alone cannot become visible evidence.

The staging Compose overlay uses named volumes and private service networks. Its cold backup/restoration drill matched a small synthetic data fingerprint, but it did not establish online recovery, offsite retention or production RPO/RTO. Read `audit/phase5/DEPLOYMENT_GUIDE.md` and `audit/phase5/OPERATIONS_RUNBOOK.md` before treating staging as a deployment template.

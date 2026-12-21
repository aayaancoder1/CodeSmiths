# CodeSmiths architecture, release candidate

This describes the signed-in workspace in the Phase 5 baseline plus the Phase 6 synthetic demo. The account-free tour is a separate illustrative UI. The active API path is under `backend/app`; older experimental modules in the repository are not evidence that those integrations run in the product.

## System and responsibilities

```mermaid
flowchart LR
  Browser[React and Vite browser app] --> Proxy[Caddy HTTPS proxy]
  Proxy --> API[FastAPI backend/app/main.py]
  API --> PG[(PostgreSQL: identity, ACL, documents, chunks, jobs, conversations)]
  API --> Redis[(Redis: rate limits and worker heartbeat)]
  API --> Q[(Qdrant: passage vectors)]
  API --> Graph[(Neo4j: provenance-bearing relations)]
  API --> Gemini[Gemini: optional answer synthesis]
  Worker[Document indexing worker] --> PG
  Worker --> Redis
  Worker --> Q
  Worker --> Graph
```

PostgreSQL is authoritative for identity, access, document versions, jobs and saved conversation history. Redis provides transient operational state; jobs themselves remain in PostgreSQL so a Redis restart does not erase the queue. Qdrant provides approximate semantic candidate search, then PostgreSQL and the permission engine verify every candidate. Neo4j stores only explicit, source-span-backed relationships extracted from indexed text. Gemini produces optional answers from the authorized passages supplied to it. The vector and graph stores are derived indexes, not authority for access control. The trade-off is a five-service local stack, plus an optional external provider; consistent version replacement and operational recovery require careful coordination.

## Ingestion and asynchronous jobs

```mermaid
sequenceDiagram
  participant User as Signed-in user
  participant API as Upload API
  participant PG as PostgreSQL
  participant Worker as Index worker
  participant Q as Qdrant
  participant N as Neo4j
  User->>API: POST /documents/upload (TXT, MD, PDF, DOCX)
  API->>API: Validate size, type and content
  API->>PG: Parse, extract metadata, version, chunk, grant uploader ACL, enqueue job
  API-->>User: 201 with document and job identifiers
  Worker->>PG: Claim committed job with lease
  Worker->>Q: Embed distinct text and index every chunk
  Worker->>N: Replace document relations with source provenance
  Worker->>Q: Remove stale version vectors
  Worker->>PG: Finish job if lease still held
  User->>API: GET /jobs/{id} or status list
  API-->>User: queued, running, completed or failed
```

`backend/app/api/documents.py` validates upload access and invokes `IngestionService` in `backend/app/services/ingestion.py`. The parser registry, `RecursiveCharacterChunker` and `StandardMetadataExtractor` create versioned text and chunks before the durable job is committed. `backend/app/services/job_queue.py` claims, renews and finishes jobs; `backend/app/workers/document_index.py` polls that queue, maintains a lease and handles retries. `backend/app/services/vector_index.py` embeds exact duplicate chunk text once per document, but retains separate vector points and source identities. `backend/app/graph/provenance.py` recognizes a conservative set of explicit verbs such as “depends on” and “is owned by”; it stores the quote, offsets, chunk, document, version and tenant on the relationship. The graph therefore misses implicit relations by design.

## Retrieval, answer and citation validation

```mermaid
sequenceDiagram
  participant User as Signed-in user
  participant API as Ask API
  participant Q as Qdrant
  participant PG as PostgreSQL and ACL
  participant N as Neo4j
  participant M as Gemini
  User->>API: POST /api/ask (question)
  API->>Q: Tenant-filtered vector candidates
  Q-->>API: Chunk IDs and scores
  API->>PG: Recheck tenant, active version, document and read permission
  API->>N: Graph-related candidate spans
  API->>PG: Recheck graph candidate access
  alt No evidence
    API-->>User: Abstention without model call
  else Authorized evidence
    API->>M: Question and up to five source passages as untrusted data
    M-->>API: Structured answer and citation quotes
    API->>API: Require source IDs and exact quotes from supplied passage text
    API-->>User: Answer, inspectable citations and limited telemetry
  end
```

`backend/app/services/evidence_search.py` applies a locally calibrated 0.65 similarity floor, then rechecks each Qdrant candidate against active PostgreSQL versions and `PermissionEngine`. `backend/app/services/graph_intelligence.py` does the equivalent for graph relationships. `backend/app/services/grounded_answer.py` merges up to five distinct passages, calls Gemini 2.5 Flash when configured, and rejects malformed or unseen source quotations. An answer may still contain a claim that does not logically follow from a valid quotation: exact citation validation is a necessary source check, not semantic proof. The selected Phase 5 corpus found no recall gain from graph assistance, so no GraphRAG lift is claimed.

## Authentication, isolation and saved history

```mermaid
flowchart LR
  Request[Browser request] --> Session[Revocable session cookie or bearer token]
  Session --> Identity[backend/app/dependencies/auth.py]
  Identity --> Workspace[Server-derived workspace identity]
  Workspace --> ACL[Document permission check]
  ACL --> Version[Active document version]
  Version --> Evidence[Search, graph, preview and citations]
  Workspace --> Conversation[User-owned conversations in PostgreSQL]
```

`backend/app/api/auth.py` handles registration, login, rotation, logout, password change and one-use invitations. Tenant identity is derived from the verified session, not a caller-supplied header. Document APIs, graph and retrieval apply tenant and permission checks; conversation reads also recheck citation visibility. `backend/app/api/conversations.py` stores user-owned history and supports pagination. Forgotten-password recovery and external connector authorization remain disabled. Browser auth still receives a bearer value in JSON alongside the HttpOnly cookie, which is recorded as a public-release limitation.

## Isolated staging topology

```mermaid
flowchart TB
  Host[Developer host loopback 127.0.0.1:18443] --> Caddy[Caddy: internal test CA and HTTPS]
  subgraph Edge[Edge network]
    Caddy --> API[API]
  end
  subgraph Private[Private Compose network; no host ports]
    API --> PG[(PostgreSQL)]
    API --> Redis[(Redis)]
    API --> Q[(Qdrant)]
    API --> N[(Neo4j)]
    Worker[Worker] --> PG
    Worker --> Q
    Worker --> N
  end
  Worker --> Egress[Separate model-download egress network]
```

`backend/compose.staging.yml` overlays the runtime Compose files. Only Caddy publishes a loopback port; data services are private. The local CA is trusted for isolated browser verification, not by the public web. Secrets are ignored local files or synthetic `.env` values, not a managed production secret store. Persistent volumes, health checks and a cold restore/rollback drill are documented in `audit/phase5/DEPLOYMENT_GUIDE.md`. A public target still needs an approved host, domain, public TLS, protected secrets, offsite backup, monitoring and target-specific verification.

## Evidence and limits

The Phase 5 reports record 164 hosted backend tests on PR #53, a bounded nine-question live-model review using seven model calls, trusted staging browser journeys, runtime image gates and local recovery drills. Phase 6 added a four-file fictional dossier and verified its upload, indexing, source search, graph relationships, one live answer with an inspectable quote, and empty results in a separate workspace. See `audit/phase6/DEMO_VERIFICATION.md` and `audit/phase5/KNOWN_LIMITATIONS.md`; none of these narrow checks establish real-data production readiness.

# Phase 4 architecture

```text
Browser (demo or authenticated workspace)
  -> FastAPI bearer identity + workspace/role/ACL checks
  -> PostgreSQL (accounts, sessions, documents, versions, jobs, inquiries, audit)
  -> durable original files on isolated backend volume
  -> lease-based worker -> parser -> chunks -> local FastEmbed
     -> Qdrant (tenant/document-filtered passages)
     -> Neo4j (tenant/document provenance-bearing relationships)
  -> evidence search -> optional Gemini generation -> quote/source validation
```

Redis supports readiness and the existing infrastructure contract; PostgreSQL owns the durable job state. The API and worker share a local isolated storage volume. Upload acceptance and indexing completion are separate states. Search checks workspace and document read permission, then returns actual passages with offsets. Graph queries are scoped to the authenticated workspace and accessible documents. Saved inquiries and answer execution metadata live in PostgreSQL.

Compose files are `backend/compose.phase4.yml` and `backend/compose.phase4.runtime.yml`. Runtime services bind only to loopback. This is a disposable local test architecture, not a production topology.

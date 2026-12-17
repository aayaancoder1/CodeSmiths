# Verified release-candidate architecture

The React/Vite frontend is served by Caddy, which proxies `/api` and authentication to a Python API. The API stores users, sessions, workspace membership, document records, permissions, conversations and jobs in PostgreSQL. Redis provides queue and rate-limit state. Workers parse uploaded TXT/Markdown/PDF/DOCX, chunk and embed passages, then write vectors to Qdrant and extracted relationships to Neo4j. Gemini is optional for grounded answer generation; source search remains available when it is disabled. Retrieval rechecks database tenant, ACL and active version before sending passages to the model. Citations must quote text actually supplied to Gemini.

The local staging Compose overlay keeps data services on private networks and publishes only the HTTPS proxy on loopback. Ignored, file-mounted local secrets serve the isolated test stack. Persistent named volumes cover data stores. A protected metrics endpoint and optional private Prometheus collector expose health and queue signals. This is a single-host, local-CA topology, not a production hosting design.

See `DEPLOYMENT_GUIDE.md`, `OPERATIONS_RUNBOOK.md`, `SECURITY_REVIEW.md`, and `STAGING_OUTAGE_MATRIX.md` for configuration, operations, security boundaries and recovery evidence.

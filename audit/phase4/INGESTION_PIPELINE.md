# Ingestion pipeline

Upload validates supported file type and size, stores the original, creates a document/version and a durable pending job, and returns that job ID. The worker leases jobs from PostgreSQL, parses text, chunks with offsets, embeds locally, writes Qdrant points, extracts conservative explicit graph relations with source provenance, then marks the job complete or failed. Retry targets a failed current index. Lease recovery handles abandoned claims.

Replacement creates a new version and index job. When the new version is active, stale Qdrant points and graph relations are removed; explicit version history and previews remain. Soft deletion immediately hides the document from app/search and schedules durable index cleanup. The live version smoke test checked physical stale-vector removal and fresh graph provenance. Failure/retry and permission checks have dedicated unit and browser coverage.

Connector synchronization remains closed. PDF/DOCX parsing has tests, but the complete browser journey used synthetic TXT files. Windows local DOCX `lxml` import is blocked by Application Control; the runtime container is used for parsing.

# Controlled staging outage and recovery, 17 December 2026

The private synthetic staging stack was probed using `tests/staging_outage_client.py`. Its test token was deleted after the drill. Services were stopped one at a time; no data volumes were removed.

| Stopped service | Observed failure | Recovery evidence |
| --- | --- | --- |
| API | Trusted HTTPS `/ready` returned 502 through the proxy | 200 after API restart |
| PostgreSQL | `/ready` returned 503 | 200 after database restart |
| Redis | `/ready` returned 503 | 200 after Redis restart |
| Qdrant | Authenticated search returned 503, `Source search is temporarily unavailable`; graph stayed 200 | Search and graph returned 200 after restart |
| Neo4j | Authenticated graph returned 503, `The workspace graph is temporarily unavailable`; search stayed 200 | Graph returned 200 eight seconds after container health |

These short single-service probes verify controlled errors and eventual recovery. They do not establish in-flight job recovery, automated failover, sustained outage tolerance, alert delivery, or Gemini network outage behavior.

The cold backup and rollback drill used seven named volumes. Checksums were verified before restoration to a separate unpublished Compose project. Original and restored fingerprints matched: 11 documents, versions, chunks and permissions; 10 vectors and graph nodes; seven relationships; one search check; and the same stored-file SHA-256. The untouched original stack returned the same fingerprint and trusted HTTPS `/ready` 200 after restart. Local cold restoration does not establish offsite retention or production RPO/RTO.

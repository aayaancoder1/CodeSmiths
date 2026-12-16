# Isolated failure and recovery evidence

## Worker heartbeat, 16 December 2026

The one synthetic-data worker was stopped through the existing Compose project. The protected `/internal/metrics` endpoint reported one recent worker before the stop, zero after the 30-second Redis heartbeat expired, and one after the worker restarted. The endpoint required the generated test-only `X-Ops-Token` header; an unauthenticated scrape returned 403. No uploaded document content or key value was logged or recorded in this report.

This proves a stopped worker is observable after heartbeat expiry in the isolated single-worker stack. It does not prove alert delivery, job recovery from an in-flight crash, or behavior during PostgreSQL, Redis, Qdrant, Neo4j or Gemini failures. Those controlled scenarios remain open in the Phase 5 closure ledger.

## API scrape, 16 December 2026

The optional private Prometheus container scraped the protected API successfully (`up=1`). After the isolated API was stopped, a subsequent scrape reported `up=0`. The API was restarted and a later scrape reported `up=1`; Compose showed the API healthy and worker running. Promtool accepted the scrape configuration and seven alert rules. This verifies target failure and recovery signals. The two-minute API alert threshold was not waited out, and no notification receiver is configured.

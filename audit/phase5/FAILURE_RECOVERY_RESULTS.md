# Isolated failure and recovery evidence

## Worker heartbeat, 16 December 2026

The one synthetic-data worker was stopped through the existing Compose project. The protected `/internal/metrics` endpoint reported one recent worker before the stop, zero after the 30-second Redis heartbeat expired, and one after the worker restarted. The endpoint required the generated test-only `X-Ops-Token` header; an unauthenticated scrape returned 403. No uploaded document content or key value was logged or recorded in this report.

This proves a stopped worker is observable after heartbeat expiry in the isolated single-worker stack. It does not prove alert delivery, job recovery from an in-flight crash, or behavior during PostgreSQL, Redis, Qdrant, Neo4j or Gemini failures. Those controlled scenarios remain open in the Phase 5 closure ledger.

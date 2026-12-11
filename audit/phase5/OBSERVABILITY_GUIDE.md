# Phase 5 observability and alert definitions

Updated 10 December 2026. This describes the current development baseline and the alert contract to implement before a staffed production release. It does not claim a deployed dashboard, exporter or paging service.

## Signals available now

- `GET /health` confirms only that the API process responds. `GET /ready` checks PostgreSQL and Redis; neither probes the indexing worker, Qdrant, Neo4j nor Gemini (`backend/app/api/health.py`).
- The request middleware writes one compact JSON `http_request` record with request ID, HTTP method, route template, status and duration in milliseconds. It omits raw URL, query, document content and credentials (`backend/app/middleware/tenant.py`). The response includes `X-Request-ID` for correlation.
- The document worker logs failed jobs, lost leases and claim failures without exception text or source content (`backend/app/workers/document_index.py`). Its retry loop sleeps two seconds after a claim failure. The `jobs` table records status, attempts, scheduled retry and lease deadline (`backend/app/models/job.py`).
- Grounded-answer responses include per-request retrieval and model duration, source counts, model attempts and provider token usage when available (`backend/app/services/grounded_answer.py`). This is response telemetry, not a durable metrics time series. It must not be logged with answer text or source passages.

## Proposed alert contract

| Signal | Initial threshold | Response | Current gap |
| --- | --- | --- | --- |
| API readiness | Three failed `/ready` probes within two minutes | Check PostgreSQL and Redis health, then API logs by request ID | No external probe or alert delivery |
| API errors | 5xx rate above 5% over five minutes, minimum 20 requests | Group by route template and inspect correlated errors | JSON logs exist; no aggregation |
| API latency | p95 above 2 s over five minutes, minimum 20 requests | Separate upload, search and conversation routes before tuning | No percentile collector |
| Pending indexing | Oldest ready `pending` job older than ten minutes | Check worker process, queue claim errors and downstream stores | No queue-depth exporter |
| Terminal ingestion failure | At least one new `failed` job in 15 minutes | Inspect job ID and sanitized worker error; retry only after cause is understood | No failed-job alert |
| Stale running lease | Any `running` job with `lease_until` over one minute in the past | Verify worker state and lease recovery before manual action | No worker heartbeat metric |
| Model failure | 503 rate on grounded-answer routes above 5% with at least 20 requests | Check model configuration, rate limits and provider status; preserve abstention/error distinction | No model-specific aggregate counter |

These are starting thresholds, **not measured service objectives**. Tune only after a representative concurrency baseline. Never page solely on a tiny denominator. Monitoring queries must use a dedicated least-privilege account and avoid exposing tenant IDs or document text in public dashboards.

## Operator checks in the isolated local stack

1. Check `GET http://127.0.0.1:18002/health` and `/ready`. A healthy `/health` with failing `/ready` indicates a dependency path, not necessarily a dead API process.
2. Inspect API and worker logs for `http_request`, `failed`, `lease was lost` and `could not claim`. Correlate API responses using `X-Request-ID`. Do not paste raw logs into public issues.
3. For a suspected queue stall, inspect counts by `status`, oldest `created_at`, `run_after` and `lease_until` in the isolated `jobs` table. Check the worker and Qdrant/Neo4j before retrying; restarting the API alone does not process jobs.
4. Verify a recovery with a new synthetic upload and its completed index job. Do not mutate shared or production jobs as a probe.

## Remaining implementation

Add an aggregate metrics collector, worker heartbeat and queue metrics, model failure counters, resource measurements, dashboards, and alert delivery. Test outages and alert behavior in isolated staging before assigning owners or claiming operational readiness. The Redis readiness ping now runs off the event loop with two-second socket connection and read timeouts; this prevents a slow probe from stalling unrelated async requests but is not a full concurrency benchmark.

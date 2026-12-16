# Phase 5 observability and alert definitions

Updated 16 December 2026. This describes the current isolated development signals and the alert contract to implement before a staffed production release. It does not claim a deployed dashboard or paging service.

## Signals available now

- `GET /health` confirms only that the API process responds. `GET /ready` checks PostgreSQL and Redis; neither probes the indexing worker, Qdrant, Neo4j nor Gemini (`backend/app/api/health.py`).
- The request middleware writes one compact JSON `http_request` record with request ID, HTTP method, route template, status and duration in milliseconds. It omits raw URL, query, document content and credentials (`backend/app/middleware/tenant.py`). The response includes `X-Request-ID` for correlation.
- The document worker logs failed jobs, lost leases and claim failures without exception text or source content (`backend/app/workers/document_index.py`). Its retry loop sleeps two seconds after a claim failure. The `jobs` table records status, attempts, scheduled retry and lease deadline (`backend/app/models/job.py`).
- Grounded-answer responses include per-request retrieval and model duration, source counts, model attempts and provider token usage when available (`backend/app/services/grounded_answer.py`). This is response telemetry, not a durable metrics time series. It must not be logged with answer text or source passages.
- `GET /internal/metrics` exports Prometheus text only when `OPS_METRICS_TOKEN` is configured with at least 32 characters and supplied in `X-Ops-Token`. Without a configured token it returns 404; a wrong token returns 403. It is omitted from OpenAPI. The API container alone receives the token in isolated Compose. Put the endpoint on a private monitoring network in a deployment; never place the token in the frontend.
- The exporter includes bounded API route-template/status-class request counters and latency buckets; model-call success/failure counters and latency buckets; per-status global job counts, oldest pending age, recent worker heartbeat count, and API process CPU/memory. It has no tenant, document, prompt, answer or credential labels. These in-process API counters reset on restart and do not aggregate replicas. Queue counts are queried from PostgreSQL at scrape time; worker heartbeat keys expire after 30 seconds in Redis.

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

## Controlled worker outage, 16 December 2026

With a generated test-only token in ignored `.env`, the isolated private-network scrape returned 403 without the token and 200 with it. It reported `codesmiths_workers_recent 1.0`. After the one local worker was stopped and its 30-second Redis heartbeat expired, the protected scrape reported `0.0`; after restart it reported `1.0`. The worker was restored. This verifies detection of this controlled outage, not alert delivery or every failure mode. The local metrics scrape also reported zero pending/running jobs at that moment; historical completed/failed counts were present but are not treated as a fresh failure rate.

## Optional private monitoring stack

`backend/compose.monitoring.yml` adds a digest-pinned Prometheus 3.17.0 container on an internal monitoring network. Only the API joins both the application and monitoring networks. The Prometheus UI binds to `127.0.0.1:19090`; its retained time series use a named volume with seven-day retention, 512 MiB memory and one CPU limits. The scraper reads `X-Ops-Token` from the ignored `.local-monitoring/ops_metrics_token` file, which must contain the same generated test-only value as `OPS_METRICS_TOKEN` in ignored `.env`. Never commit either value or expose the Prometheus UI publicly.

For the isolated synthetic stack only, add the overlay to the existing Compose commands: `docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.monitoring.yml up -d prometheus`. Validate with `docker compose ... run --rm --no-deps --entrypoint promtool prometheus check config /etc/prometheus/prometheus.yml`, then query `docker exec codesmiths-phase4-local-prometheus-1 promtool query instant http://127.0.0.1:9090 up`.

On 16 December, Promtool accepted the configuration and all seven rules. The actual scrape reported `up=1`, then `up=0` after the isolated API was stopped, then `up=1` after it restarted. The API and worker were restored. Alert rules are evaluated locally; no Alertmanager receiver or human notification is configured. The rules are initial thresholds, not measured service objectives.

## Remaining implementation

Configure a protected alert receiver and ownership, then test delivery. Validate the monitoring topology behind deployment-specific TLS and access controls. Test PostgreSQL/Redis/Qdrant/Neo4j/Gemini outages and alert behavior in isolated staging before claiming operational readiness. The Redis readiness ping runs off the event loop with two-second socket connection and read timeouts; this prevents a slow probe from stalling unrelated async requests but is not a full concurrency benchmark.

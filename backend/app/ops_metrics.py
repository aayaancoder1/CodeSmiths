"""Bounded operational metrics without tenant or document labels."""

from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram, ProcessCollector

REGISTRY = CollectorRegistry(auto_describe=True)
ProcessCollector(registry=REGISTRY)

API_REQUESTS = Counter(
    "codesmiths_api_requests", "API requests by route template and status class",
    ["method", "route", "status_class"], registry=REGISTRY,
)
API_LATENCY = Histogram(
    "codesmiths_api_request_seconds", "API request duration",
    ["route"], buckets=(.01, .05, .1, .25, .5, 1, 2, 5, 10, 30), registry=REGISTRY,
)
MODEL_REQUESTS = Counter(
    "codesmiths_model_requests", "Grounded-answer model calls by outcome",
    ["outcome"], registry=REGISTRY,
)
MODEL_LATENCY = Histogram(
    "codesmiths_model_request_seconds", "Grounded-answer model call duration",
    buckets=(.1, .5, 1, 2, 5, 10, 20, 35), registry=REGISTRY,
)
JOBS = Gauge("codesmiths_jobs", "Indexing jobs by status", ["status"], registry=REGISTRY)
OLDEST_PENDING = Gauge("codesmiths_oldest_pending_job_seconds", "Age of oldest pending job", registry=REGISTRY)
WORKERS = Gauge("codesmiths_workers_recent", "Workers reporting a heartbeat within 30 seconds", registry=REGISTRY)

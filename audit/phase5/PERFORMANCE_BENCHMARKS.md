# Isolated API concurrency baseline

Run on 2026-12-11 against the local API at `127.0.0.1:18002` with `backend/.venv/Scripts/python.exe audit/phase5/tests/concurrent_documents_benchmark.py`.

Eight newly registered synthetic users each issued 12 authenticated empty-document-list requests in separate workspaces. All 96 requests returned HTTP 200 with empty results; no cross-workspace data appeared. Wall time was 2.13 s, observed throughput 45.1 requests/s, latency p50 124.9 ms, p95 579.6 ms, max 621.1 ms, mean 172.2 ms. Zero requests failed.

This is a local development baseline for one read path. It does not establish production capacity, concurrent upload or indexing performance, retrieval latency, Gemini latency, or resource budgets. The benchmark creates synthetic accounts but no documents or external model calls. Future runs should compare results on the same stack and load.

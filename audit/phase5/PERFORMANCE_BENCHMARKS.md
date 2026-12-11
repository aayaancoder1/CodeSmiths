# Isolated API concurrency baseline

Run on 2026-12-11 against the local API at `127.0.0.1:18002` with `backend/.venv/Scripts/python.exe audit/phase5/tests/concurrent_documents_benchmark.py`.

Eight newly registered synthetic users each issued 12 authenticated empty-document-list requests in separate workspaces. All 96 requests returned HTTP 200 with empty results; no cross-workspace data appeared. Wall time was 2.13 s, observed throughput 45.1 requests/s, latency p50 124.9 ms, p95 579.6 ms, max 621.1 ms, mean 172.2 ms. Zero requests failed.

This is a local development baseline for one read path. It does not establish production capacity, concurrent upload or indexing performance, retrieval latency, Gemini latency, or resource budgets. The benchmark creates synthetic accounts but no documents or external model calls. Future runs should compare results on the same stack and load.

## Concurrent indexing

On the same isolated stack, four separate synthetic workspaces uploaded 6,200-byte text documents concurrently using `backend/.venv/Scripts/python.exe audit/phase5/tests/concurrent_indexing_benchmark.py`. Upload times were 0.14–0.19 s. All four jobs completed in 2.41, 4.43, 6.49 and 8.55 s respectively; total wall time was 8.61 s. The script deleted all four uploaded documents after observing completion.

An initial run with approximately 155 KB of repeated synthetic text per document exceeded the script's 120-second indexing window for at least one of four jobs. That attempt did not establish a full completion time and is not counted as a passing large-file benchmark. The worker was running and its recent logs showed vector writes; no root cause or bottleneck has been confirmed. Larger-file and concurrent-worker limits remain open.

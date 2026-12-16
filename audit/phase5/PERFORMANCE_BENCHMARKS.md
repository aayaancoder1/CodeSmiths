# Isolated API concurrency baseline

Run on 2026-12-11 against the local API at `127.0.0.1:18002` with `backend/.venv/Scripts/python.exe audit/phase5/tests/concurrent_documents_benchmark.py`.

Eight newly registered synthetic users each issued 12 authenticated empty-document-list requests in separate workspaces. All 96 requests returned HTTP 200 with empty results; no cross-workspace data appeared. Wall time was 2.13 s, observed throughput 45.1 requests/s, latency p50 124.9 ms, p95 579.6 ms, max 621.1 ms, mean 172.2 ms. Zero requests failed.

This is a local development baseline for one read path. It does not establish production capacity, concurrent upload or indexing performance, retrieval latency, Gemini latency, or resource budgets. The benchmark creates synthetic accounts but no documents or external model calls. Future runs should compare results on the same stack and load.

## Concurrent indexing

On the same isolated stack, four separate synthetic workspaces uploaded 6,200-byte text documents concurrently using `backend/.venv/Scripts/python.exe audit/phase5/tests/concurrent_indexing_benchmark.py`. Upload times were 0.14–0.19 s. All four jobs completed in 2.41, 4.43, 6.49 and 8.55 s respectively; total wall time was 8.61 s. The script deleted all four uploaded documents after observing completion.

An initial run with approximately 155 KB of repeated synthetic text per document exceeded the script's 120-second indexing window for at least one of four jobs. That attempt did not establish a full completion time and is not counted as a passing large-file benchmark. The investigation below identifies the dominant costs. Concurrent-worker limits remain open.

## Indexing bottleneck investigation (16 December 2026)

The isolated Compose stack had one worker. Host loopback forwarding was unavailable after Docker Desktop restarted, so the same bounded benchmark ran inside the read-only API container over the private Compose network. The worker and API bind-mounted the current source. The benchmark created separate workspaces and deleted uploaded documents in `finally` blocks. TXT parsing has no separate normalization stage; parsing/decoding and lookup were timed together.

Before the optimization, one 155,000-byte repeated-text document took 50.11 s from upload to completed index. The worker reported 193 chunks, 40.355 s embedding, 0.257 s Qdrant write, 0.007 s entity extraction, 6.543 s Neo4j work, 0.039 s DB chunk load, and 1.830 s queue wait. Upload-side parsing/lookup, chunking, and DB/metadata took 0.000, 0.052, and 0.144 s in a comparable run. One resource sample during this job showed worker CPU 386.18% and memory 3.938 GiB of the 7.623 GiB Docker limit. Those are point samples, not peaks. The 193 chunks contained only two distinct texts.

Exact duplicate chunk text is now embedded once per document; every chunk retains its own vector point and source identity. In a subsequent single-document run, the 155,000-byte repeated-text document completed in 10.33 s; the worker reported 0.361 s embedding for two distinct texts. A warm-worker four-workspace repeat completed all four 155,000-byte documents in 5.14 s, with individual end-to-end times of 2.52–5.07 s and no failures. Cold-start and warm-cache effects contribute to these comparisons, so the end-to-end change is not attributed entirely to the code change.

Distinct-text controls show the practical limit: a 28,290-byte document with 34 unique chunks completed in 8.16 s (5.025 s embedding); a 178,890-byte document with 209 unique chunks completed in 32.58 s (30.589 s embedding). Qdrant writes were 0.019 and 0.136 s respectively; Neo4j work was 0.032 and 0.175 s, with no extracted relationships. The original timeout was dominated by repeated embedding work and a single-worker queue. These tests do not establish throughput for concurrent workers, other document formats, or production infrastructure.

## One versus two workers, 16 December 2026

The same private-network benchmark ran four separate synthetic workspaces, each uploading a 28,290-byte TXT document with 34 distinct chunks. With one warmed worker, all four jobs completed without failure in 27.44 s wall time; individual upload-to-index times ranged 10.97–27.37 s. After scaling the isolated Compose service to two workers, two repeated runs completed without failures in 21.55 s and 25.34 s wall time; individual times ranged 10.62–25.24 s. A point sample during the second two-worker run showed 404.49% CPU/1.011 GiB memory for worker 1 and 420.39% CPU/1012 MiB for worker 2, under the shared 7.623 GiB Docker memory limit. These samples are not peaks.

Two workers improved one run by about 21% but another by only about 8%; the sample is too small and noisy to establish scaling efficiency. Local CPU contention and model initialization remain possible contributors. The second worker was removed and the original single-worker configuration restored after the comparison. The benchmark does not cover concurrent 178.9 KB distinct-text documents, PDF/DOCX load, sustained arrival rates or production resource limits.

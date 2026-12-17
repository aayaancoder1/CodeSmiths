# Phase 5 technical learning guide

1. **Follow a document through the system.** Start with the authenticated upload route, inspect its metadata transaction and durable indexing job, then trace the worker through parsing, chunking, embedding, Qdrant and Neo4j. An accepted upload is not searchable until the job completes.
2. **Trace authorization at each read boundary.** Compare the session tenant and document ACL checks in document, search, graph, citation and conversation routes. Derived indexes are candidates; database authorization remains the source of truth.
3. **Reproduce grounding checks.** Run the focused citation tests, then inspect `tests/retrieval_corpus.json` and `results/retrieval-evaluation.json`. Exact quotes prove provenance within model context, while semantic support requires separate claim review.
4. **Inspect reliability evidence.** Read `PERFORMANCE_BENCHMARKS.md` and `STAGING_OUTAGE_MATRIX.md`. The measured one/two-worker gain was small and workload-specific; short outage recovery does not prove sustained capacity.
5. **Understand release boundaries.** Read `KNOWN_LIMITATIONS.md` before using data beyond the synthetic corpus. A local CA, local secret mount and cold backup are useful rehearsal tools, not public certificate, managed secret or disaster recovery substitutes. The current frontend image also fails a fixable-high vulnerability gate.

For a clean verification run use the commands in `TEST_RESULTS.md`; do not copy ignored credentials into source control or expose the private data services.

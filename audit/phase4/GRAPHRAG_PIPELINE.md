# Graph and retrieval pipeline

Source passages are vector-indexed in Qdrant with workspace, document and chunk identity. Search applies workspace and document ACL filters and a heuristic 0.55 similarity cutoff. An explicit-predicate extractor records entity relationships and originating document, chunk and quote in Neo4j. The graph endpoint returns only relationships visible to the caller; the frontend offers relationship inspection and a source quote.

Ask gathers accessible evidence, combines vector results with available graph context, abstains if evidence is insufficient, and requests Gemini only when a key is configured. Returned citations must identify supplied source IDs and exact quotes. This is provenance validation, **not** semantic entailment. Without a key, a source-backed question produces an explicit unavailable state rather than a fake answer.

The five-question synthetic evaluation found vector top-1 4/4 on answerable questions and expected graph edges 3/3 on explicit-relation questions. It did not show graph recall improvement. See `RETRIEVAL_EVALUATION.md` and `AI_EVALUATION_REPORT.md`.

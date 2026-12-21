# AI pipeline: from text to inspectable answer

## 1. Prepare source passages

`backend/app/api/documents.py` accepts only validated TXT, Markdown, PDF and DOCX uploads. `IngestionService.ingest_connector_document` selects a parser, extracts text and metadata, creates a `DocumentVersion`, and splits text with `RecursiveCharacterChunker(chunk_size=1000, chunk_overlap=200)`. It commits chunks and an indexing job in PostgreSQL. A successful 201 response means the job exists, not that search is ready.

`backend/app/workers/document_index.py:run_once` claims a job with a lease. `backend/app/services/vector_index.py:index_chunks` embeds distinct passage text using a local embedding model and writes a vector point per chunk to Qdrant. It later removes vectors from obsolete versions. `backend/app/graph/provenance.py:extract_supported_relations` accepts only explicit patterns such as “Atlas Checkout depends on Meridian Ledger”; each Neo4j edge retains a source quote and offsets. A relationship not written in a supported form will not appear in the graph.

## 2. Retrieve and authorize

`backend/app/services/evidence_search.py:_vector_candidates` queries Qdrant with a tenant filter and a 0.65 similarity floor calibrated on a small synthetic corpus. `search_evidence` then loads each candidate chunk from PostgreSQL, requires the active document version, checks tenant IDs and asks `PermissionEngine` for read access. This second check matters: Qdrant is an index, not an authorization database.

`backend/app/services/graph_intelligence.py` checks graph-related spans against the same source visibility. `answer_question` in `backend/app/services/grounded_answer.py` merges vector and graph evidence, removes duplicate chunk IDs and caps the model context at five passages. Phase 5 measured equal vector-only and graph-assisted recall on its 40-question corpus, with slightly lower combined precision. The graph is useful for exploration and provenance; a retrieval improvement is not established by that test.

## 3. Generate or abstain

No authorized evidence produces the explicit abstention string without calling Gemini. If evidence exists but the optional key is absent or the provider fails, the API returns a controlled unavailable state; source search remains usable. When configured, `_call_gemini` sends the question and authorized passages as untrusted data to Gemini 2.5 Flash, asks for structured JSON, limits output and uses one bounded retry for selected transient errors. Document text cannot choose the request host.

`_validated_answer` requires a nonempty answer, one to ten citations, known source IDs and exact quotes present in the text actually supplied to Gemini. If any check fails, the answer is withheld. The source inspector can show the underlying quote and excerpt. This does not establish semantic entailment: a model might quote a true sentence while making a broader unsupported claim. The selected Phase 5 live evaluation manually reviewed seven claims from seven model calls; it is not a general accuracy estimate.

## 4. Try it yourself

Use the four files in `demo/northstar/`. Ask when INC-274 occurred, inspect the cited sentence, then ask for its revenue loss. The source explicitly says no revenue estimate exists. Compare the observed answer to the document, not to what you expect a language model to say. If the graph is empty, first confirm indexing completed and inspect whether the source sentence matches an explicit relation pattern.

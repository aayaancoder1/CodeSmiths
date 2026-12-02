# AI pipeline assessment notes

Static inspection unless explicitly marked runtime. No external services invoked.

## Findings
- **Critical:** Graph expansion accepts tenant_id but never uses it in lookups/traversal (`backend/rag/graph_expander.py:26–48,50–129`). `/api/graph` returns all nodes and properties with no tenant predicate (`backend/app/api/ask.py:313–354`). `/api/ask` lets callers choose tenant identity (`:20–22,149–153`). Tenant filtering in Qdrant is real but cannot authenticate caller authority.
- **High:** Document evidence never enters prompt as chunk text. `backend/rag/prompt_builder.py:10–22` includes ID, permissions and metadata only. `backend/embeddings/qdrant_client.py:112–117` stores metadata rather than text. Generated answers cannot be assumed grounded in original document contents.
- **High:** Citation builder assigns every retrieved document to entire answer when filename absent; confidence defaults to 0.9 (`backend/citations/citation_builder.py:10–32`). This is source enumeration, not factual claim attribution.
- **High:** Graph seed mapping is hardcoded to payment/incident/redis/slack filename substrings (`backend/rag/graph_expander.py:12–24`), not extracted document/entity relationships. Generic documents get no graph expansion. Both LLM entity and relationship extractors return empty arrays (`backend/graph/entity_extractor.py:19–21`, `relationship_extractor.py:19–21`).
- **High:** Chunker removes separators with split then joins fragments using empty string (`backend/app/chunking/chunker.py:64,102,120`). Merged chunks may not exist in original text; fallback assigns offsets 0/0 (`:128–138`). No size/overlap parameter validation. Preserve source characters and assert text equals source span.
- **High:** Shared vector point IDs use document/chunk ID without tenant prefix (`backend/embeddings/qdrant_client.py:94–99`); delete filter lacks tenant (`:174–199`). Caller-provided duplicate IDs can overwrite points across tenants in shared collection; deletion API needs tenant scoping.
- **Medium:** Async ask route executes blocking model inference, database and LLM calls inline (`backend/app/api/ask.py:127–177`). Singleton initialization comment claims GIL safety but check/init sequence has no lock (`:61–120`). Cold start loads model and opens graph connection.
- **Medium:** No synthesis timeout/retry/budget or output validation (`backend/rag/synthesis.py:27–36`); context builder merely wraps inputs. Prompt instructions provide no enforceable injection defense; metadata and graph property text enter user prompt. No measured resistance or abstention evaluation.
- **Medium:** Stats count all tenants, conflates vector points with documents, and reports ONLINE after count failures (`backend/app/api/ask.py:256–290`).
- **High operational hazard:** `test_graph_rag.py:30–32` runs global Neo4j MATCH (n) DETACH DELETE n. Do not execute root integration demo scripts against existing databases. Tests use live services, not isolated fixtures.

## Feature classifications
| Feature | Status | Evidence |
|---|---|---|
| Local MiniLM embedding implementation | Unverified end-to-end | provider.py:27–35 calls real SentenceTransformer; dimension hardcoded 384 even configurable model |
| Qdrant vector search | Unverified end-to-end | real query_points with tenant filter; ask uses company_brain_demo top 3 |
| Generic RetrievalService.retrieve | Mocked | backend/retrieval/service.py:16–18 zero vector |
| BM25 | Mocked | backend/retrieval/bm25/service.py:27–43 fixed result and fake tokens |
| RRF and weighted fusion | Mocked | backend/retrieval/hybrid/fusion.py:26–35,49–58 fixed results |
| Rerank | Mocked | backend/rerank/service.py:9–11 slices candidates |
| Graph extraction | Unimplemented | both extractor concrete classes return [] |
| Graph traversal | Partially working implementation; live unverified | actual BFS depth 3 but hardcoded seeds and no tenant enforcement |
| Gemini synthesis | Unverified | real SDK call requires GEMINI_API_KEY and live context services |
| Citation grounding | Mocked attribution heuristic | filename match or whole-answer attachment, no entailment |
| Brain integrated ingestion | Unimplemented | backend/brain/pipeline.py:15–20 pass |
| Brain integrated retrieval | Mocked | backend/brain/pipeline.py:22–35 fixed answer and 150ms |
| Answer quality evaluation | Mocked | backend/evaluation/answer_metrics.py:10–16 always 1.0 |
| Planner | Partially working deterministic implementation | keyword templates and topological order, planner_agent.py:14–85; not LLM planning |
| Jira/document/email/meeting execution | Mocked | agent_orchestration/tool_executor/tool_adapters.py returns fixed IDs/results |

## Actual query flow
Ask API -> SentenceTransformer query embedding -> shared Qdrant collection filtered by caller tenant -> filename-based seed lookup -> unscoped Neo4j BFS -> metadata/graph prompt -> Gemini -> heuristic citations -> answer and entity lists. BM25, hybrid fusion, reranking, brain pipeline and agent workflow are not invoked in this route.

## Preserve
Provider interfaces; actual vector storage integration and filter mechanism; explicit Pydantic models; bounded-depth graph traversal skeleton; deterministic workflow dependency validation; source tracking boundary. Replace placeholder internals, not necessarily their interfaces. Production acceptance requires an isolated ingestion-to-answer fixture with known evidence, tenant adversarial tests, deletion consistency, claim-supported citations, and measured retrieval/faithfulness benchmarks.

## Runtime probe
Initial root-qualified chunker import failed because package initializer imports app.*; backend must be on PYTHONPATH. A follow-up local probe was attempted with backend PYTHONPATH (see parent tool result). No external integration tests were run by this agent.

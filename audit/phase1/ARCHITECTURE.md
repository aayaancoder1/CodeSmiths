# Current architecture (Phase 1)

This describes code paths, not the architecture claimed in the README. The frontend is React 18/Vite/Tailwind (`package.json`, `vite.config.js`). It has four mounted product routes plus login (`src/routes/AppRoutes.jsx:17-36`). Vite proxies `/api` to port 8000. The documented `demo_server.py` mounts only `backend.app.api.ask`; the separate full `backend/app/main.py` mounts ingestion, connector, permission, job and audit APIs, plus ask. Neither server supplies frontend authentication.

```mermaid
flowchart LR
  UI[React UI] -->|/api/ask, stats, graph| Demo[Demo FastAPI]
  UI -. no mounted UI integration .-> Full[Full FastAPI]
  Demo --> Ask[Ask route]
  Full --> Ask
  Full --> PG[(PostgreSQL)]
  Full --> Redis[(Redis/Celery)]
  Ask --> Embed[SentenceTransformer]
  Ask --> Q[(Qdrant)]
  Ask --> Graph[(Neo4j)]
  Ask --> Gemini[Gemini API]
```

The full ingestion flow is `file/connector → parser → chunker → metadata/ACL → PostgreSQL → Redis publication` (`backend/app/services/ingestion.py`). No subscribing indexing consumer was found, so this path does not demonstrably populate Qdrant or Neo4j. Google Drive, Notion, Slack export and Jira export connectors return fixtures (`backend/app/connectors/`). Original upload bytes are not durably stored by the inspected path.

```mermaid
flowchart LR
  Upload[Upload or connector] --> Parse[PDF/DOCX/text parser]
  Parse --> Chunk[Chunker]
  Chunk --> Ingest[Ingestion service]
  Ingest --> PG[(Documents, versions, chunks, ACL, audit in PostgreSQL)]
  Ingest --> Pub[Redis Pub/Sub event]
  Pub -. consumer not found .-> Index[Qdrant / Neo4j indexing]
```

The actual ask flow embeds a query, searches fixed `company_brain_demo` in Qdrant with a caller supplied tenant ID, expands Neo4j via filename based seed mapping, sends metadata and graph data to Gemini, then generates heuristic citations (`backend/app/api/ask.py:127-185`, `backend/rag/`). BM25, fusion, rerank, evaluation, brain pipeline and agent orchestration are not invoked by this route.

```mermaid
flowchart LR
  Q[Question + caller tenant] --> E[Query embedding]
  E --> V[Qdrant top 3]
  V --> S[Filename seed mapping]
  S --> G[Neo4j traversal, no tenant predicate]
  V --> P[Prompt with metadata, not chunk text]
  G --> P
  P --> L[Gemini]
  L --> C[Heuristic citations]
  C --> A[Answer]
```

External requirements: PostgreSQL, Redis/Celery for full ingestion; Qdrant, Neo4j, SentenceTransformer model and `GEMINI_API_KEY` for live ask. `backend/docker-compose.yml` defines only PostgreSQL and Redis. `backend/pyproject.toml` omits several AI dependencies and a sync PostgreSQL migration driver. See `CONNECTOR_NOTES.md`, `PARSER_NOTES.md`, and `AI_NOTES.md` for detailed evidence.

# CodeSmiths backend

The Phase 4 FastAPI service lives in `app/`. Start the isolated PostgreSQL, Redis, Qdrant, and Neo4j services with `compose.phase4.yml`, apply Alembic migrations, then run `uvicorn app.main:app` and the document worker. See `../audit/phase4/LOCAL_SETUP.md` for local-only configuration and verification commands.

The full backend must not be connected to real organizational data while Phase 4 authorization, graph, and grounding checks remain unfinished.

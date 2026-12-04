# Integration test results

The disposable stack ran PostgreSQL, Redis, Qdrant, Neo4j, API and worker with loopback-only host ports. Health/readiness returned 200. Live HTTP smokes passed account/session/tenant isolation, ingestion and vector indexing, graph provenance, document replacement/history/preview and stale-point removal, and invitations/member ACLs. The worker completed synthetic jobs. `retrieval_live_eval.py` measured a three-document/five-question synthetic corpus.

The live Playwright journeys `verify-live-frontend.mjs`, `verify-membership.mjs` and `verify-live-answer.mjs` passed real browser/backend workflows, including Gemini answer generation and saved citation inspection. Mock-contract `verify-frontend.mjs` and `verify-chat.mjs` covered light/dark and 1440/768/390/320 px; mock screenshots are named by screen/theme/width and live screenshots carry `live-`. The browser checks include overflow, keyboard citation dismissal/focus return, membership grant/revoke and mobile navigation.

These tests used isolated synthetic data. Intermittent model abstention and a 503 were observed in separate evaluation runs, so availability and answer quality are not production claims. See `TEST_RESULTS.md` for commands.

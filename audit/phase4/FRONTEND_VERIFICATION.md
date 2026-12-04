# Phase 4 frontend verification

The real workspace now uses bearer authentication, server-owned documents and conversations, live source search, provenance-bearing graph topology, document version preview/replacement, indexing status and retry, workspace invitations and membership, document ACL management, owner audit access, and an honest overview. Demo data remains clearly separate. Tokens are held in memory, so a full refresh requires sign-in again.

`npm run lint` and `npm run build -- --outDir audit/phase4/build` pass. The build reports a stale Browserslist dataset advisory. The project is JavaScript and has no separate type-check script.

`verify-frontend.mjs` and `verify-chat.mjs` pass with mocked API fixtures at 1440, 768, 390 and 320 px in light and dark themes. They check upload/search/auth UI, saved conversation retry, citation inspection, Escape and focus restoration, and horizontal overflow. The matching screenshots in `screenshots/` are **mocked-contract captures**.

`verify-live-frontend.mjs` passes against isolated PostgreSQL, Redis, Qdrant, Neo4j, API and worker. It registers a synthetic owner, progresses through onboarding, checks no-evidence abstention, uploads and indexes files, searches a passage, inspects a graph relationship and quote, replaces a document and views version history, receives the truthful no-key answer failure, restores saved history after sign-out/sign-in, checks overview and deletion hiding. `verify-membership.mjs` passes owner invitation, member join, document read grant, read-only preview without replace/delete, and revocation. Actual rendered captures have the `live-` prefix.

Impeccable critique led to explicit real/demo separation, passage inspection instead of bare source IDs, and removal of misleading integration states. Emil Kowalski interaction review led to fast feedback, focus containment, Escape dismissal, focus return, and restrained transitions. A live graph capture revealed an invalid accent token; it was corrected and rechecked. Desktop and mobile onboarding, overview, history, member and permission states were visually inspected.

Live model output, semantic claim entailment, and adversarial prompt-injection behavior remain unverified without an external test key. Catalog and conversation lists return bounded latest records; full pagination is not implemented. See `KNOWN_LIMITATIONS.md`.

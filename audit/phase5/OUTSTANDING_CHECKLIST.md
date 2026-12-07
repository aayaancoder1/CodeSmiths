# Phase 5 working checklist

Updated 7 December 2026 against merged PRs #3–18 and the current pagination branch. This is a task ledger, not a readiness verdict.

## Verified and merged

- [x] Locked frontend/backend clean installation, isolated Compose startup and migration CI (#3, #5).
- [x] Worker crash recovery and lease fencing (#6, #10).
- [x] HttpOnly DB-backed sessions, logout, Origin check and Redis login throttle (#8, #9).
- [x] Isolated cold backup and restore with data/provenance comparison (#11).
- [x] Frontend and Python runtime advisory gates and zero known advisories at the checked locks (#12, #13); this is time-bound.
- [x] Public backend exception response redaction (#14).
- [x] ESLint advisory fix and flat lint configuration (#16).
- [x] Safe operational logging and audit stdout redaction (#15).
- [x] Bounded caller-controlled correlation IDs and explicit threat model (#17).
- [x] PDF/DOCX upload, indexing, search and browser verification (#18).

## In progress

- [ ] Complete document and conversation pagination (current branch).

## Remaining implementation and evidence

- [ ] Independent threat review and security matrix: tenant, IDOR, ACL revocation, XSS/CSRF/CORS, upload/path/SSRF, SQL/Cypher, job and cache isolation; add regression cases for confirmed gaps.
- [ ] Registration/invitation throttling, session rotation, account recovery, invitation lifecycle and expired/revoked-session journeys.
- [ ] Remaining replacement/reindex/delete formats, large document and simultaneous-user/worker tests.
- [ ] Wider labeled AI corpus and thresholds, deterministic retrieval comparison, semantic claim review, live Gemini reliability/latency/cost and prompt-injection/abstention tests.
- [ ] Structured request/worker logs, operational metrics, health alerts and troubleshooting evidence without sensitive payloads.
- [ ] Concurrency, latency percentile, throughput and resource benchmarks with bottleneck analysis.
- [ ] CI secret/container/static scans and browser smoke gate, using no paid model key.
- [ ] TLS/private-network/secret/storage/limits deployment configuration validated in isolated staging; backup retention, rollback and operations runbooks.
- [ ] Final browser responsive/accessibility/theme verification; full regression; all Phase 5 reports, architecture/backlog update, weighted scores and separate readiness verdicts.

No public deployment, paid infrastructure or Phase 6 work is authorized.

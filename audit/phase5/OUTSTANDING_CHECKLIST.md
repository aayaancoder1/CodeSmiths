# Phase 5 working checklist

Updated 8 December 2026 against merged PRs #3–24 and the current main tree. This is a task ledger, not a readiness verdict.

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
- [x] Document and conversation pagination, tenant-safe HTTP paging, mobile controls (#19).
- [x] Registration and invitation attempt limits backed by Redis (#20).
- [x] Bounded structured request summaries without raw URLs or credentials (#21).
- [x] Production HTTPS origin validation and aligned CORS (#22).
- [x] Read-only API/worker roots, dropped capabilities and local PDF/DOCX smoke (#23).
- [x] Hosted Chromium demo, responsive and axe smoke in both themes (#24).

## In progress

- [ ] Independent security regression matrix and confirmed defect fixes (current branch).

## Remaining implementation and evidence

- [ ] Independent threat review and security matrix: tenant, IDOR, ACL revocation, XSS/CSRF/CORS, upload/path/SSRF, SQL/Cypher, job and cache isolation; add regression cases for confirmed gaps.
- [ ] Session rotation, account recovery and expired/revoked-session browser journeys.
- [ ] Remaining replacement/reindex/delete formats, large document and simultaneous-user/worker tests.
- [ ] Semantic claim review, live Gemini reliability/latency/cost, generated-answer prompt-injection and abstention tests. Current branch measures a 14-document/40-question retrieval corpus, with one unanswerable false source and no graph recall lift.
- [ ] Worker metrics/logs, aggregate operational metrics, health alerts and troubleshooting evidence without sensitive payloads.
- [ ] Concurrency, latency percentile, throughput and resource benchmarks with bottleneck analysis.
- [ ] CI secret/container/static scans, using no paid model key.
- [ ] TLS/private-network/secret/storage/limits deployment configuration validated in isolated staging; backup retention, rollback and operations runbooks.
- [ ] Final browser responsive/accessibility/theme verification; full regression; all Phase 5 reports, architecture/backlog update, weighted scores and separate readiness verdicts.

No public deployment, paid infrastructure or Phase 6 work is authorized.

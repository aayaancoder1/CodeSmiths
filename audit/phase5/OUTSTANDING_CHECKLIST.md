# Phase 5 working checklist

Updated 10 December 2026 against merged PRs #3–30 and the current main tree. This is a task ledger, not a readiness verdict.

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
- [x] Invitation revocation, bounded job listing and independent security review (#25).
- [x] Citation validation against supplied passages and 40-question synthetic retrieval benchmark (#26, #27).
- [x] Bounded Gemini retry and validated token telemetry (#28).
- [x] Pinned static application and full-history secret scanning gates (#29, #30).

## In progress

- [ ] Independent security regression matrix and confirmed defect fixes (current branch).

## Remaining implementation and evidence

- [ ] Independent threat review and security matrix: tenant, IDOR, ACL revocation, XSS/CSRF/CORS, upload/path/SSRF, SQL/Cypher, job and cache isolation; add regression cases for confirmed gaps.
- [x] Atomic session rotation and expired/revoked-session local browser journey (#32 and current branch).
- [ ] Account recovery with verified identity and a safe delivery channel.
- [ ] Remaining replacement/reindex/delete formats, large document and simultaneous-user/worker tests.
- [ ] Semantic claim review, live Gemini reliability/latency/cost, generated-answer prompt-injection and abstention tests. Current branch measures a 14-document/40-question retrieval corpus, with one unanswerable false source and no graph recall lift.
- [ ] Worker metrics, aggregate operational metrics, alert delivery and troubleshooting validation. `OBSERVABILITY_GUIDE.md` now defines current signals and initial alert thresholds; no deployed monitoring is claimed.
- [ ] Concurrency, latency percentile, throughput and resource benchmarks with bottleneck analysis.
- [ ] Hosted container image gate (current branch; local image scan passed with zero fixable high/critical findings).
- [ ] TLS/private-network/secret/storage/limits deployment configuration validated in isolated staging; backup retention and production rollback. `OPERATIONS_RUNBOOK.md` covers the isolated local stack and explicitly marks production procedures unverified.
- [ ] Final browser responsive/accessibility/theme verification; full regression; all Phase 5 reports, architecture/backlog update, weighted scores and separate readiness verdicts.

No public deployment, paid infrastructure or Phase 6 work is authorized.

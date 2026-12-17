# Phase 5 closure ledger

Updated 16 December 2026 against `origin/main` at `9d7cea3` (merged PRs #3–42), the implementation, hosted Verify results, and the Phase 5 reports. This is a task ledger; passing CI does not establish release readiness.

## Verified and merged

- [x] Locked installs, isolated Compose startup/migrations, clean checkout, health checks, durable worker claims and recovery (#3–10).
- [x] HttpOnly database sessions, logout, rotation, expiry/revocation browser journey, Redis auth rate limits, invitation revocation, signed-in password change and account UI (#8–9, #20, #25, #32–33, #38–39).
- [x] Tenant/ACL regression coverage, bounded upload and DOCX validation, PDF/DOCX browser journeys, paginated documents/conversations and job list (#18–19, #25).
- [x] Structured request logs, correlation IDs, safe errors, readiness timeout, threat model and operational runbook (#14–15, #17, #21, #34–35, #37).
- [x] Exact-passage citation validation, 40-question synthetic retrieval evaluation, bounded Gemini retries/token telemetry (#26–28). Vector and graph-assisted recall were equal in that corpus.
- [x] Dependency advisory checks, static scan, full-history secret scan, fixable high/critical image gate, hardened API/worker containers (#11–13, #23–24, #29–31, #42). The frontend transitive `semver` advisory published on 15 December was patched in #42.
- [x] Cold backup and disposable restore with provenance comparison (#11); hosted backend/frontend/browser/secrets/image checks pass on #42.
- [x] Synthetic concurrent document reads and upload/indexing baselines (#40–41); stage profiling identified repeated embeddings as the large repeated-text bottleneck and exact-text reuse was verified (#42). Distinct-text 178.9 KB indexing still took 32.58 s on one local worker.
- [x] A bounded one-versus-two-worker comparison on four 28.3 KB distinct-text documents completed without failures; two-worker wall time was 21.55–25.34 s versus 27.44 s with one worker. The isolated stack was returned to one worker.

## Critical release blockers

- [ ] **Live answer quality:** run a bounded Gemini evaluation with synthetic authorized passages and a securely supplied key; score claim support, citations, conflict, abstention, injection, failures, latency, tokens and cost. No key is configured in the isolated API at this review, so live results cannot be claimed.
- [ ] **Production trust boundary:** an isolated HTTPS staging overlay now validates private data-service ports, persistent volumes, migrations, limits and one synthetic upload-to-index journey. Clean backend rebuilding was blocked by registry timeouts; protected secret injection, trusted TLS, staging backup/rollback and full deployment verification remain open. No public or real-data deployment is authorized.
- [ ] **Operational visibility:** protected API/model metrics, worker heartbeat, queue age/depth/failure signals and an optional private seven-day Prometheus collector now exist (#44 and current branch). Configure and verify alert delivery/ownership and remaining service-outage signals before production release.
- [ ] **Identity recovery:** provide a verified delivery channel for forgotten-password recovery, or keep self-service recovery unavailable and explicitly block real-user release. Signed-in password change is already implemented.
- [ ] **Security closeout:** rerun the threat matrix for tenant/IDOR/ACL/session/CSRF/CORS/file/job/cache/injection paths, resolve any confirmed critical/high defect, and record final scans and hosted CI results.

## Important reliability and closure work

- [ ] Verify replacement, reindex, deletion and permission changes during processing with synthetic data; test PostgreSQL, Redis, Qdrant, Neo4j and Gemini outage behavior.
- [ ] Determine safe limits for sustained arrivals, concurrent large distinct-text documents and PDF/DOCX workloads; record percentile latency and peak resources before claiming deployment capacity. The bounded two-worker comparison is not a capacity guarantee.
- [ ] Complete authenticated upload-to-answer browser journeys and final light/dark, desktop/tablet/mobile, keyboard and accessibility review.
- [ ] Consolidate final implementation, deployment, recovery, security, AI, performance and learning reports; update architecture and remediation backlog; recalculate weighted score and separate readiness verdicts.

## Non-blocking future enhancements

- [ ] Investigate graph retrieval improvements only if a later corpus shows a measurable benefit. The existing 40-question corpus showed no recall lift.
- [ ] Consider automatic session rotation, online/incremental backup, managed alert delivery and broader load testing after the bounded release gates are satisfied. These do not substitute for the critical controls above.

No paid infrastructure, public deployment, real organizational data, or Phase 6 work is authorized.

# Phase 5 known limitations

Updated 10 December 2026. This is a current blocker list, not a production-readiness verdict. See `OUTSTANDING_CHECKLIST.md` for the task ledger and the linked reports for measured evidence.

- **Real data and public deployment:** Not approved. The local stack uses loopback ports and synthetic data; TLS termination, private service networking, managed secrets, storage encryption, resource sizing, retention and deployment rollback are not validated in staging.
- **Account recovery:** Sessions persist, revoke and rotate; invitations can be revoked. A verified identity and secure delivery channel for forgotten-password recovery are absent. Browser login/rotation still returns a bearer string in JSON alongside its HttpOnly cookie.
- **AI quality:** The 40-question synthetic retrieval corpus calibrates retrieval, and exact citations are validated against passages sent to Gemini. Claim-level semantic support, live-model reliability, prompt-injection resistance, broad abstention accuracy and actual token cost remain unmeasured on the current isolated stack. Graph-assisted retrieval showed no recall gain in the measured corpus.
- **Operational monitoring:** Structured request logs, health/readiness endpoints and sanitized worker errors exist. Aggregate latency and error metrics, worker heartbeat, queue-depth export, dashboards and alert delivery do not. `/ready` checks PostgreSQL and Redis only.
- **Performance and failure recovery:** No representative concurrent-user/worker or large-file capacity benchmark, resource profile, or full PostgreSQL/Redis/Qdrant/Neo4j/Gemini outage matrix has been completed. Existing local single-user timings cannot establish production capacity.
- **Backup:** An isolated cold backup and disposable restore drill passed, but online backups, offsite encrypted retention, a scheduled restore exercise and production RPO/RTO are not established.
- **Security evidence:** Tenant and ACL regressions, an independent review, static scan, full-history secret scan, dependency checks and a fixable high/critical image scan gate exist. They do not prove the absence of authorization defects. The latest image scan still had medium and lower findings. No production penetration test is claimed.

Accordingly, local synthetic development remains the supported use. Isolated staging, public synthetic-demo release, production deployment and real organizational data each require separate final verification and authorization. Do not infer readiness from passing CI alone.

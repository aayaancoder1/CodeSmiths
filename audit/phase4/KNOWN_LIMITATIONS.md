# Known limitations and readiness

**Environment readiness:** isolated Docker, database migrations, API, worker, frontend, tests and browser journeys are operational. **Phase 4 readiness:** partial. **Production readiness:** no.

1. No test Gemini key was configured. Live generated answers, citation quality, model outages and adversarial prompt injection were not evaluated. Follow `LOCAL_SETUP.md` with a disposable test key to close this evidence gap.
2. Exact-quote citation validation is not semantic entailment. The heuristic vector cutoff and conservative graph extractor have only a tiny synthetic evaluation and no graph recall lift.
3. Connector sync is disabled; only file upload is operational. Manual invitation codes have no email delivery or recovery. Frontend session token is memory-only, so refresh requires sign-in.
4. Catalog and conversation indexes are bounded latest lists, not complete pagination. Multi-worker concurrency, large files and sustained load have not been measured. Browser ingestion covered TXT; PDF/DOCX end-to-end coverage is incomplete.
5. Phase 5 still owns production CI, dependency/security scanning, independent authorization and injection review, deployment TLS and secrets, observability, backups/restore, rate limits and disaster recovery. Do not deploy publicly with real organizational data.
6. Generated `dist`, cache, local `.env`, build output and transient synthetic screenshots are not release artifacts. The isolated root `.env` must never be committed.

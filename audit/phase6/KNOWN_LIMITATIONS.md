# Phase 6 known limitations

## Blocks for public exposure or real organizational data

- No approved hosting target, domain or publicly trusted certificate. The isolated Caddy certificate is issued by a local test CA.
- No target-specific protected secret store for all service credentials, host firewall and proxy-header validation, encrypted offsite backups, restore target/RPO/RTO, alert delivery or operational owner on a public host.
- Forgotten-password identity recovery remains disabled. Browser-facing auth still returns a bearer value in JSON alongside the HttpOnly session cookie; response minimization is unresolved for broader exposure.
- Security and AI evaluations are bounded synthetic checks. Exact source quotes do not guarantee semantic support for every generated statement; one Northstar answer and the earlier nine-question selected review cannot establish general reliability or injection resistance.

## Restricted synthetic demo limits

- The account-free tour shows illustrative content. To demonstrate real ingestion and answer generation, create a signed-in synthetic workspace and upload the Northstar dossier. Gemini must be configured separately for generated answers; search and graph work without it.
- The Northstar script creates new disposable workspaces on each run and does not delete staging records. Use isolated volumes or clean test lifecycle procedures before repeated long-term demos.
- The current graph extractor accepts only explicit supported relationship patterns. A graph edge's quote proves the source sentence existed, not that the relationship is globally current or causally complete. The 40-question Phase 5 retrieval corpus found no graph-assisted recall gain.
- One local Windows backend suite attempt failed with stopped loopback services; a rerun after starting them was interrupted during intermittent failures. Hosted CI passed all six jobs on Phase 6 PRs. The local path needs a stable Docker Desktop port-forwarding session if it is to be used as independent release evidence.
- Selected route/viewport/axe checks do not cover every screen-reader, focus, motion or error state. Phase 5 has additional authenticated browser and 320 px evidence.

## Optional later enterprise work

Verified email recovery, external connector authorization, managed multi-host data services, continuous/offsite recovery, distributed metrics, alert delivery, representative sustained load and broader AI evaluations can support a later commercial deployment. They are not prerequisites for a private synthetic portfolio demonstration and should not be represented as shipped capabilities.

See `audit/phase5/KNOWN_LIMITATIONS.md` for the Phase 5 baseline and `RELEASE_GUIDE.md` for target-specific gates. No public deployment or real-data use is authorized by Phase 6.

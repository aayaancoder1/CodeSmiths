# Phase 5 known limitations

Updated 20 December 2026 after PR #53 and the patched runtime verification.

The frontend runtime image blocker is resolved for **fresh builds**: the patched Caddy image and freshly built backend image passed mandatory hosted fixable-high gates. An older cached local backend image failed a later scan on Debian `login`/`passwd`; a no-cache rebuild installed the security update, passed the local gate and replaced the staging API/worker images. Image scans must be repeated for each release because advisories and package repositories change.

## Public-release blockers
- A public endpoint has no approved hosting provider, domain, publicly trusted certificate, or externally managed secret store. The local CA is trusted only inside the isolated test environment.
- There is no verified forgotten-password delivery/identity recovery flow. It remains disabled. Browser authentication still exposes the bearer value in JSON alongside the HttpOnly cookie, so browser-facing response minimization remains open before broader exposure.

## Restricted-deployment limits

- Gemini answer quality was manually reviewed on only nine selected synthetic questions; seven real model calls do not establish general grounding, injection resistance, rate-limit reliability or cost. Exact citation validation does not prove semantic entailment. Graph-assisted retrieval did not improve recall on the 40-question corpus.
- The local staging backup was cold and restored to an unpublished project. Offsite encrypted retention, scheduled restore tests, production RPO/RTO and alert delivery are absent. Process-local metrics reset on API restart; alert ownership is unset.
- The five-service outage matrix used short, single-service interruptions. In-flight job recovery, sustained multi-service failure, provider failure and full production capacity are unmeasured. One 178.9 KB distinct-text document took 32.58 seconds on one local worker.
- The authenticated browser journey and selected axe checks cover tested paths and viewport sizes, not all assistive technologies or every route.

## Optional commercial enhancements

Verified email recovery, managed integrations, online incremental backup, distributed metrics, automatic session rotation and broader representative load/AI evaluations may be valuable for an enterprise release. Unsupported integrations and recovery remain disabled; no synthetic substitute is presented as a live service.

The supported use is local development and an access-controlled synthetic demonstration inside the isolated staging environment. A hosted public demonstration still needs an approved target, public TLS, protected secrets and target-specific verification. Real organizational data are not ready.

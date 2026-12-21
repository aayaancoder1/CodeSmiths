# Phase 6 verification record

## Product and synthetic demonstration

The isolated HTTPS staging frontend was rebuilt from pinned runtime inputs. `visual-review.mjs` captured 20 screens at selected 1440, 768 and 390 px layouts, including six dark-theme states and one reduced-motion state. It asserted the resolved theme, found zero horizontal-overflow screens and zero axe violations on the selected states. A 390 px dark entry image was inspected directly. These checks are route/state samples, not a full assistive-technology audit. Existing Phase 5 browser tests cover 320 px and the authenticated upload-to-answer journey.

`demo/northstar/verify-staging.mjs` ran twice through the locally trusted HTTPS staging proxy. Each run uploaded four fictional TXT files, observed four completed indexing jobs, returned source search results and found zero search hits and graph edges in a separate workspace. The second run's owner graph contained five nodes and six edges for a Meridian Ledger query. One optional live Gemini question returned the documented 09:42–10:18 UTC incident window and 10:11 UTC rollback; the first citation opened an exact source quote. This is one demonstrated answer, not a broader quality score. The earlier selected nine-question Phase 5 evaluation remains the bounded claim-level evidence.

## Build, test and gates

Local Phase 6 commands: `npm run lint` passed; `npm run build` passed with 1,486 modules; staging Compose `config --quiet` passed. Markdown links in the README and Phase 6 guides resolved, and all code/report paths quoted in the ten architecture/learning files existed. The Phase 6 browser script and dataset were run against an isolated staging stack with a trusted local test CA, not a public certificate.

The first local Windows `pytest backend/tests audit/phase4/tests` attempt reported **146 passed, 18 failed** because the separate loopback PostgreSQL, Redis, Qdrant and Neo4j test services were stopped; the failures were connection refusals and an unavailable account-creation response. Those services were started. A rerun progressed but showed intermittent failures and stalled on the Windows loopback path; it was interrupted rather than claimed as a local pass. This environment limitation is distinct from hosted CI. Hosted PR #55 (demo/visual), #56 (architecture/learning) and #57 (README/release story) each completed all six Verify jobs successfully: backend, frontend, browser, secrets, backend-image and staging-config (the last includes the frontend runtime image scan). The backend test command in CI is the same suite. The latest backend test count recorded before Phase 6 was 164 on PR #53; no backend source or tests changed in Phase 6. Do not infer a new numeric count from a job status alone.

The hosted image gates used fresh builds and the established fixable-high policy. Phase 6 did not change images, dependencies or proxy configuration. The complete Phase 5 security, outage, backup/rollback, PDF/DOCX and AI evaluation results remain in `audit/phase5/`. Expensive evaluations were not repeated because this phase changed presentation and documentation only.

## Evidence limits

There is no Phase 6 hosted public-target browser run, offsite restore, sustained load test or broad AI correctness study. The local CA is trusted only in the isolated test environment. The initial local pytest failure and interrupted rerun remain recorded rather than hidden by the successful hosted jobs.

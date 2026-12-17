# Phase 5 release-candidate verification

Updated 17 December 2026. The hosted Verify workflow on merged PRs #50 and #51 passed all six jobs: secrets, backend image, staging configuration, frontend, browser, and backend. The backend job ran **164 tests**. These jobs include Python dependency and static scans, npm audit, ESLint, production Vite build, Playwright smoke and a fixable-high backend image scan. `npm run lint` and `npm run build` also passed locally on the closure branch.

The authenticated HTTPS staging browser journey verified upload → indexing → actual Gemini answer → exact citation inspection → persistent conversation history → graph → logout. It checked light and dark themes at 1440, 768, 390 and 320 px; axe reported zero violations on the tested desktop answer and mobile inspector states. See `FRONTEND_VERIFICATION.md` for screenshots and scope.

The bounded live evaluation used nine HTTP requests and seven Gemini calls. It is reported with question-level evidence and token/latency measurements in `AI_EVALUATION_REPORT.md`. The controlled five-service outage matrix, cold restoration and rollback are in `STAGING_OUTAGE_MATRIX.md`.

**Additional scan after PR #51:** the actual frontend runtime image was exported and scanned with pinned Grype using `--fail-on high --only-fixed`. It **failed** on fixable high findings in the pinned Caddy/Alpine runtime, including Go standard library and `golang.org/x/net` advisories. The six hosted checks do not currently scan the frontend image. This is an open release gate, not a passing result. Rebuild with a patched Caddy binary/base, scan the final image, then add a blocking frontend-image scan to CI before a hosted release.

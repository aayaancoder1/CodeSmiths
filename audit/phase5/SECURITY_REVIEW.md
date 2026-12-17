# Phase 5 independent security review

## Closure update, 17 December 2026

This section supersedes older status statements below. Merged PRs #3–51 now include session rotation, signed-in password change, invitation revocation, protected metrics, a backend runtime image gate, and 164 passing hosted backend tests. The selected authenticated HTTPS browser journey included a cross-workspace abstention probe in the bounded Gemini evaluation. The five-service staging outage matrix returned sanitized failures and recovered. These are selected regressions, not a penetration test or a proof of tenant isolation for every state transition.

The final frontend runtime image was separately scanned with the pinned Grype scanner and **failed** the fixable-high gate on Caddy/Go/Alpine packages. Hosted CI does not yet scan that image. This supersedes any implication that both runtime images passed. A patched final image and blocking CI scan are prerequisites for a public release. The browser-facing bearer token in authentication JSON and absence of verified forgotten-password recovery remain unresolved. Secret scanning reported no leaks in the tested repository history; the live Gemini key remains in an ignored local secret file and was not printed or committed.

Updated 8 December 2026. This review covers the active application and isolated synthetic tests. It is not a penetration test or a certification. The independent code review found no confirmed critical cross-workspace read in active routes; untested combinations remain.

| Attack surface | Evidence checked | Result and remaining risk |
|---|---|---|
| Tenant and IDOR boundaries | `test_document_acl_isolation.py`, `test_conversation_persistence.py`, `test_job_acl.py`, `test_graph_acl.py`, `test_evidence_acl.py`; repository filters use the validated session tenant. | Selected cross-tenant/document paths reject access. Concurrent permission change during generation is not yet tested. |
| ACL revocation | `membership_http_smoke.py`, graph/vector ACL tests; active retrieval rechecks PostgreSQL access and document version. | Selected reads cease after revocation. In-flight model calls and derived-index outage combinations remain unverified. |
| Session, CSRF and CORS | `test_auth_identity.py`, `test_cookie_auth.py`, `test_config_security.py`; DB-backed session, HttpOnly Strict cookie, write Origin check and configured CORS. | Expiry/revocation covered in selected tests. Rotation and recovery remain absent. Browser auth endpoints still return a bearer token in JSON, increasing exposure to compromised page JavaScript. |
| Invitation lifecycle | `test_invitation_lifecycle.py` with isolated Postgres; one-use, 24-hour, owner-only listing/revocation, replacement invalidation and expiry. | Selected cases pass. No automatic email delivery; the owner must share the one-time code privately. Concurrent reissue races need further review. |
| File and path handling | `test_upload_docx.py`, `test_file_storage.py`, `auth_http_smoke.py`, synthetic PDF/DOCX HTTP smoke; generated storage names and 10 MB uploads. | Malformed paths and DOCX expansion are checked. Parser CPU, symlinked storage roots and aggregate quotas are not fully bounded. |
| Job and cache isolation | `test_job_acl.py`, `test_job_queue.py`; Redis login keys use keyed digests; background jobs carry tenant/document IDs. | Job list now bounds offsets and page size. Sparse pages after ACL filtering and concurrent job/permission changes remain. |
| SQL/Cypher and SSRF | SQLAlchemy-bound active queries, parameterized graph provenance; unsupported network connectors return 503. | No demonstrated injection or active SSRF route. A dedicated adversarial input corpus and static scan remain open. |
| XSS and information disclosure | Synthetic script-bearing document uploaded and opened with Playwright at 390 px; markup stayed literal and no handler ran. API response/log redaction tests cover selected failures. | One preview path passed. Other rendered source/answer surfaces and third-party outgoing-client logs need review. |
| Supply chain and containers | Locked npm/Python advisory gates; read-only API/worker roots and dropped capabilities verified locally. | Secret, static application and image scans are still missing. Containers still run as root. |

The full backend suite passed **150 tests** locally after the invitation migration. Frontend lint and build passed. The invitation browser journey passed at 1440 px light and 390 px dark; one synthetic script-bearing preview did not execute. These results do not establish production security or release readiness.

## Static scan gate

Pinned Bandit 1.9.4 scanned `backend/app` at medium severity or higher. Its only finding was B310 on the fixed HTTPS Gemini URL, where the URL is built from an in-code model identifier and cannot be changed by document or user input. That call has a narrowly scoped, explained B310 suppression. The same scan now passes locally and runs in hosted backend verification. This scan does not cover secrets, container images, dependency advisories or semantic authorization defects.

The official Gitleaks 8.30.1 image, pinned by digest in CI, scanned 248 commits and about 68.72 MB of local repository history on 8 December 2026 with redacted output and reported no leaks. The new hosted gate checks full fetched history on each PR and main push. Pattern scanning can miss secrets and does not prove that historical credentials never existed; no live credential validation was attempted.

## Built-image vulnerability scan

On 10 December 2026, Grype 0.122.1 scanned a socket-free export of the actual backend runtime image. The original Python 3.12.12 image failed the fixable high-severity gate. Python 3.12.13 plus patched `uv` still had 9 critical and 37 high findings; Python 3.12.16 reduced these to 7 high Debian package findings. Pinning the 3.12.16 image digest, updating `uv` from 0.12.21 to 0.13.4, and applying available Debian security updates during the build produced **0 fixable high or critical findings**. The final scan still reports 19 medium, 9 low and 2 negligible findings with `--only-fixed`; those remain for review. The rebuilt image imported the API on Python 3.12.16.

CI now builds the same Dockerfile, exports the image and scans it without mounting the host Docker socket. It fails on fixable high or critical findings. The OS package refresh means the final image depends on the Debian repository state at build time despite the pinned base digest; the CI scan is the compensating gate. Scanner databases and vulnerabilities change, so this is a dated result, not a permanent assurance. No runtime image was published.

## Session rotation

An authenticated `POST /auth/rotate` now serializes rotation with a row lock, revokes the old database session and issues a replacement in one transaction. The replacement cookie retains HttpOnly, Secure-in-production and SameSite Strict settings. An isolated integration test verified the old bearer token fails, the replacement token works, logout revokes it, and two simultaneous rotations yield exactly one successor. The complete backend and integration suite passed 157 tests locally. Rotation is currently caller-initiated; automatic rotation and self-service account recovery remain open. The existing token response still exposes the bearer string to page JavaScript on login and rotation, so browser-facing response minimization remains a security improvement to evaluate.

Authenticated `POST /auth/change-password` now verifies the current password under a separate Redis attempt limit, hashes the replacement and revokes all of that user's sessions in the same transaction. The cookie is cleared. An isolated test confirmed a wrong current password leaves sessions valid, while a valid change invalidates two sessions and makes the old password unusable. The full backend and integration suite passed 159 tests locally. The account screen now exposes this supported flow and keeps the user signed in after an incorrect current password. This is credential change for a signed-in user, **not** forgotten-password recovery; no identity-verified recovery channel is present.

# Phase 5 independent security review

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

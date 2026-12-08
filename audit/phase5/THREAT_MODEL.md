# Phase 5 threat model

Updated 7 December 2026. This is a code and isolated-test assessment, not a penetration test or a production security certification. Only synthetic data is authorized for validation.

## Assets and actors

Protected assets are workspace membership, password hashes, signed browser sessions, invitation codes, uploaded originals, parsed chunks, document ACLs, conversation history, vector points, graph relationships, audit records, infrastructure credentials, and the Gemini test key. Actors include an unauthenticated visitor, an authenticated member, a workspace owner, an operator, the indexing worker, and external services. Treat uploaded text, HTTP headers, model output, and all external service responses as untrusted.

## Trust boundaries

| Boundary | Enforced behavior and evidence | Remaining risk |
|---|---|---|
| Browser to API | `app.dependencies.auth` validates a signed token against a live database session, active user and tenant. Cookie writes require the configured Origin; `test_cookie_auth.py` covers this. `RequestContextMiddleware` does not trust `X-Tenant-ID`, and now bounds the caller's request ID. | Production CORS/origin, TLS, and proxy forwarding have not been validated. Tokens are still returned in login JSON as well as an HttpOnly cookie. |
| Member to workspace/document | Repository queries, permission engine, and document/conversation routes check tenant and ACL. Phase 4 two-tenant, graph, vector, job, and conversation tests cover selected paths. | A full independent IDOR and privilege escalation matrix, concurrent permission change tests, and broader fuzzing are still required. |
| Upload to storage/parser/worker | Upload filename, MIME, size and PDF signature checks precede generated tenant-scoped storage paths. PDF and DOCX end-to-end isolated checks passed in PR #18. Durable jobs carry tenant and version; workers use leases and reject stale completions. | Malformed PDF/DOCX, parser resource exhaustion, large corpus quotas, and concurrent upload limits need evaluation. |
| Database to Qdrant/Neo4j | Retrieval rechecks authorized active document versions; graph relationships carry passage provenance. Phase 4 tests cover tenant filters, stale versions and source revocation. | Failure and concurrency combinations across stores are not comprehensively tested. Derived indexes may lag the database during outages. |
| Retrieved documents to Gemini | The model receives selected authorized excerpts. Output citations must quote the selected passage; no-evidence paths abstain. | Exact quote matching does not prove semantic entailment. Document instructions can attempt prompt injection. Broader labeled adversarial and live-model tests remain mandatory. |
| API/worker to logs and audit store | PRs #14–15 remove raw exception details from public responses and active logs; audit stdout omits arbitrary details. | Log redaction is not a complete content-flow proof. Audit database retention, access and encryption are undefined. |
| Local stack to public network | Isolated Compose data services bind loopback; production deployment is not configured. Cold backup/restore was verified with synthetic data. | No tested TLS reverse proxy, private production network, managed secrets, encrypted offsite backup, monitoring or rollback. |

## Priority attack scenarios

1. **Cross-workspace or document read/write (critical):** guess IDs, submit forged tenant headers, use stale ACLs, or query vector/graph data after revocation. Mitigation is live identity and ACL checks at every access. Extend adversarial tests to replacement, deletion and in-flight jobs before any release.
2. **Session and invitation misuse (high):** steal or replay a browser token, brute-force login, exhaust registration, or reuse an invitation. DB-backed session revocation/expiry, strict cookies and Redis attempt limits exist. Invitation replacement, explicit revocation, expiry and one-use acceptance are covered in isolated tests. Session rotation, account recovery and broader browser lifecycle testing remain open. Client address limits require a trusted proxy configuration in production.
3. **Untrusted file or path abuse (high):** use malformed or oversized uploads to exhaust parser/worker resources or reach another tenant's files. Generated storage names and a 10 MB limit help; parser time and memory bounds, quotas and end-to-end PDF/DOCX tests remain open.
4. **Prompt injection or unsupported claim (high):** place instructions or false context in an authorized document and obtain a persuasive answer with an exact but semantically irrelevant quote. The current exact-quote gate and abstention reduce some cases. Claim-level semantic evaluation and varied synthetic attacks remain open.
5. **Credential or content disclosure (high):** trigger library errors that include URLs, passwords or document text in HTTP responses, logs or audit payloads. PR #14 sanitizes selected responses; PR #15 sanitizes active logging paths. Review all remaining sinks and scan Git history before release.
6. **Dependency or build compromise (high):** introduce vulnerable packages, malicious dependency scripts or exposed CI secrets. Locked installs, npm/pip advisory gates and least-privilege CI exist. Secret, container image and static security scans are still missing.
7. **Service outage and inconsistent indexes (medium/high):** lose Redis, database, Qdrant, Neo4j or Gemini during a write or answer. Durable jobs and some safe 503 responses exist; systematic failover, retry budget and recovery tests remain open.

## Attack-surface review matrix

| Surface | Current observation | Required follow-up |
|---|---|---|
| Authentication, CSRF and CORS | `session_token` requires the configured Origin for cookie-authenticated writes; bearer and cookie paths have unit tests. CORS is currently fixed to local development origins in `app.main`. | Verify browser behavior behind TLS/reverse proxy, preflight policy, token replay, login/registration/invitation abuse, expiry and session rotation. |
| SQL and Cypher inputs | Active repository queries use SQLAlchemy expressions; `app.graph.provenance` uses Cypher parameters for tenant, entity and query values. | Add malicious input cases and review every dynamic query path, including inactive legacy helpers, before release. |
| XSS and content rendering | Backend returns untrusted document excerpts and model text to the frontend. | Inspect rendered citation/preview paths with script-bearing synthetic documents and browser tests; do not rely on React escaping where HTML is injected. |
| SSRF and connectors | External connector sync returns 503 and only file upload is advertised. | Keep connectors disabled until URL, credential and network egress controls are designed and tested. |
| File and path handling | `read_valid_upload` bounds size, extension and filename; `store_original` generates paths inside tenant folders. | Test symlink/path replacement, malformed parser input, PDF/DOCX resource use, and storage quotas. |
| Cache and job isolation | Redis login keys are HMAC scoped to IP and email; jobs carry tenant/document IDs and lease attempts. | Test cross-tenant job claiming, duplicate delivery, failed retry and cache key review under concurrency. |
| Information disclosure | PRs #14–15 redact selected API responses and operational logs. | Scan all public error paths, audit DB data, Git history, image layers and browser bundles for secrets or private content. |

## Release rule

No public deployment or real organizational data until critical authorization defects are absent in tested paths, secrets and logs are reviewed, production network/storage/backup controls are validated, and the broader adversarial and operational gates are recorded. Passing existing tests alone does not establish these conditions.

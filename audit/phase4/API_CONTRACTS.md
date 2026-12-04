# Phase 4 API contracts

The running FastAPI `/openapi.json` is the authoritative field-level schema. All workspace routes require a bearer session unless stated otherwise; workspace identity is resolved from the session, never a caller-supplied tenant header. Errors are real HTTP failures, not success-shaped placeholders.

| Area | Routes | Contract notes |
| --- | --- | --- |
| Health | `GET /health`, `/ready` | Liveness and dependency readiness |
| Account | `POST /auth/register`, `/auth/login`, `/auth/logout`; `GET /auth/me` | Register creates owner/workspace; logout revokes session |
| Membership | `POST /auth/invitations`, `/auth/accept-invitation`; `GET /auth/members` | Owner invites; one-use email-bound acceptance; member list scoped |
| Documents | `POST /documents/upload`; `GET /documents`; `GET /documents/{id}/preview`, `/versions`; `POST /documents/{id}/versions`; `DELETE /documents/{id}` | Upload/replace returns a pending job; access checked; delete hides immediately |
| Jobs | `GET /jobs`, `/jobs/{id}`; `POST /jobs/{id}/retry` | Status is scoped; retry only failed current index |
| Permissions | `/permissions` routes | Owner-controlled document grants/revocations; member reads scoped |
| Knowledge | `POST /api/search`, `/api/ask`; `GET /api/graph`, `/api/stats` | Evidence passages/graph filtered by ACL; Ask abstains or fails honestly when model unavailable |
| Inquiries | `/api/conversations` and `/{id}/messages` | Saved owner-private history and answer telemetry |
| Audit | `GET /audit` | Owner only |
| Connectors | `GET /connectors`; sync `POST` | File upload advertised; sync returns unavailable |

Consult route schemas under `backend/app/api/` for exact request/response fields. The frontend API client is exercised by live browser tests. No backward-incompatible public API stability promise is made for this phase.

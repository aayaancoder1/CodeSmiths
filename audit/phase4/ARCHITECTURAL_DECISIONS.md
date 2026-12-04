# Architectural decisions

| Decision | Reason | Limit |
| --- | --- | --- |
| PostgreSQL job leases | Survive API/worker restarts and permit bounded retry/recovery | No production multi-worker stress test |
| Local FastEmbed in worker | Index without an external AI key | Model download/cache and CPU cost need deployment planning |
| Explicit document replacement | Preserve version history and avoid ambiguous same-title overwrite | Concurrent replacement stress not measured |
| ACL checks before retrieval and graph disclosure | Keep source exposure tied to authenticated principals | Full formal permission audit remains Phase 5 |
| One-use hashed invitations | Avoid persisting plaintext join codes | Manual code sharing; no email delivery/recovery |
| Memory-only browser token | Avoid persistent browser credential storage | Refresh requires sign-in |
| Optional API-only Gemini key | Local stack starts without secrets; worker does not need key | Live answer quality unverified |
| Disable connector sync | Existing path accepted caller-supplied connector configuration without safe custody | File upload is the only operational integration |
| Conservative graph predicates | Avoid inventing relationships | Low recall; no measured lift over vector retrieval |

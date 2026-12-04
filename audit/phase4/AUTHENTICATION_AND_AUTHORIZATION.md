# Authentication and authorization

Registration creates an owner and workspace. Password login issues a revocable bearer session; logout revokes it. The browser holds the token in memory. Invitations are owner-created, one-use, hashed at rest, email-bound and expire. Joining creates member access, not owner access. Case-insensitive email uniqueness prevents duplicate accounts.

Workspace identity comes from the validated token and database membership; request-supplied tenant headers do not authorize access. Document read/write permissions are checked on listing, preview, versioning, deletion, search, graph, jobs and member controls. Owners manage invitations, membership, ACLs and audit events. A member's document grant can be revoked; the browser journey verified disappearance of the document and loss of write actions. Cross-workspace reads return denial or indistinguishable not-found responses as appropriate.

Security regression evidence is in `SECURITY_TEST_RESULTS.md`. A verified local result does not establish production security; secrets, TLS, rate limiting, deployment controls and independent review remain outstanding.

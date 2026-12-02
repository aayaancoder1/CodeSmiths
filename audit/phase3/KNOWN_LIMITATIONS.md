# Known limitations and next-phase dependencies

## Phase 4: backend and security

- Authentication and authorization are not implemented for production use. The entry is a clearly labeled demo, not sign-in. Workspace identity and membership cannot be safely persisted yet.
- Ask, graph, vector, and document paths need tenant and document-level isolation. The existing graph endpoint is globally scoped, so the frontend does not call it.
- Document upload, ingestion, indexing, retries, version history, and reliable catalog listing need a durable, access-controlled backend contract. The document screen uses an explicitly synthetic sample library.
- Ask responses currently provide source IDs without inspectable passages or verified claim spans. Evidence inspection therefore states those limits and cannot claim grounding.
- Persistent conversations, onboarding provisioning, activity history, execution telemetry, integrations, permissions and admin controls need truthful APIs before full product workflows can be exposed.

## Phase 5: infrastructure and release

- Reproducible isolated integration stack, CI, deployment security, secrets, telemetry, backups, and adversarial tenant/prompt-injection tests are outstanding.
- Do not deploy this application publicly with real organizational data while the security defects remain.

## Frontend follow-up

- Only mounted routes received the full design pass. Unmounted legacy components and pages remain in the repository and should be reconciled after backend route and product decisions.
- Manual screen-reader and physical-device review are still needed. Browser tests used emulation.
- A comprehensive real-data onboarding flow and secure account creation were intentionally not fabricated. They remain product work after the identity and workspace contracts exist.

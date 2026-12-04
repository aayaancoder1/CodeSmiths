# Screen specifications and state coverage

These specifications are intended for implementation review. “Available now” means the route or static UI exists; it does not mean the underlying workflow works end to end. See `PRODUCT_STRATEGY.md` for status boundaries.

| Screen | Current / dependency | Main content and primary action | Critical states and access |
|---|---|---|---|
| Sign in | Mock route now; real auth later | Brand, purpose, labeled credentials or approved SSO, Sign in | Loading, invalid credentials, provider outage, no membership; no claim of secure sign-in in prototype |
| Workspace selection/create | Proposed; backend membership required | Accessible workspaces, last activity, Create only for eligible role | No workspaces, list failure, invitation revoked, creation error |
| Overview | Dashboard route now, data mixed real/mock | Workspace name, source availability, recent questions/documents and one Ask action | Loading, empty, partial metrics, offline, permission-filtered records; no “active” banner without health proof |
| Ask | Chat route now; query path unverified | Question composer, answer/evidence split, expandable technical trace | Pending, no evidence, supported answer, retrieval-only partial result, generation failure, denied source |
| Evidence detail | Proposed; citation backend remediation | Exact passage, document title/version, link to full document and relation context | Missing passage, revoked access, stale version, unsupported citation warning |
| Documents | Existing backend route, no mounted UI | ACL-filtered list, status, Add document | Empty, parsing/indexing, partial failed job, search unavailable, denied |
| Add document | Backend upload defective | File choice, access scope, submit and job progress | Validation, uploading, received, parsed, indexed, retryable/nonretryable failure, denied |
| Document detail | Unmounted page file exists | Text/metadata, version, ACL and source history | Loading, unsupported file, missing original binary, removed version, denied |
| Connections | Mounted graph route; API unsafe | Scoped graph and equivalent list, entity inspector | Empty, graph unavailable, partial links, permission-denied without counts/properties |
| Activity | Proposed, audit durability unresolved | Authorized event timeline with actor/action/result | Empty, delayed event, partial event detail, denied |
| Settings: people/access | Backend ACL exists but unsafe | Members/roles, document access preview | Save pending, conflict, revoked membership, denied; admin only |
| Settings: integrations | Connectors are mocked | Honest per-source status, connect/sync controls only when implemented | Not connected, auth pending, syncing, partial sync, failed, unavailable, denied |
| Technical trace / agent run | Proposed later; existing planner/tools mostly mock | Retrieved passage/graph steps with timings only if recorded | Trace absent, incomplete, redacted, failed; agent execution not advertised as live |

## Common interaction rules

At 1440 and 1280 px, question and evidence may share a split view. At 768 px and below, evidence opens as a full-width panel with a clear Back control. At 390 and 320 px, each screen uses one content column, no persistent side rail, readable headings, a 44 px preferred touch target, and no hidden essential action. Tables have row-card alternatives or explicit horizontal scrolling. The navigation drawer, dialogs, evidence panel and menus restore focus to the trigger. Escape closes transient layers; keyboard actions do not wait through decorative animation. Honor `prefers-reduced-motion`; never rely on color alone for status. Validate WCAG 2.2 AA with browser, keyboard and assistive-technology checks during implementation.

## Content trust rules

Every status label has a producing system and timestamp. “Received” means upload accepted; “Available to ask” requires index confirmation. Citations require passage identifiers and supporting spans. A graph relation requires provenance and tenant/ACL checks. A connector requires real handshake and sync result. A simulated prototype uses a persistent “Synthetic prototype data” label and cannot be mistaken for a live environment. Internal model and database names are optional diagnostic metadata, not the main navigation or promise.

# User journeys and state contracts

All journeys below are design specifications, not claims that current services work. Prototypes use synthetic incident data and label every outcome as simulated. An answer, source, job, permission or connection is shown as real only when a future API verifies it.

## 1. First visit and workspace entry

An invited investigator signs in, sees only workspaces to which they belong, chooses one, and lands on an overview that explains the next task. The current login accepts a demo email with any password and cannot serve this journey. Future identity and membership are prerequisites. A clearly labeled “Explore synthetic prototype” path may bypass production sign-in in the prototype only.

| State | Visible behavior |
|---|---|
| Default | Sign-in form with a single clear method and recovery link if supported |
| Loading | Submit disabled, progress text; no false success toast |
| Empty | No workspace: explain invitation or create action based on policy |
| Success | Workspace chosen; last-used workspace remembered only with consent/policy |
| Error | Specific retry guidance without exposing internal details |
| Partial failure | Identity succeeds, workspace list fails: preserve session and retry list |
| Unavailable | Identity provider unavailable: show status and safe retry |
| Permission denied | Workspace invitation revoked: explain access and contact route |

Workspace creation belongs to an admin or owner path, conditional on product policy. It requests name and optional description, shows the resulting empty state, and does not silently create sources or invite members.

## 2. Ask and inspect evidence

The investigator enters “What caused the payment outage?” in the selected workspace. A scoped search returns an answer only after evidence is available. Each cited claim links to an exact passage, document version and source metadata. If evidence is insufficient, the answer says so and offers related documents or a narrower question. A “How this answer was found” disclosure can show retrieval and graph steps to technical reviewers. The present ask API is not yet grounded in chunk text, and its citations are heuristic, so the prototype must not imply production verification.

| State | Visible behavior |
|---|---|
| Default | Question composer, recent permitted questions, workspace context |
| Loading | Query retained; step text names retrieval/generation only if API reports them |
| Empty | No indexed sources: link to Documents, no suggested fabricated answer |
| Success | Answer, citation markers, evidence list, source-open action |
| Error | Preserve draft/query; retry; no disappearing user message |
| Partial failure | Retrieval works but generation fails: show source results without synthesis |
| Unavailable | AI service offline: explain that documents may still be browsed |
| Permission denied | No result content or metadata leaks; explain access boundary |

Conversation history is saved only after a real persistence contract exists. “New conversation” must create a new local draft state even before backend persistence is available; avoid a dead button.

## 3. Add and manage documents

The knowledge owner opens Documents, chooses a file, checks scope and access, submits, then follows a job from received → parsing → indexing → available. The current parser and ingestion service exist but the upload path has defects and indexing delivery is disconnected. The design separates “received” from “searchable.” Versions and permission changes are visible on document detail.

| State | Visible behavior |
|---|---|
| Default | Authorized document list with search/filter and Add action |
| Loading | Skeleton rows with announced status |
| Empty | Plain-language first source action; no fake indexed files |
| Success | Document version and exact processing stage; “Available to ask” only after index confirmation |
| Error | Upload never accepted: keep file selection and show retry |
| Partial failure | Parsed but indexing failed: document remains visible as not searchable; retry job |
| Unavailable | Processor offline: offer browse/download if supported, defer upload |
| Permission denied | Hide Add where appropriate; direct route shows access explanation |

No original-binary download is promised because current ingestion does not persist binary bytes. Duplicate title/version behavior requires backend policy before UI labels are finalized.

## 4. Explore connections and activity

The investigator opens a related entity from an answer and sees a scoped graph plus an equivalent accessible list. Selecting a relation shows its provenance and authorized source documents. If graph support is unavailable, the page does not render fake nodes. Activity records queries/uploads only where audit persistence is proven. Agent runs remain a conditional future workflow; static planner/tool mocks do not justify a production “agent activity” screen.

| State | Connections and activity response |
|---|---|
| Default | Scoped graph/list or event timeline with filters |
| Loading | Progress and cancel/return path |
| Empty | No relationships/events; explain scope and possible next action |
| Success | Selection reveals provenance and accessible document links |
| Error | Retain selection/filter, retry service |
| Partial failure | Graph fails but document evidence remains usable; activity event missing details marked incomplete |
| Unavailable | Graph/agent feature marked unavailable, never simulated as live |
| Permission denied | No topology, property, count or title exposure |

## 5. Administer access and integrations

An admin reviews people and document access, previews who can see a document, changes a role with confirmation, and checks an audit event. A connector is listed as “Not connected” until an actual handshake/sync succeeds. Existing Drive/Notion/Slack/Jira adapters are mock implementations. Error and partial-sync states name affected items and recovery steps without claiming completion. Non-admins see no controls and a direct access-denied state. These workflows depend on Phase 4 authorization and connector reliability; they are designs only in Phase 2.

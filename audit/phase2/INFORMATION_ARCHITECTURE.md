# Information architecture — proposed

## Current and proposed structure

Current mounted routes are `/login`, `/dashboard`, `/chat`, `/knowledge-graph`, and `/how-it-works` (`src/routes/AppRoutes.jsx`). Other page files are unmounted. Direct navigation to protected-looking routes currently succeeds without a session. The design proposal below is contingent on real identity and workspace scoping; it is not a description of the current router.

```mermaid
flowchart TD
  Entry[Sign in / explicit demo] --> Select[Workspace selection]
  Select --> Home[Workspace overview]
  Home --> Ask[Ask]
  Home --> Docs[Documents]
  Home --> Graph[Connections]
  Ask --> Evidence[Evidence / source detail]
  Evidence --> Doc[Document detail]
  Docs --> Upload[Add documents]
  Docs --> Doc
  Home --> Activity[Activity]
  Home --> Settings[Settings]
  Settings --> Members[People and access]
  Settings --> Integrations[Integrations]
  Ask -. optional technical panel .-> Trace[Retrieval trace]
```

Desktop primary navigation: Overview, Ask, Documents, Connections. Activity and Settings sit in a separate utility group. The workspace switcher and identity menu occupy the header. On mobile, a compact header exposes the workspace and a labeled Menu button; opening it reveals the same links in a modal drawer with focus containment. No permanent 256 px rail at 390 or 320 px. Navigation names are task terms, not component names. The graph remains discoverable, but answers lead with evidence.

## URL and object model for Phase 3 planning

| Proposed route | Object / scope | Entry path | Guard |
|---|---|---|---|
| `/sign-in` | Identity | Public | Real auth only; a labeled prototype/demo route remains separate |
| `/workspaces` | Accessible workspaces | After sign-in | Membership |
| `/w/:workspace/overview` | Workspace | Selection, header switcher | Tenant membership |
| `/w/:workspace/ask` | Conversation | Primary nav | Query permission |
| `/w/:workspace/ask/:conversation` | Conversation history | Ask history | Conversation access |
| `/w/:workspace/documents` | Document collection | Primary nav | ACL-filtered list |
| `/w/:workspace/documents/:id` | Version and passage | Source link, list | Read ACL |
| `/w/:workspace/documents/add` | Ingestion job | Documents | Upload permission |
| `/w/:workspace/connections` | Scoped graph and list | Primary nav, answer | Graph read ACL |
| `/w/:workspace/activity` | User/workspace activity | Utility nav | Role-filtered |
| `/w/:workspace/settings` | Members, access, integrations | Utility nav | Admin role |

These paths are proposals; no current API should be assumed to support them. Route guards in the frontend are usability aids. The backend must independently enforce identity, tenant and ACL for every object and relation.

## Cross-links and labels

An answer source opens a passage in Document detail; a document's related entities open Connections with a scoped selection; a failed upload links to its job log and recovery action. A graph node can link back to authorized documents, never expose every property by default. A technical reviewer can expand “How this answer was found” within an answer; it is not a separate dashboard of vanity metrics.

## Navigation behavior by width

At 1440 and 1280 px: 224–240 px rail, resizable content, optional evidence panel. At 768 px: compact navigation drawer triggered from header, one primary content column, evidence opened as full-width panel. At 390 and 320 px: single column and bottom-safe controls; navigation drawer fully replaces the rail; long labels wrap; data tables become labeled records or horizontal scroll regions with visible affordance. No page-wide clipping or hidden primary actions. Focus returns to menu trigger on close and to the invoking source when an evidence panel closes.

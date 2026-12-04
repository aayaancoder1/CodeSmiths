# Three directions for CodeSmiths

These are **design alternatives**, not approved production specifications. All representative screens use synthetic incident data. Each direction retains search, source evidence and graph exploration while replacing the current dense demo dashboard. The visual center is an investigatory task, not a generic chat prompt. Prototype URLs and screenshots are indexed by the root Phase 2 prototype work.

## A. Evidence Ledger — recommended for approval

Representative prototype: [desktop overview](screenshots/ledger-desktop-overview.png), [mobile overview](screenshots/ledger-mobile-overview.png), [ask and evidence](screenshots/ledger-desktop-ask.png).

**Thesis:** A calm analyst's desk where every answer can be traced to a source and uncertainty is explicit. The signature interaction is selecting a claim in an answer to illuminate its passage, document version and relationship path. The operating surface is warm neutral with deep ink text; a restrained mineral blue marks action and amber marks incomplete evidence. It should feel like a trustworthy research instrument, not a futuristic AI console.

| Aspect | Specification |
|---|---|
| Typography | Source Sans 3 or a similarly legible humanist sans for interface; Newsreader only for substantial reading headings, never as a decorative italic. Tabular numerals for dates/counts; monospace restricted to IDs and query traces. |
| Color | Canvas `#F7F8F6`, paper `#FFFFFF`, ink `#172321`, muted `#50635F`, border `#CCD6D1`, action `#145B64`, action text `#FFFFFF`, caution `#8A5200`, error `#A32732`, success `#176B49`. Contrast must be measured against actual surfaces. |
| Layout | 240 px collapsible navigation at desktop; task column and contextual evidence pane. On 768 px evidence becomes an explicit tab. At 390/320 px navigation is a closed sheet by default; the task takes full width. |
| Navigation | Workspace switcher, Overview, Ask, Documents, Graph, Activity, Settings. Integrations appears under Settings until operational. |
| Interaction | Immediate keyboard search, persistent source selection, no animation for repeated navigation or keyboard actions. Occasional evidence-panel reveal uses 160–200 ms ease-out; reduced-motion alternative is instant. |
| Representative screen | Ask: prompt and answer occupy the main reading column; claim markers open a source passage with title, version, access label and “view document.” Overview: recent work, documents needing attention and service readiness rather than decorative metrics. |
| Strength | Best fit for evidence trust, long-form reading, enterprise accessibility and honest partial failures. |
| Cost | Less visually theatrical for a portfolio; quality depends on excellent real content hierarchy and source data. |

**Recommendation rationale:** The existing differentiator is search plus graph plus citations. A ledger makes the evidence relationship understandable and leaves room to expose retrieval traces only when useful. The current app visually promises certainty with “Verified GraphRAG” despite heuristic citations; this direction gives uncertainty and source provenance a permanent, inspectable place.

## B. Knowledge Atlas

Representative prototype: [desktop map overview](screenshots/atlas-desktop-overview.png), [mobile relationship view](screenshots/atlas-mobile-graph.png).

**Thesis:** An organizational map with a searchable document index beside a navigable relationship view. It avoids the current HUD overlay by separating map exploration from a stable details panel. A question can start from an entity or document as well as chat.

| Aspect | Specification |
|---|---|
| Typography | IBM Plex Sans for UI; IBM Plex Mono only for graph IDs, timestamps and trace labels. Compact but never below 14 px body text. |
| Color | Off-white `#F2F5F3`, dark forest `#123A33`, slate `#263B3B`, teal `#087F72`, citrus `#D0A23C` for selected path, red `#AA3535` for failures. No glowing lines or decorative gradients. |
| Layout | Wide graph canvas with left filter rail and right fixed inspector at 1440/1280. At 768 px a segmented Map/List switch; at 390/320 px default to accessible relationship list and offer the map as an optional full-screen view. |
| Navigation | Explore first: Ask, Map, Documents, Activity; workspace and administration separated. |
| Interaction | Pointer drag only with explicit touch-action and cancel handling; keyboard node list and arrow-key navigation. Selection moves from node to connected documents with a stable inspector. No perpetual pulse. |
| Representative screen | Graph: “Payment service” selected; related incident, Redis outage and three source documents form a readable path. List mode expresses the same relation without relying on spatial vision. |
| Strength | Makes graph reasoning tangible and memorable; supports exploratory analysts. |
| Cost | Hardest to make accessible, truthful and scalable; graph extraction and tenant isolation are not currently production ready. Poor default for users who only want a cited answer. |

## C. Operations Journal

Representative prototype: [desktop journal](screenshots/journal-desktop-overview.png), [mobile journal](screenshots/journal-mobile-overview.png).

**Thesis:** A chronological work log for teams investigating incidents and decisions. The signature is a time-ordered “what changed, what was learned, what remains uncertain” narrative assembled from human activity and cited evidence. This is an enterprise workflow tool rather than a dashboard.

| Aspect | Specification |
|---|---|
| Typography | Inter or similar neutral sans for UI; a sturdy editorial serif for report titles only. Dates use tabular numerals. |
| Color | Stone `#F4F2EC`, charcoal `#212925`, moss `#365F45`, blue `#345D8B`, terracotta `#9F4E3D` for unresolved items. Status color always paired with text. |
| Layout | Chronological central column, small workspace rail and collapsible detail tray. At 768 px tray follows entry; at 390/320 px one continuous reading stream with sticky “Ask” action. |
| Navigation | Activity, Ask, Documents, Graph, Settings, with recent investigations surfaced in the rail. |
| Interaction | Opening an entry preserves scroll; inline citations reveal source excerpts. No entry-entrance animation in frequently used lists; subtle 160 ms tray transition only for occasional reveal. |
| Representative screen | Incident journal shows source ingestion, a question, a cited finding and a still-unverified claim as separate events. Source status is never inferred from a static filename list. |
| Strength | Strong narrative and portfolio story; useful for audit and collaboration. |
| Cost | Requires persistent sessions, meaningful activity events and authorization work that do not exist in the current mounted UI. It is the most backend-dependent direction. |

## Comparison and approval gate

| Criterion | Evidence Ledger | Knowledge Atlas | Operations Journal |
|---|---|---|---|
| Fit with current question + source workflow | High | Medium | Medium |
| Differentiates graph capabilities | Medium, via evidence path | High | Medium |
| Accessibility/risk at 320 px | Lowest risk | Highest risk | Moderate risk |
| Backend dependency for first useful release | Medium | High | High |
| Enterprise trust and explainability | High | Medium until graph is reliable | High after event persistence |

**Recommend A, pending user approval.** B's map interaction can remain a specialized mode within A after graph data and permissions are trustworthy. C's activity narrative can inform a later timeline component. The user should approve the direction, navigation emphasis and whether graph is a primary destination before Phase 3 implementation. No alternative is selected by this document alone.

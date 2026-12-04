# Proposed design system — Evidence Ledger candidate

This is a Phase 2 specification for the **recommended candidate**, not a production implementation. Direction B and C palette/type alternatives remain in `DESIGN_DIRECTIONS.md`. The same accessibility and interaction rules apply to all three.

## Foundations

Use semantic tokens, never an arbitrary color class inside a feature component. Candidate palette: `--canvas:#F7F8F6`, `--surface:#FFFFFF`, `--surface-subtle:#EEF2EF`, `--text:#172321`, `--text-secondary:#50635F`, `--border:#CCD6D1`, `--action:#145B64`, `--action-hover:#0E4951`, `--focus:#075EAB`, `--success:#176B49`, `--warning:#8A5200`, `--danger:#A32732`. Run measured WCAG 2.2 AA contrast checks for every text/surface pair before implementation. Use a high-contrast dark scheme only if a real user need and verified tokens justify it.

Type: 16 px body, 24/32 px screen title, 20/28 px section title, 14/20 px secondary and control labels, 12/16 px only for nonessential metadata. Avoid the current 9–10 px status text. Body lines 65–75 characters on reading surfaces; no forced one-line truncation for essential document titles. Display IDs with mono only where users need to copy them. Spacing scale: 4, 8, 12, 16, 24, 32, 48 px. Minimum interactive target 44×44 px by default. Borders 1 px, radii 4/8/12 px by component role, no nested rounded card stacks. Subtle elevation only for floating menus/dialogs, with offset and blur; ordinary panels use borders.

## Components and contracts

| Component | Contract and states |
|---|---|
| Primary button | Verb-led label; one per decision region. 44 px min height, visible `:focus-visible`, hover and pressed feedback on pointer; pending state preserves width and announces status. Disabled state explains why when needed. |
| Secondary / destructive button | Same geometry; destructive action requires explicit object name and confirmation only for irreversible changes. Do not encode destructive semantics solely through color. |
| Input / search | Persistent label, hint when format matters, inline validation tied by `aria-describedby`. Search supports Escape to clear and announces result count. Never substitute placeholder for label. |
| Navigation | Current destination uses `aria-current=page`. Desktop rail 240 px; tablet compact rail or top navigation; ≤767 px closed sheet with a menu button, focus trap while open, Escape close and focus return. Content never loses width to an offscreen rail. |
| Workspace switcher | Shows current workspace and access role; loading/empty/no-access states. Selection changes data scope only after backend identity and tenant enforcement exist. |
| Document row | Title, type, source, last indexed time and truthful status; status is text plus icon. Actions are labeled and permissions reflected. Versions and parsing errors open detail view. |
| Citation reference | Numbered marker connected to a passage, document title/version and access status. Click/Enter opens evidence pane; Escape returns focus to marker. Unknown support is labeled “Source listed; claim not verified.” |
| Answer | Content, generated time, evidence coverage and uncertainty. If answer fails, preserve question and offered retry. Never render a “verified” badge from a heuristic source list. |
| Graph node / relation | Semantic list alternative is required. Focusable node has name, type and connection count; selection opens inspector. Colors are redundant with labels and patterns. |
| Table | Real `<table>` for comparable records; headers and scope, sortable state, responsive column priority or a row-detail pattern. Avoid horizontal clipping at 320 px. |
| Notification | Inline feedback for local errors; toast for brief noncritical confirmation, dismissible and announced without stealing focus. Persistent failures remain visible. |
| Skeleton / progress | Skeleton only when shape is known and delay warrants it; accessible status text. Long ingestion has queued, parsing, indexing, partial, failed and complete stages based on backend events, never elapsed-time simulation. |
| Dialog / menu | Dialog only for interruption or protected focus; focus enters appropriate control, Escape closes when safe, trigger regains focus. Menus align with trigger, arrow keys work, do not animate keyboard actions. |

## Interaction and motion

Follow Emil Kowalski's frequency test: repeated keyboard navigation is immediate; ordinary hover changes use exact properties at 100–150 ms; occasional drawer/dialog reveal uses 160–200 ms ease-out (`cubic-bezier(.23,1,.32,1)`), exits in 120–160 ms. No `transition: all`, persistent pulse or animation solely for decoration. Use a near-final scale (0.96–0.98), not scale from zero. `prefers-reduced-motion` removes spatial travel while preserving instantaneous state and focus cues; do not globally erase feedback with 0.01 ms tricks.

| Before (Phase 1) | After (candidate) | Why |
|---|---|---|
| `transition-all` and pulsing graph selection | Transition named properties only; stable selected outline | Frequent interaction should feel immediate and readable. |
| “Verified GraphRAG” from heuristic citations | Passage-specific support or explicit unverified label | Status must reflect actual evidence. |
| Fixed 256 px rail at 390 px | Closed mobile navigation sheet; full-width task | Restores usable content width and touch targets. |
| Dense 9–10 px graph HUD | 14–16 px inspector and accessible list | Graph meaning must survive zoom, touch and keyboard use. |

## Responsive rules

1440 px: 240 px rail, main max 1160 px, evidence pane 320–360 px when open. 1280 px: rail 216 px and evidence pane 300 px; no card grid wider than remaining content. 768 px: compact top/rail navigation, one main column, evidence as an explicit tab or drawer; document rows prioritize title/status. 390 px: closed navigation by default, 16 px content gutters, prompt/answer/evidence as one task at a time. 320 px: 12 px gutters, buttons may fill width, metadata wraps, no fixed-width panels. Test all widths with real long titles, errors and 200% text scaling. No hidden overflow as a substitute for fit.

## Accessibility gate

WCAG 2.2 AA target: 4.5:1 normal text, 3:1 large text and component boundaries; 24×24 px minimum per SC 2.5.8 with 44×44 target as product standard; visible keyboard focus not obscured; logical headings and landmarks; accessible names matching visible labels; status messages announced; dialogs with focus restoration; no hover-only evidence; graph list parity; reduced motion. Test with keyboard, axe, one screen reader, emulated touch and a physical touch device before release. The Phase 1 automated axe findings are the baseline, not an assumed pass.

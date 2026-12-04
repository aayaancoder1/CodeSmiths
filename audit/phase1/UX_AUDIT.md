# UX audit

**Closure update, 30 November 2026:** Playwright 1.65.1 with locally cached Chromium captured all five mounted routes at 1440×900, 820×1180 and 390×844. Screenshots and machine-readable evidence are in `screenshots/` and `evidence/`. This verifies rendered layout and basic navigation/login. Physical devices and screen readers remain untested.

## Screen review

| Screen | Observed implementation | UX concern / Phase 2 direction |
|---|---|---|
| Login `/login` | `Login.jsx:17-40` simulates a delay, accepts demo email with any password; forgot password is `#` (:93-101) | Clearly label demo mode; design real sign in, recovery and error states after auth scope is decided. |
| Dashboard `/dashboard` | Metrics call `/api/stats`; three ingest records are fixed (`dashboardService.js:29-34`) | Dashboard can imply operational health and indexed content without evidence; distinguish live, demo and unavailable data. |
| Chat `/chat` | Hardcoded one session and greeting (`Chat.jsx:157-174`); query calls `/api/ask`; New Session has no handler (`Chat.jsx:265-273`) | Make conversation state truthful; preserve user query when backend fails; show source passages and limits of citations. |
| Graph `/knowledge-graph` | Search, refresh, zoom, reset, mouse pan and selection are implemented in `KnowledgeGraph.jsx`; backend returns global graph | No keyboard node access or touch pan handlers in inspected canvas; dense HUD and tiny text (`text-[9px]`) likely impair use. Security fix precedes live graph exposure. |
| How It Works `/how-it-works` | Static explanatory content | Reconcile claims with actual ask and ingestion wiring; use a simple path from question to evidence. |
| Search, Analytics, Admin, DocumentViewer | Page files exist but `AppRoutes.jsx` does not mount them | Avoid discoverability claims until routes and data are real. |

The main journey is login → dashboard → chat/graph via sidebar. Login does not create session state and the supposed protected routes have no guard (`AppRoutes.jsx`). Dashboard’s static files and chat’s fixed history create false continuity. There is no visible onboarding path for adding or authorizing a document in the mounted UI.

## Cross-screen findings

- **Accessibility, high:** SVG graph nodes/edges are clickable `<g>` elements without keyboard role/tab focus (`KnowledgeGraph.jsx:240-287`); mouse-only canvas pan (:90-105, 169-176). Keyboard graph inspection is unavailable by code.
- **Accessibility, medium:** Graph controls use `title` or symbols and very small text; verify accessible labels, focus order, touch targets and contrast once browser checks work. Login inputs do have labels and error alert (`Login.jsx:60-84`).
- **Responsive, high risk:** Sidebar is fixed `w-64` (`src/components/Sidebar/Sidebar.jsx:13`) with no collapse behavior; main content uses desktop padding (`MainLayout.jsx:18`). Responsive outcomes need rendered confirmation.
- **Design consistency:** UI mixes CodeSmiths, AI Company Brain and Corporate Brain AI naming (`Sidebar.jsx`, `Login.jsx`, `Chat.jsx`). Duplicated component trees under `src/components/` and `src/components/ui/` create drift risk.
- **Emil interaction review:** Frequent controls use broad `transition-all`; graph uses persistent pulse and smooth chat scroll. Review frequency, purpose, reduced motion and press feedback during Phase 2. This is a recommendation, not a measured animation defect.

| Before (current code) | After (Phase 2 target) | Why |
|---|---|---|
| `transition-all` on sidebar links and graph controls | Transition only changed color/background/transform | Avoid incidental animation and improve predictability. |
| Graph `<g onClick>` elements | Focusable keyboard operable graph items or accessible list alternative | Make inspection possible without a mouse. |
| Fixed full sidebar at all widths | Mobile navigation state and tested breakpoints | Keep core journeys reachable on small screens. |

Impeccable audit dimensions after rendered checks: accessibility 1/4, performance 2/4, theming 2/4, responsive 0/4, implementation integrity 1/4 = **6/20 (Poor)**. The context launcher still could not install its engine; its audit and critique references were read directly. Emil Kowalski’s interaction framework informed the Before/After table above.

## Newly verified browser findings

- **Critical mobile usability:** At 390 px, the fixed 256 px sidebar leaves a 134 px main area on dashboard, chat, graph and How It Works. Screens show clipped headings, controls and content; five dashboard descendants were fully beyond the viewport. `documentElement.scrollWidth` still equals 390 because the layout hides overflow. See `screenshots/mobile-dashboard.png`, `mobile-chat.png`, `mobile-knowledge-graph.png` and `evidence/interaction-audit.json`.
- **Tablet:** Main area is 564 px at 820 px viewport. All routes render, but the sidebar still takes substantial space. See `screenshots/tablet-*.png`.
- **Desktop:** All five routes render at 1440 px. Dashboard still displays fixed source cards and a demo-active banner while the metrics endpoint reports OFFLINE and zero counts. See `screenshots/desktop-dashboard.png`.
- **Login journey:** First Tab focuses the email input. Filling the demo email and any password navigates to dashboard; Playwright confirmed this. The New Session button leaves the same history and URL. Evidence: `evidence/browser-audit.json`.
- **Touch:** Emulated tablet and mobile taps on the sidebar's AI Brain Chat link navigated to `/chat`. A tap on the graph canvas did not change its state. The canvas has `touch-action: auto` and mouse handlers only; graph node touch selection could not be tested without populated graph data. This was emulated touch in Chromium, not a physical device.
- **Keyboard:** Eight Tab presses per route were recorded in `evidence/interaction-audit.json`. Login first focuses email; dashboard/chat/graph begin with sidebar links. The graph's SVG nodes have no focusable items in the inspected code; with the graph endpoint unavailable, no populated-node keyboard test was possible.
- **Automated accessibility:** axe reports color-contrast violations on every route, heading-order issues on dashboard/graph/How It Works, label-content-name mismatch on login, and an ARIA prohibited attribute on chat. See `evidence/interaction-audit.json`. These are automated findings; manual screen-reader impact remains unverified.

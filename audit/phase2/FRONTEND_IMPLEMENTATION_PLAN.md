# Phase 3 frontend implementation plan — proposed, pending design approval

This is a sequencing contract for the next phase, not authorization to implement it. It uses the Phase 1 feature inventory and the Phase 2 design system and screen specifications. The production `src/` tree remains untouched during Phase 2.

## Boundary and dependencies

Phase 3 can build the UI shell, responsive components, explicit mock/prototype states, and honest unavailable states without a functioning enterprise backend. It cannot truthfully claim authenticated workspaces, completed ingestion, persistent conversations, permissioned graph exploration, live integrations, grounded citations, or agent execution until Phase 4 provides and tests those contracts. Never infer access from the current `X-Tenant-ID`/`X-User-ID` headers or treat the simulated login as authentication. The current `/api/graph` endpoint is globally unscoped; do not surface live organization data from it.

Use `audit/phase2/PRODUCT_STRATEGY.md`, `INFORMATION_ARCHITECTURE.md`, `DESIGN_SYSTEM.md`, `SCREEN_SPECIFICATIONS.md`, and the approved prototype direction as the review baseline. Keep synthetic fixtures clearly labeled as demo data. Keep the existing React/Vite/Tailwind stack unless an approved design cannot be implemented with it. Do not carry over the fixed three filenames, false “connected” indicators, or “verified” citation badge as facts. The current `/api/stats` may respond with OFFLINE and zero counts while the process health returns 200; each state needs an explicit source and meaning.

## Independently verifiable milestones

| Milestone | Dependencies | Scope | Acceptance criteria / evidence |
|---|---|---|---|
| M0. Baseline and contracts | Phase 2 design approval | Record route/component inventory, current screenshots, API availability and fixture policy. Keep an `existing/demo/planned` capability map in the UI implementation notes. | Existing routes and build still work; no new UI presents unverified backend claims. Playwright baseline is saved at 1440, 1280, 768, 390 and 320 px. |
| M1. Foundation and responsive shell | M0, design tokens | Add semantic tokens, type, spacing, focus and motion primitives. Rebuild page frame/navigation from the approved direction. At narrow widths, replace the 256 px fixed sidebar with a reachable mobile navigation pattern. | At 390 and 320 px, the main workspace is usable without horizontal clipping, keyboard and touch navigation work, active route is announced, focus remains visible, and Escape closes overlays. At all target widths, screenshot review and automated overflow checks pass. |
| M2. Truthful workspace overview | M1; current `/api/stats` response understood | Implement overview states using real returned status where available and labeled synthetic preview data where not. Replace hardcoded “connected/indexed” statements. | Healthy process with unavailable dependencies shows an honest unavailable/partial state, not “active”. Empty and error states are visually distinct; retry is functional. No fixed source list is represented as live. |
| M3. Conversation and evidence viewer | M1; Phase 4 answer/citation schema for live mode | Build question composer, history affordances, answer and source panels, and loading/failure/unsupported states. In Phase 3, demo answers and evidence remain unmistakably synthetic. Preserve user input on failure. | Keyboard submission and multiline input work; empty/error/partial states are testable. No arbitrary source list is called verified. Mock response has a visible label; live mode remains gated until grounded citation contract passes. |
| M4. Knowledge management and ingestion UI | M1; Phase 4 upload/job/document contracts | Build document list, detail/evidence, upload review and progress surfaces. Until backend repair, show a prototype or unavailable feature state and do not claim indexing completed. | File type/size/help text and progress semantics are clear; failed/partial ingestion is recoverable. Status is based on job/API evidence, never local timer completion. Unauthorized content is absent from list once backend filtering exists. |
| M5. Graph exploration | M1; Phase 4 scoped graph API and two-tenant tests | Implement accessible graph/list dual view, search/filter and inspector. Keep live graph disabled until tenant/ACL enforcement is proven. | Every visible node/edge has keyboard or equivalent list access; touch pan and zoom do not block page scroll. Empty/unavailable states do not imply that organization data is missing. Large graph remains navigable. |
| M6. Workspace, permissions, integrations and activity | M1; Phase 4 identity, ACL, integration/job contracts | Add settings and connector/activity surfaces only for backend-supported actions. Separate proposed integrations from connected ones. | Unauthorized actions are inaccessible and API-denied; permissions are never inferred from UI. Connector state comes from real health/job responses; history is persistent only when backed by API. |
| M7. Quality gate and handoff | M1–M6 | Run visual, functional, accessibility and regression checks; reconcile copy with actual APIs and Phase 4 dependencies. | `npm run build` and lint pass; axe has no serious/critical violations; manual keyboard and emulated touch journeys pass; reduced-motion check passes; screenshots at five widths reviewed; no production secrets or fabricated enterprise data. |

M4–M6 are intentionally contract-gated. A Phase 3 release can ship a smaller truthful experience if Phase 4 is incomplete; do not create fake success states to satisfy an apparent screen count. Preserve the graph/search/evidence differentiator as the product’s visible core while holding live data actions behind backend gates.

## Test matrix for each milestone

- **Viewport:** 1440×900 desktop; 1280×800 laptop; 768×1024 tablet; 390×844 and 320×700 mobile. Check both `documentElement.scrollWidth` and element bounding boxes: Phase 1 showed hidden overflow can mask clipped content.
- **Input:** mouse, Tab/Shift+Tab, Enter/Space, Escape, and emulated touch tap/scroll/drag. Test a physical touch device before release if available; emulator evidence must be labeled.
- **State:** default, loading, empty, success, error, partial failure, unavailable, permission denied. Use deterministic fixture routes/query parameters or test harness state controls, not timing-sensitive screenshots.
- **Accessibility:** WCAG 2.2 AA target; labeled controls, one primary heading, landmarks, visible focus, meaningful status announcements, 24 px minimum targets with 44 px preferred for touch, contrast, 200% text zoom, no focus trap, reduced-motion alternative.
- **Data integrity:** no caller-selected tenant in frontend payload; no confidential data in fixture bundles; no source badge or completion indicator without matching backend evidence.

## Proposed sequence of meaningful Git commits in Phase 3

These are proposed commits only; none should be made in Phase 2. Each should be independently reviewable and pass its relevant build/tests.

1. `test(frontend): capture route and responsive baseline` — add Playwright route/viewport smoke tests and deterministic fixtures; no UI changes.
2. `feat(ui): add semantic tokens and accessible primitives` — type, color, spacing, focus, buttons, inputs, feedback components; component tests.
3. `feat(navigation): implement responsive workspace shell` — mobile navigation and keyboard overlay behavior; five-width screenshots.
4. `feat(overview): show truthful workspace and service states` — real status mapping, empty/error/partial states; no fixed “connected” cards.
5. `feat(search): add conversation and evidence presentation` — composer, answer/source layout and labeled synthetic demonstration; preserve failed question.
6. `feat(documents): add ingestion and knowledge management surfaces` — contract-gated actions, status semantics and document list/detail.
7. `feat(graph): add accessible graph and list exploration` — live mode disabled until scoped API acceptance; keyboard/touch regression.
8. `feat(workspace): add permissioned settings and integration states` — only after identity/ACL/connector contracts; denied and unavailable states.
9. `test(frontend): close accessibility and responsive release gate` — axe, keyboard, reduced-motion, touch and visual checks at target sizes.

If backend contracts land out of order, keep commits 6–8 behind feature flags or defer them. Do not merge placeholder data into production as if it were live.

## Evidence behind this sequence

Phase 1 Playwright screenshots show a 256 px sidebar leaving 134 px for content at 390 px and visibly clipping dashboard, chat and graph; the fix belongs in M1. The desktop dashboard asserts demo activity and displays fixed source names even when backend status is OFFLINE; M2 corrects this. Chat history and New Session are simulated; M3 defines an honest transition. The graph canvas is mouse-driven and its API has a tenant exposure; M5 combines accessibility with a backend security gate. Axe identified contrast, heading and ARIA issues across routes; M7 checks the whole system rather than treating individual component polish as completion.

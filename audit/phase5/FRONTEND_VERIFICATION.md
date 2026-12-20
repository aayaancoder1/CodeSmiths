# Authenticated staging frontend verification

**20 December update:** The same journey passed against the patched, exact-scanned Caddy runtime image under the locally trusted CA. An explicit authenticated `/api/search` assertion was added after indexing and passed, in addition to the live answer/citation and graph checks below. The light desktop and dark mobile evidence screenshots were regenerated and visually reviewed in the ignored local build directory; the application frontend source and design were unchanged.

On 17 December 2026, `staging-browser-smoke.mjs` ran in Chromium on the isolated staging edge network with the local Caddy CA installed in Chromium and Node trust stores. The script registered a synthetic workspace, uploaded and indexed a TXT document, sent a live Gemini question, inspected its exact quoted citation, reloaded persisted conversation history, explored the graph, switched light and dark themes, checked 1440/768/390/320 px document layouts, and logged out. It did not disable TLS verification. The answer matched the source passage, and the source inspector quote fit at 390 px after its entrance completed. Screenshots are in `screenshots/staging-answer-light-1440.png`, `screenshots/staging-answer-dark-390.png`, and the eight `staging-{light,dark}-{width}.png` document captures.

| Before | After | Why |
| --- | --- | --- |
| The first mobile screenshot captured the inspector during its 200 ms entrance and appeared clipped. | The browser test waits for the drawer to reach the viewport edge and asserts the quote has no horizontal overflow. | Inspect the settled state users read; preserve the existing brief spatial transition. |
| `<aside role="dialog">` triggered axe `aria-allowed-role` on the open mobile inspector. | A neutral `<div role="dialog">` keeps the same focus trap, Escape behavior and visual treatment. | Use valid dialog semantics without altering the Evidence Ledger design. |

The final run reported zero axe violations for the desktop answer and the open mobile evidence inspector. The source trigger regained keyboard focus after Escape. The document page had no page-level horizontal overflow at the four tested widths in either theme. These are two scanned states and one Chromium path, not a complete WCAG conformance audit or assistive-technology study.

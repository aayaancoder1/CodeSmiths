# Phase 6 visual review checkpoint

The actual isolated HTTPS staging frontend was reviewed in Chromium at 1440, 768 and 390 px, including the entry page, guided demo, signed-in onboarding, workspace overview, documents, Ask, graph, members and account. The repeatable script is `visual-review.mjs`; its 20 route/theme/width records are in `visual-review-results.json` and its rendered images are under `screenshots/`.

| Before | After | Why |
| --- | --- | --- |
| The entry page had no theme control, so a requested dark capture silently remained light. | A theme preference control is available on the entry and account layout. The browser check asserts the applied theme on every capture. | Both curated themes should be visible before sign-in and testable without inference from source code. |
| Demo onboarding and documents said authentication, tenant isolation, upload and graph access were still unavailable. | Demo text describes the synthetic tour and points to the existing signed-in workspace for live document and relationship workflows. | The earlier wording contradicted Phase 4–5 functionality and undermined trust. |
| The initial browser rerun could reuse a workspace name and stop at registration. | The synthetic workspace name is unique per run; registration failures report page alerts. | The visual check remains repeatable against a persistent isolated staging database. |

The final run captured 20 screens, including six dark-theme screens. No captured page had horizontal overflow; axe reported no violations on those selected states. A dark 390 px entry screenshot was inspected directly: the theme, typography, controls and form remain readable without clipping. These checks do not cover every interaction state or assistive technology. The existing Phase 5 authenticated upload-to-answer journey remains the deeper functional browser check.

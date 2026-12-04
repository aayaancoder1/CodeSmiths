# Phase 3 test results — 2 December 2026

## Commands and outcomes

- `npm run build`: pass; Vite built 1,492 modules, output JS 226.81 kB before gzip. Browserslist data age warning remains.
- `npm run lint`: pass, zero warnings and errors.
- `node audit/phase3/capture.mjs`: pass, 98 screenshots, zero page errors and zero document-level horizontal-overflow findings across seven mounted routes, seven widths, and two themes. Screenshots are in `screenshots/light/` and `screenshots/dark/`. `screenshots/before/` preserves the 15 Phase 1 browser captures. `screenshots/responsive/` contains supplemental shell and drawer captures.
- `node audit/phase3/verify.mjs`: pass. Saved guided-demo progress, demo entry, mobile navigation open/Escape close, and graph selection all succeeded. Axe reported no automated violations for seven routes in both themes at 390 px.
- `audit/phase3/check-shell.mjs`: targeted 1440, 390 and 320 px shell review; no overflow; mobile drawer Escape restored focus to its trigger.

## Boundaries

The tests used locally rendered screens and synthetic data. No real organizational data or production services were connected. Full backend ingestion, authentication, tenant isolation, streaming answer generation, source passages, integration connections, physical touch, and screen reader behavior remain unverified. The backend was not rewritten in Phase 3. The repository has no TypeScript frontend project or separate typecheck command; production compilation and lint were the applicable frontend static gates.

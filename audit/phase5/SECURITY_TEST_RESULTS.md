# Phase 5 security test results (in progress)

## Dependency advisories, 4 December 2026

The frontend `npm audit` initially reported 10 advisories: 6 high and 4 moderate. Compatible lockfile updates, React Router 7.18.7, Vite 8.4.1, and the matching React plugin reduced the clean-checkout report to **zero**. The clean checkout passed `npm ci`, ESLint, a production build, and Playwright route smoke checks at 1280 px and 390 px. PR #12 added `npm audit --audit-level=moderate` to CI and passed hosted checks.

The locked Python **runtime** was exported with `uv export --locked --no-dev --no-hashes --no-emit-project` and checked with `pip-audit 2.10.1 --no-deps --disable-pip`. The initial scan reported 218 advisory records across cryptography, Pillow, pypdf, python-multipart, and Starlette. Upgrading FastAPI, cryptography, pypdf, and python-multipart reduced this to 76 records in Pillow. Updating Qdrant Client and FastEmbed permitted Pillow 13.0.0; the final scan reported **no known vulnerabilities** in the exported runtime lock.

The updated backend passed 122 tests in a separate clean checkout against isolated synthetic PostgreSQL, Redis, Qdrant, and Neo4j services. The Linux API image built from the locked dependencies and imported FastAPI, pypdf, Qdrant Client, and the application successfully. The local worker was paused for the database test run and restarted afterward. Hosted CI for the Python dependency PR remains the final merge gate.

These scanners cover advisories known to their databases at the scan time. The Python command checks the resolved runtime packages, not dev tools, container OS packages, model artifacts, or application code. A zero-advisory result does not establish that the system is secure. Threat modeling, adversarial tests, broader secret scanning, and independent review remain open Phase 5 work.

## Upload format validation and isolation, 7 December 2026

The document-format branch adds DOCX to the existing 10 MB upload path. Before parsing, it checks ZIP structure, presence of `word/document.xml`, entry count, encryption flag and declared uncompressed size (40 MB cap). The focused parser/upload suite passed **21 tests**, including valid generated DOCX, malformed archives and a compressed-content limit case. These checks are a resource bound, not a complete malicious-office-file analysis.

`audit/phase5/tests/document_formats_http_smoke.py` ran against the loopback isolated stack with generated synthetic PDF and DOCX files. Both uploaded, produced readable previews, completed indexing in about **2.05 s** and **2.03 s** in that run, appeared in authorized source search, and were not readable or searchable from a second synthetic workspace. The script deleted its uploaded documents after validation. It does not measure sustained throughput or prove cross-tenant safety for every route.

Playwright created a separate synthetic workspace and uploaded a DOCX through the browser. The indexing row reached `completed`, the notice changed to “Document indexed and ready to search,” and light/dark screenshots at 1440 px and 390 px showed no page-level horizontal overflow. This covers one browser journey; broader accessibility and viewport checks remain open.

## Authenticated browser session lifecycle, 10 December 2026

`node audit/phase5/verify-session-lifecycle-ui.mjs` passed against the isolated local API and frontend. Chromium created a synthetic workspace, verified its cookie survived a page refresh, rotated the session, then verified the workspace remained available after another refresh. The test expired that synthetic account's active session directly in the isolated PostgreSQL container, verified the members screen required sign-in, signed in again, revoked the new session with logout, and verified the same access boundary on a 390 px dark screen. Screenshots: `screenshots/session-persisted-light-1440.png` and `screenshots/session-revoked-dark-390.png`. The mobile page had no document-level horizontal overflow. This is one Chromium journey, not a comprehensive session-security proof or automated production browser gate.

## Authenticated password-change browser journey, 11 December 2026

`node audit/phase5/verify-password-change-ui.mjs` passed against the isolated API and frontend. Chromium registered a synthetic account, reached the account form from workspace navigation, entered an incorrect current password and remained signed in, then changed the password and was signed out. The old password failed login; the new password succeeded. The page moved focus to the sign-in email field after success. Axe reported no violations on the 1440 px light or 390 px dark account screens; the mobile page had no horizontal overflow. Actual screenshots are `screenshots/password-change-light-1440.png` and `screenshots/password-change-dark-390.png`. This verifies one local browser journey, not forgotten-password recovery or every assistive-technology interaction.

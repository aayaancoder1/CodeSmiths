# Phase 5 security test results (in progress)

## Dependency advisories, 4 December 2026

The frontend `npm audit` initially reported 10 advisories: 6 high and 4 moderate. Compatible lockfile updates, React Router 7.18.7, Vite 8.4.1, and the matching React plugin reduced the clean-checkout report to **zero**. The clean checkout passed `npm ci`, ESLint, a production build, and Playwright route smoke checks at 1280 px and 390 px. PR #12 added `npm audit --audit-level=moderate` to CI and passed hosted checks.

The locked Python **runtime** was exported with `uv export --locked --no-dev --no-hashes --no-emit-project` and checked with `pip-audit 2.10.1 --no-deps --disable-pip`. The initial scan reported 218 advisory records across cryptography, Pillow, pypdf, python-multipart, and Starlette. Upgrading FastAPI, cryptography, pypdf, and python-multipart reduced this to 76 records in Pillow. Updating Qdrant Client and FastEmbed permitted Pillow 13.0.0; the final scan reported **no known vulnerabilities** in the exported runtime lock.

The updated backend passed 122 tests in a separate clean checkout against isolated synthetic PostgreSQL, Redis, Qdrant, and Neo4j services. The Linux API image built from the locked dependencies and imported FastAPI, pypdf, Qdrant Client, and the application successfully. The local worker was paused for the database test run and restarted afterward. Hosted CI for the Python dependency PR remains the final merge gate.

These scanners cover advisories known to their databases at the scan time. The Python command checks the resolved runtime packages, not dev tools, container OS packages, model artifacts, or application code. A zero-advisory result does not establish that the system is secure. Threat modeling, adversarial tests, broader secret scanning, and independent review remain open Phase 5 work.

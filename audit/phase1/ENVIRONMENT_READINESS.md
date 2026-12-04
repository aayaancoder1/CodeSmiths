# Phase 1 environment closure — 30 November 2026

## Verdict

**Partially ready.** Frontend, Playwright browser testing, Docker engine, demo FastAPI and full FastAPI process start locally. The full service is not dependency-ready (`/ready` 503 without isolated PostgreSQL/Redis), and live GraphRAG is not ready (AI model packages/services and Gemini key absent). No production resources or external credentials were used. Application functionality and database schemas were not changed.

## Newly verified evidence

| Area | Result |
|---|---|
| npm registry | In the restricted sandbox, DNS queries returned Access denied/ENOTFOUND. Outside that sandbox, `npm view playwright version` succeeded. npm packages installed from the official registry. The issue is execution sandbox network isolation, not an incorrect registry URL or repository configuration. |
| Playwright | Installed 1.65.1 under `audit/phase1/tooling`; used already installed Chromium revision 1255 at the user's Playwright cache. A separate 207 MB isolated browser download was stopped after partial progress because the matching browser was present and successfully launched. Fifteen screenshots and browser JSON evidence were generated. |
| Python | Isolated Python 3.12 environment at `audit/phase1/runtime`. Installed full-backend/test dependencies, pinning FastAPI 0.111, Uvicorn 0.30.1, pytest 8.2.2, pytest-asyncio 0.23.7 and httpx 0.27 to match the backend manifest. SQLAlchemy's binary wheel was blocked by Windows Application Control; source-built pure-Python SQLAlchemy 2.0.31 imports successfully. Large SentenceTransformer/PyTorch stack was not completed. |
| Docker | Docker Desktop initially had no engine pipe. Launching the installed Desktop app made `docker info` return server 29.8.2 outside the sandbox. Existing unrelated stopped containers were not touched. No project containers were started because the repository Compose file uses global names, published host ports, default credentials and persistent volumes. |
| Frontend | Vite on `127.0.0.1:3000` returns 200. Audit-only Vite config redirects generated cache under `audit/phase1/vite-cache`. Production build had passed in initial assessment. |
| Demo backend | `demo_server.py` started; `/health` and `/docs` returned 200. `/api/stats` returned 200 with OFFLINE and zero counts; `/api/graph` returned 503 because `sentence_transformers` is absent. The documented script binds all interfaces; for continued local use, prefer `python -m uvicorn demo_server:app --host 127.0.0.1 --port 8000`. |
| Full backend | `app.main:app` started on `127.0.0.1:8001`; `/health` returned 200, `/ready` returned 503 because PostgreSQL refused connection. This verifies import/startup, not functional ingestion. |
| Backend tests | 72 tests collected. Parser/chunker/metadata selection passed **42/42**. Whole suite and some connector/permission selections stalled after initial progress and were interrupted; no pass claim for them. Existing 35 safe agent unit tests passed in Phase 1. |
| ESLint | Added development dependencies and a minimal React aware config. `npm run lint` now launches and checks `src`; it reports 11 findings (1 unused suppression error, 10 warnings), so lint gate remains red. No application code was changed to silence findings. |
| UX | Five mounted routes captured at desktop/tablet/mobile. At 390 px the 256 px sidebar leaves a 134 px main column, visibly clipping core content. axe reports contrast violations across routes and other issues. See `UX_AUDIT.md`, `screenshots/`, and `evidence/*.json`. |

## Modifications made for this closure

- `package.json`, `package-lock.json`: add ESLint and React lint plugins; scope the existing lint script to `src` so audit output and vendored files are not linted.
- `.eslintrc.cjs`: minimal JSX/React lint configuration, retaining warning visibility.
- `.gitignore`: ignore local generated audit environments and untracked dependencies. Tracked `node_modules` were not removed or altered in the final worktree.
- `audit/phase1/vite-audit.config.mjs`, `browser-audit.mjs`, `interaction-audit.mjs`: reproducible local runtime/browser evidence scripts.
- `audit/phase1/screenshots/` (15 PNGs), `evidence/browser-audit.json`, `evidence/interaction-audit.json`: new rendered evidence.
- Existing `AUDIT_REPORT.md` and `UX_AUDIT.md`: revised evidence and scores. No other application source, schema or infrastructure file was edited.

## Remaining actions

There is **no manual intervention needed to reproduce the frontend browser audit** on this machine. Docker Desktop is running. For a future isolated full-stack test, create an audit-only Compose file with loopback-only ports, unique container names, non-default local credentials and disposable volumes; do not run the repository Compose file as-is. The user must provide a dedicated test-only Gemini key to verify live synthesis; no key should be placed in audit reports. Download/install the AI packages and model through an approved network path, then test only disposable Qdrant/Neo4j data. Fixing lint findings or backend test stalls would modify application/test code and is outside this closure.

Local commands (PowerShell, from repository root):

```powershell
node node_modules/vite/bin/vite.js --config audit/phase1/vite-audit.config.mjs
node audit/phase1/browser-audit.mjs
node audit/phase1/interaction-audit.mjs
npm run lint
$env:PYTHONPATH=(Get-Location).Path + ';' + (Join-Path (Get-Location).Path 'backend')
audit/phase1/runtime/Scripts/python.exe -m uvicorn demo_server:app --host 127.0.0.1 --port 8000
audit/phase1/runtime/Scripts/python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8001
```

The two backend commands require separate terminals; the second remains unhealthy until isolated PostgreSQL/Redis are running. Never run root `test_graph_rag.py` against an existing Neo4j database: it globally deletes nodes.

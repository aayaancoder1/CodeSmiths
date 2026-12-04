# Phase 4 verification commands and results

Run from the repository root with the isolated stack described in `LOCAL_SETUP.md`:

| Command | Observed result |
| --- | --- |
| `$env:PYTHONPATH='backend'; audit/phase1/runtime/Scripts/python.exe -m pytest backend/tests audit/phase4/tests -q --disable-warnings --tb=line` | 109 passed, 4 warnings |
| `npm run lint` | Pass, no ESLint warnings |
| `npm run build -- --outDir audit/phase4/build` | Pass; stale Browserslist data advisory |
| `audit/phase1/runtime/Scripts/python.exe audit/phase4/tests/retrieval_live_eval.py` | Synthetic vector 4/4 top-1, graph 3/3 expected relations, unrelated query abstains |
| `audit/phase1/runtime/Scripts/python.exe audit/phase4/tests/live_model_eval.py` | Live Gemini on synthetic passages; supported answers with exact citations, conflict/insufficient abstention, restricted callers zero sources; occasional extra abstention/503 |
| `node audit/phase4/verify-live-answer.mjs` | Pass, real indexed document → Gemini answer → citation inspector → graph → saved answer after sign-out/sign-in |
| `node audit/phase4/verify-live-frontend.mjs` | Pass, real owner/onboarding/upload/index/search/graph/version/Ask failure/history/overview/delete journey |
| `node audit/phase4/verify-membership.mjs` | Pass, real invite/join/read grant/revoke and member read-only journey |
| `node audit/phase4/verify-frontend.mjs` and `node audit/phase4/verify-chat.mjs` | Pass, mocked API responsive/keyboard journeys |

The individual live Python HTTP smokes in `audit/phase4/tests/` passed for auth, indexing, graph, document versions and membership after stale assumptions about host storage and the active worker were corrected. All runs used synthetic disposable workspaces. Live model quality limits are in `AI_EVALUATION_REPORT.md`. Screenshots in `screenshots/live-*.png` come from the actual rendered local app; theme/width filenames are mock-contract captures. `dist`, Vite cache and build output are generated and excluded from source verification.

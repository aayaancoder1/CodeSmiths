# Restricted synthetic release checklist

Release candidate label: **`v0.1.0-rc.1`**. It identifies a source baseline for a fictional-data portfolio demonstration; it is not a public deployment approval or enterprise production claim. The backend package currently reports version `0.1.0`; the frontend package's `1.0.0` is an internal npm package version and does not describe public readiness.

| Gate | Evidence / status |
| --- | --- |
| Source baseline | Phase 5 main at `a0fc773`, followed by normally merged Phase 6 PRs #55–57. Tag only the final closure merge after its hosted checks pass. |
| Synthetic demo | Four files, repeatable staging script, completed indexing/search/graph, one inspectable live answer and outsider isolation; see `DEMO_VERIFICATION.md`. |
| Product review | 20 rendered screenshots, theme assertion, selected axe and overflow checks; see `VISUAL_REVIEW.md`. |
| Frontend | Local lint and production build passed; hosted frontend/browser jobs passed on PRs #55–57. |
| Backend | Hosted backend jobs passed on PRs #55–57. Local Windows test rerun remains inconclusive; see `TEST_RESULTS.md`. |
| Security and images | Hosted secrets, fresh backend image and staging-config/frontend image gates passed on PRs #55–57. No scan suppression was introduced. |
| Documentation | README, architecture, case study, developer/release guides and nine learning chapters have been added. Local Markdown paths resolved. |
| Runtime topology | Isolated HTTPS staging Compose validation passed; the local CA is not public trust. |
| Public/real-data approval | **Absent.** No public deployment, external spending or real organizational data. |

Before using this tag on any new host, repeat the image scans, browser journey, secret injection, TLS trust, restore, isolation and monitoring checks on that exact target. Do not create a public GitHub Release that implies hosted availability without a separate decision. The tag preserves the source baseline and individual commit history.

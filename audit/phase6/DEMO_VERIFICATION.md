# Northstar dossier verification

Verified against the existing isolated HTTPS staging stack on 20 December 2026. The Chromium process trusted the local staging CA; the API key remained only in the existing isolated API secret mount. No browser container received a credential file.

Two runs each created an owner and an outsider synthetic workspace. In both runs, four TXT files uploaded with HTTP 201, all four indexing jobs completed, the two source searches returned results, and the outsider workspace returned zero search hits and an empty graph. The second run asserted the owner's graph had five nodes and six edges for the Meridian Ledger query.

The second run requested **one** live Gemini answer: “When did INC-274 affect customers, and what action ended the incident?” It answered 14 October 2026, 09:42–10:18 UTC, with the 10:11 UTC rollback, matching the fictional incident review. The first citation opened the source inspector and quoted the exact impact-window sentence from `01-incident-review.txt`. The browser script checked that an answer and inspectable citation existed; it did not independently grade every citation or evaluate the other five suggested questions. Its one live answer is a demonstration, not an accuracy or prompt-injection benchmark. Broader selected AI evidence remains in the Phase 5 evaluation report.

The repeatable browser check is [`demo/northstar/verify-staging.mjs`](../../demo/northstar/verify-staging.mjs). Default mode avoids model calls; `DEMO_VERIFY_ANSWER=1` makes one owner question request. The script uses new synthetic accounts each run and does not remove staging records. This is appropriate for disposable staging volumes, not a shared long-lived environment.

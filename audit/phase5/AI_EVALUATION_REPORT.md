# Phase 5 AI evaluation (in progress)

Updated 8 December 2026. Phase 4 measured a three-document/five-question retrieval smoke and a four-document/nine-case live Gemini run. Those samples are too small for quality or reliability claims; see `../phase4/AI_EVALUATION_REPORT.md`.

## Grounding contract regression

The current branch fixes two confirmed validation defects. Previously, the eleventh and later model citations were silently ignored, so an invalid late citation could accompany an `answered` response. The model saw only the first 1,500 characters of each retrieved passage, while quote validation checked the full passage. The validator now rejects more than ten citations and requires each quote to occur within the exact passage text sent to Gemini. A null `quote` can fall back to a valid `exact_quote`. Ten focused tests passed, including an end-to-end service test in which the model attempts to cite an unseen tail.

These checks establish source identity and exact quotation within supplied context. They do **not** prove that every generated claim follows from a quote. Semantic claim review, live Gemini reliability and latency sampling, and cost estimates remain open. No model answer-quality percentage is claimed here.

## Deterministic retrieval evaluation

`tests/retrieval_corpus.json` fixed the thresholds before execution. The isolated benchmark uploaded 14 synthetic documents, replaced an obsolete policy version, and ran 24 calibration answerable questions plus four calibration unanswerable questions. At the original 0.55 similarity floor, both vector and combined retrieval had 1.00 recall at five, but combined precision among returned results (capped at five) was 0.282 and only 0.25 of unanswerable queries returned no evidence. The strongest unrelated match scored 0.613; the weakest labeled answerable source scored 0.672. This motivated a local floor of 0.65. It is a corpus calibration, not a general confidence score.

Eight new answerable and four new unanswerable questions were committed as a holdout before the final run. At 0.65, the complete 32-answerable/eight-unanswerable set measured vector recall 1.00, combined recall 1.00, vector precision among returned results 0.865, combined precision 0.849, and unanswerable empty rate 0.875. Holdout-only combined recall was 1.00, precision 0.812, and empty rate 0.75. The one holdout false source was a Backup Vault passage at similarity 0.658 for a question about payroll encryption keys. The floor was **not** raised again using that holdout.

No unauthorized member or cross-workspace sources appeared in the two restricted probes, and the obsolete policy passage did not appear after version replacement. Vector-only and graph-assisted recall were identical in this corpus; graph-assisted precision was slightly lower. This is evidence against claiming a graph retrieval lift here. The final local run measured vector request p50/p95 of 205/312 ms and graph request p50/p95 of 20/29 ms after warm-up. These are single-user local timings, not production latency or capacity measurements. Full case labels, returned source scores and computed metrics are in `results/retrieval-evaluation.json`; `tests/retrieval_benchmark.py` reproduces the run without calling Gemini.

The corpus tests retrieval and source visibility, **not** semantic answer correctness, citation completeness, prompt-injection resistance of live model output, or model operating cost. The conflicting-policy and injection cases are labeled for retrieval; their generated answers remain unevaluated. Live model evaluation and claim-level review are still required.

## Gemini reliability boundary

The model adapter now makes at most two calls, retrying one 429/5xx or transport failure after 500 ms. Authentication and malformed-response failures stop immediately. Each call has a 15-second timeout, so the worst configured wait is roughly 30.5 seconds. The service records attempt count and validated nonnegative token counts from Gemini's `usageMetadata` when present; absent or malformed counts remain unknown. Four focused unit cases and the 106-test backend unit suite pass. These are simulated failures, not measured live availability.

The isolated API container currently has no `GEMINI_API_KEY`. Therefore live reliability, generation latency, answer quality, semantic grounding and actual token cost are unverified. A future isolated run can compute an approximate paid text cost from recorded input and output tokens and the [official Gemini pricing schedule](https://ai.google.dev/gemini-api/docs/pricing); thinking tokens are included in output billing. Pricing and rate limits must be checked again at that run.

On 16 December 2026, the isolated API process was checked without printing environment values and still reported `gemini_configured=False`. To enable the bounded live evaluation, the user must provide a test-only Gemini key through the ignored root `.env` as `GEMINI_API_KEY=<test key>` and recreate the isolated API container with that environment variable passed through. Do not commit the key or run live evaluation until that configuration is available. The deterministic retrieval findings above remain valid without it.

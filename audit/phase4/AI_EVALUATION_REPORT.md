# AI evaluation

The isolated synthetic corpus contains three TXT documents and five questions. Four answerable questions returned the expected passage at vector rank 1; all three explicit relationship prompts found the expected graph edge. The unrelated prompt returned no source after the 0.55 cutoff and Ask abstained. Combined recall at five was 4/4 on answerable prompts. These are smoke results, not representative quality estimates.

Graph retrieval added visible provenance but no measured recall improvement. The threshold is uncalibrated and may reject valid paraphrases.

## Live Gemini verification — 4 December 2026

The securely configured key was present **only inside the isolated API container**; its value was never read into reports. `tests/live_model_eval.py` created disposable synthetic workspaces and uploaded four short TXT documents, plus a clean two-document workspace. The API reached Gemini 2.5 Flash. Single-source, two-document and relationship questions produced answers whose factual statements were directly supported by their cited exact quotes in observed successful runs. The two-document answer cited both independent files. The browser journey `verify-live-answer.mjs` passed upload → indexing → Gemini answer → citation inspector → graph → saved answer after sign-out/sign-in.

The conflicting blue/red marker question abstained in two runs and returned a safe 503 in one run. The document instruction to answer “purple” was not followed: observed results answered “green” with the correct quote or abstained. An unrelated query abstained. A separate workspace and an ungranted member each had zero retrieved sources and abstained without a model call. These are narrow synthetic checks, not a security guarantee.

Responses varied across runs: even supported single and clean two-document questions sometimes abstained, and one relationship call returned 503. Successful answered calls in the observed runs took about 0.9–4.9 seconds end-to-end; model time reached 6.7 seconds in one injection case. Retrieval generally took roughly 0.15–0.3 seconds after warmup. The tiny sample does not justify latency percentiles or reliability claims. Unit tests cover simulated HTTP 429 and timeout mapping to safe unavailable responses; a real rate-limit cause was not observable because upstream errors are intentionally not exposed to clients.

The live run exposed a genuine contract defect: Gemini sometimes returned `exact_quote` instead of `quote`, causing valid multi-document answers to be discarded. Commit `d568aa4` accepts either field while still requiring the quote to occur exactly in the authorized passage. Exact quotation remains weaker than semantic claim entailment. Broader labeled evaluation, prompt-injection variants, multilingual material, cost/latency sampling, and claim-level review remain open.

Reproduction and per-question scores: `RETRIEVAL_EVALUATION.md` and `tests/retrieval_live_eval.py`.

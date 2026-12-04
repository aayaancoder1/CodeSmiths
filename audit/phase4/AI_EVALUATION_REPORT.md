# AI evaluation

The isolated synthetic corpus contains three TXT documents and five questions. Four answerable questions returned the expected passage at vector rank 1; all three explicit relationship prompts found the expected graph edge. The unrelated prompt returned no source after the 0.55 cutoff and Ask abstained. Combined recall at five was 4/4 on answerable prompts. These are smoke results, not representative quality estimates.

Graph retrieval added visible provenance but no measured recall improvement. The threshold is uncalibrated and may reject valid paraphrases. No live Gemini answer was produced because no external key was provided. Therefore generated answer factuality, citation precision, model prompt-injection resistance, multilingual quality and latency are **not verified**. Exact quote/source-ID validation alone cannot establish grounded claims. Broader labeled evaluation and external-key tests are required before changing this verdict.

Reproduction and per-question scores: `RETRIEVAL_EVALUATION.md` and `tests/retrieval_live_eval.py`.

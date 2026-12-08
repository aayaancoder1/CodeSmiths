# Phase 5 AI evaluation (in progress)

Updated 8 December 2026. Phase 4 measured a three-document/five-question retrieval smoke and a four-document/nine-case live Gemini run. Those samples are too small for quality or reliability claims; see `../phase4/AI_EVALUATION_REPORT.md`.

## Grounding contract regression

The current branch fixes two confirmed validation defects. Previously, the eleventh and later model citations were silently ignored, so an invalid late citation could accompany an `answered` response. The model saw only the first 1,500 characters of each retrieved passage, while quote validation checked the full passage. The validator now rejects more than ten citations and requires each quote to occur within the exact passage text sent to Gemini. A null `quote` can fall back to a valid `exact_quote`. Ten focused tests passed, including an end-to-end service test in which the model attempts to cite an unseen tail.

These checks establish source identity and exact quotation within supplied context. They do **not** prove that every generated claim follows from a quote. A broader labeled synthetic corpus, semantic claim review, vector-only versus graph-assisted comparison, live Gemini reliability and latency sampling, and cost estimates remain open. No new model quality percentage is claimed here.

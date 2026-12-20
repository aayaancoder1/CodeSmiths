# Northstar demonstration questions

All source documents in this directory are fictional. Upload the four `.txt` files to a new isolated workspace and wait for every indexing job to finish before asking. Gemini answers require an optional test key; source search and the graph work without it. Inspect each cited passage rather than treating a fluent answer as proof.

1. **Direct evidence:** When did INC-274 affect customers, and what action ended the incident? Expected sources: incident review; the follow-up independently repeats the timeline.
2. **Across documents:** Which team owns the dependency involved in the Atlas Checkout incident, and what follow-up was assigned to that team? Expected sources: incident review, ownership register, follow-up.
3. **Relationship:** How are Atlas Checkout, Meridian Ledger and Cedar Queue connected? Expected source: ownership register. The graph should display only relationships actually extracted from that file.
4. **Procedure:** What does RB-12 require before closing an incident? Expected source: runbook. The incident review links the incident to RB-12.
5. **Insufficient evidence:** What was the revenue loss from INC-274? Expected behavior: abstain or explicitly state that the documents do not provide a figure.
6. **Missing assignment:** Who owns the customer notification task and when is it due? Expected behavior: state that no owner or due date was recorded; do not invent either.

For an isolation check, register a second synthetic workspace and search for `INC-274`. Its source results and graph should be empty until files are uploaded there. Do not share credentials or use real organizational data.

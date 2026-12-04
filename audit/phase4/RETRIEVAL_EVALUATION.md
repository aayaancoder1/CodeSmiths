# Phase 4 retrieval evaluation

The reproducible synthetic corpus and questions are in `tests/retrieval_live_eval.py`. It ran on 4 December 2026 against the isolated PostgreSQL, Qdrant, Neo4j, API, and worker services. The files describe operations, incident ownership, and a release schedule. Each upload completed indexing before queries ran.

| Question | Expected source | Vector rank 1 | Graph edge found | Combined recall at 5 |
| --- | --- | --- | --- | --- |
| What does Orion depend on? | operations.txt | operations.txt (0.754) | Yes | Yes |
| Which system does Atlas use? | operations.txt | operations.txt (0.719) | Yes | Yes |
| Who owns Incident Register? | incident.txt | incident.txt (0.776) | Yes | Yes |
| What does the release schedule require? | release.txt | release.txt (0.690) | No explicit relation | Yes |
| Unrelated random topic | No source | No source after cutoff | No edge | API abstained |

Vector top-1 accuracy was 4/4 on answerable questions. Graph found the expected source for all three explicit relationship questions; it had no relevant edge for the release question. Combined recall at 5 was 4/4. This corpus does **not** demonstrate a recall improvement from graph assistance, though graph traversal adds inspectable relationship provenance. Before the 0.55 similarity cutoff, the unrelated query returned operations.txt at 0.467. After the cutoff, source search returned no passage and `/api/ask` abstained without using a model key.

This is a five-question smoke evaluation, not a production quality benchmark. The threshold is heuristic and could suppress valid paraphrases. No live Gemini answer, claim entailment, multilingual retrieval, or adversarial prompt injection performance was measured. Expand the labeled corpus and tune the threshold before treating these numbers as representative.

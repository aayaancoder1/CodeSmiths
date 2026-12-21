# CodeSmiths: rebuilding a hackathon GraphRAG demo into an evidence workspace

CodeSmiths began as a team hackathon project exploring organizational questions across documents and a graph. The original repository contained useful parser, chunker, metadata, connector and agent modules, plus real Qdrant, Neo4j and Gemini adapters. Its shipped experience was a narrower four-route demo, and the modules did not form a reliable, secure upload-to-answer path. The Phase 1 audit scored production fitness **26/100** using architecture 20%, AI engineering 20%, UI/UX 20%, security 25% and production engineering 15%. That was an assessment of deployment fitness, not of the original team's learning or hackathon work. See `audit/phase1/AUDIT_REPORT.md` for the evidence and original rubric.

## Product and design direction

The redesign centered on a question that an employee can investigate: what do our documents say, which passage supports an answer, and how are the named systems related? The Evidence Ledger identity treats source passages as first-class interface content. The account-free tour uses static, labeled synthetic examples. The signed-in workspace exposes actual upload, indexing status, source search, optional generated answers, citations, graph exploration, permissions and saved history. Both light and dark themes were designed rather than inverted; the application adapts navigation and document/answer layouts to mobile widths. The Phase 6 visual review checked 20 rendered screens; selected axe checks found no violations and none had horizontal overflow. These are selected-route findings, not a comprehensive accessibility certification.

## Engineering choices

The rebuild kept the useful parser/chunker/repository boundaries but connected them to one active FastAPI path. PostgreSQL owns tenant identity, sessions, ACLs, document versions, chunks, durable jobs and conversations. A worker claims committed jobs with a lease, embeds passages locally into Qdrant and extracts explicit, provenance-bearing relationships into Neo4j. Redis holds transient rate limits and heartbeat state. Retrieval treats Qdrant and Neo4j as candidate sources and rechecks every passage against active PostgreSQL versions and document permissions. Gemini 2.5 Flash is optional; missing evidence abstains before a model call, and missing provider access leaves source search available. Exact quote validation rejects unknown or fabricated citations, while the system still acknowledges that a valid quote does not prove semantic entailment.

The graph extractor deliberately recognizes explicit statements such as “Atlas Checkout depends on Meridian Ledger.” It records quote and source offsets. This trades coverage for inspectability. The 40-question Phase 5 synthetic retrieval corpus measured **1.00 recall at five** for both vector-only and combined retrieval; combined precision was slightly lower. The project therefore does not claim measured GraphRAG retrieval improvement. The graph remains valuable for inspectable relationship navigation. See `audit/phase5/AI_EVALUATION_REPORT.md` for calibration, holdout labels and limits.

## Security repair

Phase 1 identified caller-controlled tenant identity, unscoped graph access, weak upload authorization, vector point collision risk and an interface that implied login without secure backend identity. The current path derives identity from revocable sessions, checks document ACLs on upload and retrieval, scopes vector and graph data to tenants, and revalidates saved citation visibility after revocation. Auth rate limits, one-use invitations, password change, session rotation, upload validation, private service networks and hosted secret/image scans add layers. The Phase 6 Northstar probe uploaded four fictional documents in one workspace and observed zero source hits and an empty graph in a second. That live probe supports a specific isolation claim; the regression suite and security review provide broader but still bounded evidence.

## Performance and reliability evidence

The worker originally spent 40.355 seconds embedding 193 chunks from one 155 KB repeated-text document, although only two chunk texts were distinct. Embedding each distinct text once reduced that stage to 0.361 seconds in a subsequent run and a comparable end-to-end job from 50.11 to 10.33 seconds. Warm-cache and environment effects also changed, so the whole-job difference cannot be attributed solely to the code change. A 178.9 KB document with 209 distinct chunks still took 32.58 seconds, with 30.589 seconds in embedding. A one-versus-two-worker local comparison improved one four-job run by about 21% and another by about 8%; it did not prove linear scaling. See `audit/phase5/PERFORMANCE_BENCHMARKS.md`.

The isolated staging stack verified locally trusted HTTPS, authenticated browser journeys, service outage/recovery behavior and a cold seven-volume restore/rollback with matching synthetic fingerprints. Both freshly built runtime images passed hosted fixable-high vulnerability gates after the frontend Caddy runtime was rebuilt with locked, patched Go dependencies. These are meaningful release controls, but local staging does not establish public certificate trust, managed secrets, offsite backup, sustained capacity or an approved operating environment.

## Evaluation and limits

Phase 5 hosted CI on PR #53 passed six jobs, including 164 backend tests. The selected live-model review sent nine synthetic questions, made seven actual Gemini calls, and manually found seven factual claims supported by seven exact citations. Three selected cases abstained, including conflict and insufficient-evidence cases; no cross-workspace source was observed. The run used 1,466 reported total tokens. Phase 6 made one additional live answer request on the Northstar incident and inspected one exact quote. None of these small samples establish general accuracy, injection resistance, cost or availability under load.

The Phase 5 weighted score was **69/100**. Phase 6 primarily improves product presentation, truthful demo copy, reproducible synthetic demonstration and documentation. It does not remove public-release blockers: no approved host/domain/public TLS, managed production secrets, target-specific backup/alerting, verified forgotten-password recovery or real-data deployment validation. A restricted synthetic portfolio demo in the isolated access-controlled staging environment is the supported use. Public or real-data deployment needs a separate approved release decision.

## Lessons

1. A module is not a product capability until a user journey reaches it, a backend contract supports it and failure states are honest.
2. Indexing status and source inspection are product features: they show when evidence is actually available and let users challenge an answer.
3. Derived indexes help discovery, but authorization must remain tied to authoritative identity, ACL and active versions.
4. Exact quotes are stronger than document-name citations, yet semantic grounding remains a separate evaluation problem.
5. Performance comparisons need denominators and cold/warm context; a fast synthetic repeat is not a production capacity forecast.
6. A credible flagship portfolio demonstration can be compelling with fictional data and explicit limits; it need not claim enterprise readiness.

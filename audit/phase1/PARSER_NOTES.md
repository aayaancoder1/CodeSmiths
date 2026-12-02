# Parser Agent assessment

Static inspection only; no external resources contacted and no end-to-end claims made.

## Current flow and reusable engineering

`POST /documents/upload` reads bytes, normalizes a ConnectorDocument, invokes IngestionService, grants creator ACL and commits. Ingestion resolves existing documents by tenant/source/title, parses text, compares active text hashes, creates versions and chunks, maps connector ACLs, records audit and publishes Redis event. PostgreSQL models retain raw text and character offsets. Parser factory and connector interfaces provide useful seams. PDF uses pypdf; DOCX extracts paragraphs and tables; text supports UTF-8 then cp1252. Versioning, hashes and typed models are worth preserving.

## Findings

| Severity | Finding | Evidence | Implication / action |
|---|---|---|---|
| High | Same-title upload can overwrite existing document without write ACL and grant uploader admin | `backend/app/services/ingestion.py:35-73`; `backend/app/api/documents.py:53-63` | Matching ignores source_id and uploader authorization. Use immutable connector identity and authorize updates before mutation. Static confirmed path; exploit not executed. |
| High | Upload response accesses lazy versions then awaits an ORM object | `backend/app/api/documents.py:65-68` | After commit, lazy relationship access can raise MissingGreenlet; if populated, awaiting DocumentVersion raises TypeError. DB commit already happened, so client may see failure despite ingestion. Remove this dead intermediate read in remediation and add transaction/response regression test. |
| High | Unbounded in-memory upload and synchronous parsing in async request | `backend/app/api/documents.py:39`; `backend/app/services/ingestion.py:56-57,77-78` | File size/type/page/expansion limits absent in path; malicious or large documents can consume worker memory/CPU. Queue bounded parsing and validate content. |
| High | Events published before database commit; non-durable Pub/Sub | `backend/app/services/ingestion.py:169-179`; `backend/app/api/documents.py:65`; `backend/app/events/publisher.py:55-63` | Consumer can observe missing/uncommitted state; disconnected consumers lose events. Transactional outbox with durable consumer acknowledgments needed. |
| High | Group ACL mapping references undefined select | `backend/app/services/ingestion.py:148` (imports 1-15 omit select) | Group-permission ingestion fails with NameError. Branch coverage required. |
| Medium | Metadata mostly discarded | `backend/app/metadata/extractor.py:83-94`; `backend/app/services/ingestion.py:93-103` | Author, inferred title, tags, language, source dates and custom metadata not persisted here; only word_count survives. Language always en (extractor:91). |
| Medium | Original binary storage is only a claimed path | `backend/app/connectors/file_upload.py:46-52`; ingestion:102 | Connector returns uploads/filename but does not write bytes; versions keep parsed raw_text. Do not promise original download/backup. |
| Medium | Sync continues after DB failures without per-document rollback/savepoint | `backend/app/services/ingestion.py:208-217` | Session can remain failed; subsequent documents fail and partial state can be misleading. Use explicit transaction boundaries. |
| Medium | PDF partial extraction silently skips failed pages | `backend/app/parser/pdf.py:19-27` | Returns incomplete/empty text as success; no OCR, page provenance or warning payload. Add extraction quality and unsupported scan states. |
| Medium | DOCX reading order lost | `backend/app/parser/docx.py:18-27` | All paragraphs precede all tables, regardless of original ordering; headers/footers/images not extracted. Preserve block order and state limitations. |
| Medium | List documents only tenant filtered, not per-document ACL | `backend/app/services/document.py:60-66` | Restricted titles/metadata can be enumerated within tenant. Permission-aware listing required. |
| Low | Unused content hash and filename heuristic | `backend/app/services/ingestion.py:39,46` | Binary hash computed but unused; renamed objects duplicate and unrelated same-title documents merge. |

## Feature classification

| Feature | Status | Basis |
|---|---|---|
| UTF-8/cp1252 text extraction | Unverified end-to-end | Implemented with unit tests; not executed by this agent |
| PDF extraction | Partially working (static capability) | Real pypdf extraction but no OCR/quality reporting; runtime unverified |
| DOCX extraction | Partially working (static capability) | Paragraphs/tables supported, ordering/provenance limited; runtime unverified |
| Upload and versioned ingestion | Broken by static inspection | Response defect and group ACL branch defect above; live reproduction pending |
| Binary backup/download | Unimplemented in inspected flow | storage_path is metadata only |
| Metadata enrichment | Partially working (static capability) | Heuristics compute payload; persistence largely absent |
| Incremental version detection | Unverified | Text hash path implemented, transactional concurrency untested |
| Downstream indexing delivery | Unverified | Publication implemented; delivery/consumer integration needs separate review |

## Test assessment

`backend/tests/test_parsers.py:19-116` tests text decoding and factory selection; no actual PDF or DOCX extraction fixtures. Header claims undecodable-content coverage, but no such test appears. `backend/tests/conftest.py` imports full app and provides mock DB/repositories; full application imports can block otherwise isolated parser tests. Add malformed/encrypted/scanned PDFs, DOCX tables in sequence, Unicode encodings, unsupported binary rejection, empty text handling, same-title authorization and upload response tests. No integration test was run by this agent; root runtime audit owns execution.

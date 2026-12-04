# Phase 4 frontend integration verification

## Implemented

- Local registration/sign-in using the real bearer API contract. Token is memory-only and never persisted to local/session storage; refresh requires sign-in again.
- Signed-in identity and workspace name in navigation. Private document/Ask components unmount on sign-out or authentication expiry.
- Document catalog and multipart PDF/TXT/Markdown upload with 10 MB client validation (server remains authoritative). Upload confirmation explicitly distinguishes pending indexing from searchable readiness.
- Five-second job-status refresh while the document page is visible; latest 100 document/job records labeled accurately.
- ACL-scoped source search with original passages and character offsets.
- Owner-private saved conversations, new inquiry creation, ordered history, load-more messages, confirmed deletion, and message creation through server generation.
- Network retry reuses the same request UUID to prevent duplicate message pairs. Private data is not sent to the public demo.
- Evidence inspector shows exact quote, containing passage and offsets; explains that textual quote matching is not independent claim verification. Keyboard focus containment, Escape dismissal and trigger-focus restoration.

## Verification

`npm run lint`: pass. `npm run build -- --outDir audit/phase4/build`: pass; only stale Browserslist dataset advisory.

`node audit/phase4/verify-frontend.mjs`: pass using **mocked API contracts**, not live backend. Checks bearer propagation, upload pending state, source passage display, sign-out clearing private content, and horizontal overflow.

`node audit/phase4/verify-chat.mjs`: pass using **mocked API contracts**. Checks create, failed message response, same-ID retry, grounded citation inspector, confirmed deletion, and Escape focus restoration.

Both suites capture light/dark at 1440, 768, 390 and 320 px under `audit/phase4/screenshots`. Desktop and mobile captures visually inspected. Chromium executable required an unsandboxed launch; a Vite server outside sandbox networking was needed for browser reachability. Public server bound only to loopback. Tests use synthetic fixtures.

## Design review (Impeccable + Emil Kowalski)

| Before | After | Why |
| --- | --- | --- |
| Demo entry only; no account action | Labeled sign-in/create-workspace form, preserving editorial identity | Makes real access explicit without implying demo authentication |
| Upload and live catalog unavailable | Real server upload, pending/failed/completed job states and passage search | Separates upload acceptance from indexing readiness |
| Inquiries disappear on page leave | Server-owned saved inquiries with truthful persistence copy | Aligns UI promise with actual storage |
| Source IDs alone | Quote and containing passage inspector | Makes evidence inspectable and states verification limits |
| Drawer without complete keyboard handling | Focus containment, Escape, return focus | Preserves keyboard workflow and reduces invisible interaction errors |

## Remaining limitations

`node audit/phase4/verify-live-frontend.mjs` passed against the isolated PostgreSQL, Redis, Qdrant, Neo4j, API and worker stack. It registered a synthetic account, confirmed an evidence-free abstention, uploaded two source files, observed completed indexing, searched a real passage, inspected an extracted Atlas → Apollo relationship with its source quote, received an honest 503 when asking a source-backed question without a model key, and recovered saved history after sign-out and sign-in. Actual rendered screenshots are `live-documents.png`, `live-graph.png`, and `live-conversation.png` in `screenshots/`.

Live Gemini generation remains unverified because no local test API key is configured. The catalog and conversation index show bounded latest records; full catalog pagination and conversation-index pagination are not implemented (message pagination is). Memory-only authentication intentionally requires sign-in after full refresh.

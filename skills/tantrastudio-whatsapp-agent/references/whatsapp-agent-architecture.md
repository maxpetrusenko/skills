# WhatsApp agent architecture, API routing & intent gating

> Moved verbatim out of SKILL.md in the 2026-09-10 size split (SKILL.md was 109,289 chars). Content is unchanged.

## CRITICAL: server.js intercepts all API routes

`server.js` (the production entry, `CMD ["node", "server.js"]`) has a custom `api()` handler that catches **every** `/api/*` and `/webhooks/*` request BEFORE the Next.js handler:

```js
if (path.startsWith('/api/') || path.startsWith('/webhooks/')) return await api(req, res, url, path);
```

Consequences:
- Editing `app/api/**/route.js` alone has **NO effect in production** (and even in `next dev` via server.js). Every API change must be mirrored in `server.js`'s `api()` function. The `app/api/*` files are only used if the app runs as standalone Next.js without server.js.
- The Dockerfile `next build` compiles `app/api/*` too, so those files must still be valid — keep both copies in sync.
- `server.js` has its own `Store` instance (`new Store(config.dataFile)` at top); `app/api/_studio.js` has a separate cached `getStore()` singleton. Same data file/backend, different instances.

## Anti-spam + intent gating (implemented 2026-08-07, commit 5d2a9df)

Three mark-and-gate layers on the WhatsApp inbound path (never delete, never hard-block a real client):

1. **Per-number rate limiter** — in-memory sliding window (default 15 msgs/min, `rateLimitMax`/`rateLimitWindowMs` env-tunable). Exceeded → no draft, no auto-reply, thread flagged `rate-limited`; owner still sees it. In-memory only, resets on restart (acceptable for flood protection).
2. **Intent gate** — before the auto-reply fallback fires on a NEW thread: minimum length (`intentMinLength`), not purely a URL, and contains a booking-intent keyword (`DEFAULT_INTENT_KEYWORDS`: book/session/appointment/price/massage/tantra/couples/90-minute/reset/treatment/practitioner/slot/inquiry/when/today/tomorrow…) OR the thread has existing client history (`intentFollowUpMinInbound`). Fail → draft marked `autoReplySkipped: 'no-intent'`, sits pending for owner. The store-level candidate filter excludes `autoReplySkipped` so even a stale timestamp can never fire; server.js tick + lazy GET checks + app/api copies all call the same store method, so the guard is global.
3. **Spam heuristics** — URL-flood (>95% URL chars), repeated identical message within window, gibberish (low word/len ratio) → soft flag `maybeSpam` / `thread.spamFlags` via `store.flagInbound` for owner review.

Files: `src/intent-gate.js` (pure, config-injected functions — unit-testable without Store), `src/store.js` (`flagInbound`, `autoReplySkipped` exclusion), `server.js` (wires limiter + gate + flags in the webhook handler; logs `[inbound-gate] rateLimit=… keywords=…` at boot), `tests/intent-gate.test.js` (15 tests incl. regressions: normal auto-send, owner-replied, website-channel, flagInbound dedupe). Full knob list + design: `docs/anti-spam-intent-gate.md` (in repo).

Behavioral consequence (intended): lead-routed "hi there" from a fresh thread no longer auto-fires the booking-link automation — it becomes a pending draft for owner approval. Keyworded or follow-up messages behave as before.

## WhatsApp agent architecture

- Inbound: Meta webhook `POST /webhooks/whatsapp` → `verifyMetaSignature` → `handleInboundWhatsApp(payload)`.
- `handleInboundWhatsApp` calls `store.upsertInboundMessage(...)` (creates client/thread/message, `channel: 'whatsapp'`) then creates a draft via `makeDraftForThread` or `createLeadAutomationDraft` (lead-routing path builds a booking link).
- Drafts are approval-first: status `pending` → owner approves via `POST /api/drafts/:id/approve` → `sendWhatsAppText` + `store.approveDraft` (marks `sent`, records message provider `'agent-approved'`).
- Manual send: `POST /api/messages` → `addOutgoingMessage(..., 'manual', ...)`.
- `src/whatsapp.js` `sendWhatsAppText(to, body)` calls Meta Cloud API and **respects `config.whatsAppSendMode`**: anything other than `'live'` returns `{ mode: 'dry-run', sent: false }` without sending. Default is dry-run.
- `src/agent.js`: `generateDraft` (latestInbound/chooseStyle/fallbackDraft/buildInstructions/openaiDraft). `buildInstructions` says "owner must confirm before sending" — update that wording if the approval model changes.
- Env convention (`src/config.js` `env()` helper): `TANTRA_STUDIO_<KEY>` wins, then bare `<KEY>`. e.g. `TANTRA_STUDIO_WHATSAPP_SEND_MODE` or `WHATSAPP_SEND_MODE`. Note `whatsAppPhoneNumberId` is a Meta numeric ID, NOT a phone number — never compare it to thread phone numbers.
- Store persistence: `src/store.js` `Store` class — `ensureLoaded()`/`save()`/`flush()`, arrays `data.messages/threads/drafts/clients`, backend is Postgres or Supabase or local JSON (`DATA_FILE`). `saveLocal()` writes temp+rename.

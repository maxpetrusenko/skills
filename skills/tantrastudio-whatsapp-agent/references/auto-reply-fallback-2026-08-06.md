# Auto-reply fallback implementation (2026-08-06)

Goal (Max): when a new inbound WhatsApp message arrives and the owner does not approve/reply within
5 minutes, the agent auto-sends a reply inside the 5–10 minute window after the inbound.

Converts the agent from approval-first to approval-with-auto-fallback. Implemented and unit-tested
in isolation; commit/push/Coolify deploy steps were pending at session end.

## Files changed (8)

- `src/config.js` — added `autoReplyAfterMs` (env `TANTRA_STUDIO_AUTO_REPLY_AFTER_MS` or `AUTO_REPLY_AFTER_MS`, default 300000) and `autoReplyHardCapMs` (default 600000).
- `src/store.js` — new methods: `scheduleDraftAutoReply(draft, messages)`, `markDraftAutoSent(id, sendResult)`, `ownerRepliedAfter(threadId, inboundTimestamp)`, `checkAndAutoSendPendingDrafts({ sendFn })`; double-send guard added to `approveDraft`.
- `server.js` (LIVE path) — `makeDraftForThread` + `createLeadAutomationDraft` call `scheduleDraftAutoReply`; new `checkAndAutoSendDrafts()` helper; GET `/api/bootstrap`, `/api/threads`, `/api/threads/:id`, `/api/approvals` fire it; approve endpoint double-send guard; background 30s `setInterval(...).unref()` tick at startup.
- `app/api/threads/[id]/drafts/route.js`, `app/api/threads/route.js`, `app/api/threads/[id]/route.js`, `app/api/approvals/route.js`, `app/api/drafts/[id]/approve/route.js` — same checks/guards for standalone-Next.js mode (NOT the live path; see SKILL.md server.js gotcha).

## Scheduling rule

- Anchor to the LATEST inbound message timestamp on the thread, not draft-creation time.
- Window: `[inbound + autoReplyAfterMs, inbound + autoReplyHardCapMs]`.
- Pick a random point inside the window (jitter so replies aren't machine-predictable), floored at `now + 15s`.
- If `windowEnd <= now` (stale inbound), do NOT schedule — owner handles it; no auto-reply to old messages.

## Auto-send guards (each candidate draft must pass all)

1. `draft.status === 'pending'` AND `draft.scheduledAutoSendAt` set AND `now >= scheduledAutoSendAt`.
2. Thread `channel === 'whatsapp'` (or unset) and has `thread.phone` — website threads never auto-send.
3. No owner reply after inbound: `ownerRepliedAfter` = any outbound message with provider `'agent-approved'` or `'manual'` newer than the inbound timestamp. If present → mark draft `owner-replied`, skip.
4. Send via injected `sendFn` (= `sendWhatsAppText`, so `whatsAppSendMode !== 'live'` → dry-run return, no API call).
5. Success: `markDraftAutoSent` (status `auto-sent`, `sentAt`, `sendResult`) + `addOutgoingMessage(threadId, text, 'auto', sendResult)` so the thread UI shows it as direction `out`.
6. Failure: status `auto-send-failed` + `autoSendError` (no retry loop).

## Loop prevention

- `auto`-provider outbound never matches `ownerRepliedAfter` (only `agent-approved`/`manual`), and it never creates a new draft, so no auto-reply to the auto-reply.
- Only `pending` drafts are candidates; `auto-sent`/`sent`/`rejected`/`auto-send-failed`/`owner-replied` are excluded on the next tick.
- Double-send guard in approve routes: check `draft.status === 'auto-sent' || 'sent'` BEFORE `sendWhatsAppText`, respond `{ alreadySent: true, ... }` and only record the message.

## Reliability mechanism

Lazy checks on GET routes cover the "UI is open/polling" case; the 30s `setInterval` tick in
server.js covers the "nobody is looking at the UI" case. `.unref()` keeps it from blocking shutdown.
The tick + GET checks both call the same `checkAndAutoSendDrafts()` helper.

## Isolated store test recipe (used to verify)

```js
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Store } from './src/store.js';

const store = new Store(join(mkdtempSync(join(tmpdir(), 'ts-')), 'store.json'));
await store.ensureLoaded();
// wipe seed: store.data.messages = []; store.data.drafts = []; store.data.threads = []; store.data.clients = [];
// push synthetic client/thread/message/draft, then call store.scheduleDraftAutoReply(draft, [msg])
// and store.checkAndAutoSendPendingDrafts({ sendFn: async (to,text) => ({ mode: 'dry-run', sent: false }) })
// assert: window [5min,10min], status transitions, no double-send, owner-replied skip.
```

Run with `node --env-file-if-exists=.env.local ./test.tmp.mjs` from the repo root (temp files must
be inside the repo so relative `./src/store.js` import resolves — /tmp breaks ESM resolution).

## Test cases that must pass

- Schedule lands in [afterMs, hardCapMs] relative to inbound timestamp.
- Website-channel thread → skipped, draft stays `pending`.
- Due draft → sent once, status `auto-sent`, one outbound message with provider `auto`.
- Unscheduled legacy draft → untouched (stays `pending`).
- Approve after auto-send → `alreadySent`, no second WhatsApp call.
- Owner `manual`/`agent-approved` reply after inbound → draft `owner-replied`, no send.
- Re-run of check on `auto-sent` draft → no re-send (no loop).


<!-- === moved verbatim from SKILL.md, 2026-09-10 size split === -->

## Auto-reply fallback (approval + timeout) — implemented 2026-08-06

Pattern: schedule a `scheduledAutoSendAt` timestamp on each pending draft anchored to the latest inbound message; a 30s background `setInterval` tick in `server.js` plus lazy checks on GET routes (`/api/threads`, `/api/threads/:id`, `/api/approvals`, `/api/bootstrap`) fire it when the window passes. Key design points:

- Env: `AUTO_REPLY_AFTER_MS` (default 300000 = 5 min), `AUTO_REPLY_HARD_CAP_MS` (default 600000 = 10 min). Window is `[inbound + after, inbound + hardCap]`; random point inside (jitter), floored 15s in future, never fires for stale windows (`windowEnd <= now` → no schedule).
- `store.scheduleDraftAutoReply(draft, messages)` sets `inboundTimestamp` + `scheduledAutoSendAt` on the draft before `addDraft`.
- `store.checkAndAutoSendPendingDrafts({ sendFn })` processes candidates; `sendFn` is `sendWhatsAppText` (so dry-run honors send mode). Guards:
  - only `channel === 'whatsapp'` threads with a phone (never website threads);
  - skip + mark `owner-replied` if an owner message (`provider` `'agent-approved'` or `'manual'`) exists after the inbound timestamp (`ownerRepliedAfter`);
  - on success: `markDraftAutoSent` (status `auto-sent`) + `addOutgoingMessage(..., 'auto', sendResult)` so it shows in the thread UI;
  - on failure: status `auto-send-failed` + `autoSendError`.
- Double-send guard: approve routes check `draft.status === 'auto-sent' || 'sent'` BEFORE calling `sendWhatsAppText` and return `alreadySent: true`; `approveDraft` in store.js also guards.
- No loops: only `pending` drafts with a scheduled time are candidates; `auto`-provider outbound never retriggers.
- Tick uses `.unref()` so it never blocks shutdown.
- Full design + test recipe: `references/auto-reply-fallback-2026-08-06.md`.

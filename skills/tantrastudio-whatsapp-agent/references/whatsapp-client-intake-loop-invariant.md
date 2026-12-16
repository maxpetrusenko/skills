# WhatsApp client-intake loop invariant

File: `src/whatsapp-intake-flow.js`. Tested in `tests/whatsapp-intake-flow.test.mjs`.

## Rule

`buildClientIntakeReply` is a **strict forward-only state machine**. Every question is asked **at most once** (`askedCounts[qid]`). The agent must never emit the same outgoing copy twice and must never loop forever.

- `nextClientQuestion(profile)` is a **pure** "next missing field" function. It must NOT contain loop/escape logic. All termination and at-most-once behavior lives in `buildClientIntakeReply` / `askQuestion`.
- `isClientIntakeComplete` and `nextClientQuestion` must **agree** on "complete". `isClientIntakeComplete` requires `practitionerCount` when `couple === true` — a rich single message can set `couple=true` and every other field via `extractAll`, leaving `practitionerCount` null. Without that guard the funnel wrongly `skip`s instead of asking the couple count (regression: rich-couple test).
- Escape when a question is already asked but still empty: `location` accepts the reply as the place given; any other field hands off to `skip` (generic drafting). **Never emit the "we have everything" completion line while a field is still empty** (regression: non-location skip-not-fake-complete test).
- **Do not re-ask a stuck question.** Re-asking is how a forever loop or a duplicate message leaks in. The correct forward move is always: advance the profile, hand off to `skip`, or `complete`.
- Repeating the scope boundary text is acceptable (it answers a genuinely new out-of-scope question) — but do NOT store `'scope_boundary'` in `clientIntake.lastQuestionId`, because it flips `hasClientBookingIntent` true on the next non-booking message.

## Location: accept the city, never gate it

- The goal is **the city**, not a part of it. `extractCity` already returns just the city token from "part of city" phrasing ("Ubud center", "north of Ubud", "near the market in Ubud" → `Ubud`). Prefer it.
- A location that is **not** in the `CITIES` whitelist is valid. Do NOT reject it, loop on it, or hand off to `skip`/human merely because the city is unrecognised. The whitelist is an extraction heuristic, not an eligibility gate — this is a deliberate product decision; matching works for any named city (see `tantrastudio-bookings` → `references/location-and-practitioner-matching.md`).
- The literal-escape (`profile.location = clean(latest)`) stores the raw reply when no city token is found. Leaving it permissive is correct. It does not break matching, because the matcher re-extracts location from the raw message text rather than reading the stored profile field.

## Test pitfall: a mock store that returns a null thread no-ops persistence

- `updateClientIntakeState` early-returns when `store.getThread(id).thread` is falsy. A hand-rolled mock that returns `{ thread: null }` for an unknown id therefore makes every write a silent no-op and every turn look like a fresh funnel.
- The mock must auto-create and return a live thread object per id, mirroring the real store: `getThread: id => { let t = m.get(id); if (!t) { t = { data: {} }; m.set(id, t); } return { thread: t }; }`.
- Symptom: `getClientIntakeState` returns `undefined` after a turn that should have persisted, and no field ever advances. Fix the mock before diagnosing the flow.

## Why

A 3-ask cap is not enough: it still emits the same copy up to 3x (a "same message twice" bug) and the owner/agent can still wedge. At-most-once + forward-only guarantees both invariants structurally.

## Lane parity (the website concierge differs — on purpose)

- This file's at-most-once rule governs the WHATSAPP lane (`src/whatsapp-intake-flow.js`). The WEBSITE lane (`src/public-concierge-flow.js`) is the same class of rule with a different cap: at most TWO asks per question id with a re-worded second ask, plus duplicate-inbound freezing and a per-field validated literal escape (SKILL.md rule 9d, `tantrastudio-concierge` → `references/concierge-chat.md`).
- Do not "unify" the two by loosening either one. The WhatsApp lane can afford strict at-most-once because its extractors run over the whole thread; the website lane's extractors are per-message and can fail to recognise a real answer, which is exactly why it needs a literal escape — and why that escape must be validated per field (raw text accepted as the service field lands in customer-facing copy as a hallucinated session name).

## Rule 9d terminals (2026-09-11) — the escapes are handoffs, not dead ends

The at-most-once rule survives, but every escape now terminates as a rule 9d
terminal reply carrying `summary` + `whatsappUrl` + `handoffStatus:
'summary_ready'` (built via `Concierge.buildPublicHandoff`), never a bare
`{kind:'skip'}` dead end:

- `complete` turn → `COMPLETION_TEXT` ("…We are looking for a suitable
  practitioner for you…") + the three handoff fields, `status: 'complete'`.
- stuck field (the pending question's value still empty after the escape) →
  `ESCALATION_TEXT` + the three handoff fields, `questionId: 'handoff'`,
  `status: 'handoff'`.
- duplicate inbound (same normalized text as the visitor's previous inbound) →
  `DUPLICATE_TEXT`, no extraction run, profile untouched, `status: 'handoff'`.
- `TERMINAL_STATUSES = {complete, handoff}`: once terminal, later turns return
  `skip` so no question is ever re-asked and no reply is re-emitted.

Ask cap: the WA lane still asks each question id exactly ONCE (stricter than the
website lane's two, per the parity rule above), so the "never more than twice"
branch of SKILL rule 9d(a) holds and the escalation path is the rule 9d
terminal. Do not add a second ask here to "match" the website lane.

E2E proof: `tests/wa-intake-e2e.test.mjs` (`node --test
tests/wa-intake-e2e.test.mjs`) drives the real module through a real `Store`
with webhook-style inbound payloads — all-info → looking-for-someone handoff;
incomplete → targeted follow-ups then the handoff on the last required field;
ask cap + escalation; duplicate inbound freeze; no raw-text capture
("tantra ubud today" never becomes `profile.service`); and parity with the live
cadence-gate S1 script. `pnpm test` must stay green (237 tests).

## Tests

- REG: rich single couple message asks `practitioner_count` instead of `skip`.
- REG: unknown-city location does not loop — first re-answer accepted as literal, never repeats copy.
- REG: non-location stuck question falls through to `skip`, never fake-completes.
- INVARIANT: no repeated outgoing copy and no loop across happy + adversarial traffic.
- E2E: `tests/wa-intake-e2e.test.mjs` — rule 9d inquiry-handling contract (dialog transcripts in the output).

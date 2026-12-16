# Intro → handoff → booking funnel

The intro system answers one question: did a client we sent to a practitioner actually get served, and where did it break? Everything below is the durable map.

## Two different "referral" systems — do not conflate them

| System | Module | Meaning |
|---|---|---|
| Practitioner referral program | `src/referrals.js` | A practitioner invites another practitioner and earns credits when the referee delivers a first real session |
| Client intros (handoffs) | `src/intros.js`, `src/store-intros.js` | A client is handed to a practitioner; the funnel from sent → acknowledged → booked |

A change to one must not be reasoned about as if it were the other.

## Statuses and the single writer

The reducer in `src/intros.js` owns the state machine (`INTRO_STATUSES`, `TERMINAL_STATUSES`, per-transition guards). Nothing mutates an intro directly:

- `POST /api/intros/<id>/signal` → `app/api/intros/data.js:applyIntroSignalResponse` → `store.applyIntroSignal` → pure reducer.
- The only UI that posts signals is the CRM pipeline board, `components/dashboard/pipeline-client.tsx` (mark booked / ack / outcome).
- **There is no automatic producer of signals anywhere in the app.** If nothing POSTs, the intro does not move. Assume that when a funnel looks frozen it is because nobody wrote.

## Timestamps the reducer already writes (all set-once)

`sentAt`, `practitionerAckAt`, `practitionerAckSource`, `clientFirstReplyAt`, `practitionerFirstReplyAt`, `dateProposedAt`, `bookedAt`, `bookingId`, `sessionStartAt`, `completedAt`, `closedAt`, plus `outcome` / `outcomeReason` / `outcomeSource` and the deadline fields (`practitionerAckDueAt`, `clientReplyDueAt`, `bookingDueAt`) computed by `src/intro-sla.js`.

Set-once is what makes a derived stage safe to poll: it cannot move backwards, so an edge fires at most once per intro.

## Derived handoff stage — `src/intro-handoff.js`

`handoffState(intro)` returns `{stage, handedOffAt, handedOffSource, bookingConfirmedAt, inferredHandoff}` with stages ranked `not_sent → awaiting_practitioner → handed_off → booking_unverified → booking_confirmed`, plus `failed`.

Resolution order (order matters):
1. `closed` (closedAt, or cancelled/no_show/redirected) **and no `bookedAt`** → `failed`.
2. `bookedAt` **and** a booking reference (`bookingId` or `sessionStartAt`) → `booking_confirmed` — even if the session was later cancelled, because the handoff itself worked.
3. `status === 'booked'` with `bookedAt` but no reference → `booking_unverified` (the practitioner claims a date nothing backs).
4. `practitionerAckAt`, or a status only reachable after engagement (`conversing`, `date_proposed`, `booked`, `completed`, `reviewed`) → `handed_off`, with `inferredHandoff` true when the ack timestamp is missing.
5. `created` → `not_sent`; anything else → `awaiting_practitioner`.

`handoffTransition(before, after)` returns `'handed_off' | 'booking_confirmed' | null`; `store.applyIntroSignal` uses it to emit `intro.handed_off` and `intro.booking_confirmed` audit rows exactly once.

## Provenance: a reply is not a confirmation

`practitionerAckAt` alone cannot distinguish "the practitioner replied" from "the practitioner said yes". `practitionerAckSource` records `practitioner_message` (weaker), `practitioner_confirmed` (explicit), or `max_manual`. `onAck` rejects an unknown source with `unknown_ack_source` rather than defaulting, and legacy rows read as `legacy_unknown`. When the business question is "did the practitioner accept the client", read `handedOffSource`, not just the timestamp.

## The gap that made "successful handoff" unmeasurable

`src/db/schema.js` declares `sessions.parent_intro_id` and **nothing ever wrote it**. With no booking→intro link, an intro could only reach `booking_confirmed` if a human clicked through the pipeline board, so the metric measured clicking discipline.

Fix: `src/intro-booking-link.js:linkSessionToIntro(store, session)`:

- fires from `POST /api/sessions`, `PATCH /api/sessions/:id`, and `POST /api/sessions/:id/complete` (the complete path also backfills sessions created before the link existed);
- only for session statuses `held | booked | confirmed | completed` — a `requested` session is a booking-link request, not a booking;
- links only when **exactly one** intro in `acknowledged | conversing | date_proposed` matches `clientId + practitionerId`, sending `{type:'booked', bookingId: session.id, sessionStartAt: session.start}`;
- two or more candidates → `intro_booking_ambiguous` audit, **no write**; a rejected link → `intro_booking_link_rejected` with the reason;
- idempotent (the linked intro leaves the pre-booking set) and structurally unable to fail the booking: the whole body is wrapped so faults only audit (`intro_booking_link_error`).

## Verification recipe

Pure-stage tests plus store-level proof, both runnable without prod credentials:

```bash
node --test tests/intro-handoff.test.js tests/intros.test.js
```

For the link itself, drive a real `Store` in a temp dir: create a client, push an intro in `conversing` with `practitionerAckAt`, then `store.createSession(...)` and call `linkSessionToIntro`. Assert three cases — single candidate → status `booked` + stage `booking_confirmed` + `bookingId === session.id`; two candidates → statuses unchanged and one `intro_booking_ambiguous` audit; `status: 'requested'` session → intro untouched. Then call it twice to prove idempotency.

## Monitor/self-heal constraints

A healer over this funnel must be edge-triggered and bounded, because the reducer's guards are the only thing preventing a loop:

- one action per `(intro, check)` per 24h, fixed action key, escalation after 3 attempts;
- never re-set a flag a human cleared in the last 72h;
- refuse to act if a run would touch more than 10 intros or 25% of open ones;
- anything that messages a practitioner or client, reassigns, closes, or records a booking stays a draft for Max — automatic healing is limited to setting/clearing internal flags and alerting.

Three pre-existing defects to fix before any automated writer runs: re-flagging appends evidence every time (unbounded growth), flags/notes updates bump `lastActivityAt` (hides silence), and a `stalled_*` flag left on a finished intro keeps it "stuck" forever.

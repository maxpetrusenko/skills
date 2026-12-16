# Scheduling a meeting from the user's calendar

Use when the user forwards a scheduling request ("share some times next week") and supplies
constraints: busy blocks, work hours, or "not Thursday". Deliverable is two things — a reply with
concrete, conflict-free slots, and (when asked) the resulting event on the calendar.

## 1. Read the real calendar before computing anything

```bash
export SSL_CERT_FILE="$HOME/.agent-vault/mitm-ca.pem" SSL_CERT_DIR="$HOME/.agent-vault"
gws calendar events list --params '{"calendarId":"primary","timeMin":"<first day>T00:00:00-04:00","timeMax":"<day after last>T00:00:00-04:00","singleEvents":true,"orderBy":"startTime"}' --format json \
 | python3 -c 'import sys,json;d=json.load(sys.stdin);[print((e["start"].get("dateTime") or e["start"].get("date")),"|",e.get("summary")) for e in d.get("items",[])]'
```

Rules that matter:

- `singleEvents:true` + `orderBy:startTime` or recurring blocks appear as one summary row and you
  will schedule straight through them.
- Trust the calendar over the user's list, and reconcile instead of choosing. The user names the
  big blocks from memory; the calendar usually has MORE (a proctored exam, a recruiter screen) and
  will show why a block exists — quote the real title when you report conflicts.
- `Busy (outside meeting hours)` style blocks are the booking-link fence after hours. They never
  conflict with a morning work window — do not present them as busy.
- Never offer a slot that overlaps a block, even a 30-minute one, and never offer a slot outside the
  stated window just because it is free.

## 2. Compute the offer

Windows = stated work hours minus (named busy blocks ∪ calendar events) minus a per-slot duration
(the request usually says "about an hour"). Offer 3-4 slots spread across the allowed days, all in
one timezone, plus exactly one alternative in a sentence ("Wednesday 12:00-1:00 also works"). Skip
fully blocked days rather than apologising for them.

## 3. Reply, threaded

`gws gmail +reply` keeps the thread — it takes the **API message id** (the short hex id from
`users messages list`, not the Gmail web URL id) and handles `In-Reply-To`/`References`:

```bash
gws gmail +reply --message-id <api_message_id> --format json --body 'Hi <name>,

<one line acknowledging context>

I am available next week for a one-hour slot within these windows (all times Eastern):
- <Day>, <date> — <start>–<end>
...

<one sentence: what to do next, e.g. send the invite and I will accept>

Best,
Max'
```

Return `{"id":..., "labelIds":["SENT"], "threadId":...}` — check `threadId` equals the original
before claiming success.

## 4. Prove it landed

```bash
gws gmail users threads get --params '{"userId":"me","id":"<threadId>","format":"metadata"}' --format json
```

Two messages, the second `From` the user's address and subject `Re: ...`. That read-back is the
proof; the send call's own JSON only says Gmail accepted it.

## Creating the events: API, not desktop automation

When the user says "open Calendar and create these events", the fastest correct path is still
`gws calendar +insert` — it writes the same Google calendar that Calendar.app renders, and it is
verifiable. Driving Calendar.app instead costs many round trips and is fragile: keystrokes to a
non-frontmost app do not register, the toolbar `+` is not exposed as a labelled accessibility
element, and an import of an `.ics` from the agent's shell session opens nothing because the session
has no GUI/TCC context (AppleScript Calendar queries hang to a timeout, EventKit returns zero
calendars with no prompt). If the user insists on the app, say you will write through the API into
the same calendar and that the events appear there immediately — then do that and show the read-back.

One event per leg/flight/meeting, each with its own UTC offset; title carries the identifier
(`✈️ UA 1311 FLL → DEN`, `Interview: <name> (<company>)`); connection times, fares, and logistics go
in the description. Calendar normalises `dateTime` to the primary calendar's zone on read-back — a
Tokyo departure will list as an ET clock time. That is correct in absolute time; say so instead of
"fixing" it, and offer per-event timezones only if the user wants airport-local display.

## Reply-all when the requester cc'd the interviewer

`gws gmail +reply-all --message-id <api_message_id> --body '...'` keeps the Cc list. Use it whenever
the inbound mail cc's the person you must actually schedule with — plain `+reply` silently drops
them and forces the recruiter to relay. Prove it with `messages get --format metadata` on the sent
id and read back `To` and `Cc`.

## When the same slots went to more than one party

Offering windows to two recruiters in the same week is normal; pretending the calendar is still free
is not. If one party books a slot already offered to someone else, do not fire correction emails
minutes later (recruiter-visible churn) and do not let the second booking double-book the user: when
the second party picks it, move them in one line ("Monday 9:00 was just taken — Wednesday 12:00
works"). Re-read the calendar immediately before confirming any slot, because invitations land while
you are drafting.

## Following up on a stalled inbound request

An inbound ask with zero replies for several days is a follow-up, not a question to ask the user
about. Open with one short line ("Apologies for the slow reply; I did not want to leave this
hanging"), restate the ask in half a sentence, then give the same concrete windows. Do not
re-explain the thread or apologise twice.

## Do not hand-roll token refresh from `gws auth export`

The exported `authorized_user` JSON carries a masked `client_secret`, so a manual refresh against
`oauth2.googleapis.com/token` returns `invalid_client`. There is no supported out-of-band path to
mint a token: drive every Google call through `gws` itself with the CA env exported, and delete the
export file afterwards.

## Cleanup

Delete probe/placeholder events by id, and re-list to confirm they are gone — a `+insert` test event
left on the calendar is a visible mess. `gws calendar events delete --params '{"calendarId":"primary","eventId":"<id>"}'`
returns `"status": "success"`.

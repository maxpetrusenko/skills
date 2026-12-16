# Review outreach lane — live-test corrections (2026-08-17, second round)

Supersedes/corrects the earlier `review-outreach-lane-2026-08-17.md` where it
conflicts. These came from the live test with Max's own number AFTER the first
reference was written.

## CORRECTION — wacli Timestamp is an ISO string, not unix seconds

The earlier reference said `Timestamp` is "unix seconds". PROVEN WRONG on
2026-08-17: `wacli messages list --json` returns `Timestamp` as an ISO string
(e.g. `"2026-08-17T06:36:16Z"`). A reply-scanning parser that does
`datetime.fromtimestamp(float(ts))` throws for every message and silently
skips ALL inbound replies — the outreach cron appeared to "not see" the
client's reply for two runs. Correct parse (matches the wa-cli-loop collector):

```python
ts = m.get("Timestamp") or 0
if isinstance(ts, (int, float)):
    t = datetime.datetime.fromtimestamp(float(ts), tz=datetime.timezone.utc)
elif isinstance(ts, str) and "T" in ts:
    t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
else:
    continue
```

Always test reply-scanners against a real chat (Max's LID `122024466882596@lid`
has a real reply on record) — a dry-run with zero sessions proves nothing about
timestamp parsing.

## CORRECTION — the cron must keep watching after the first feedback reply

Original design: `replied: true` stopped all future scanning. But the EMAIL_ASK
message goes out AFTER the feedback reply is processed, so the client's email
answer would never be seen. Fix (live in `tantra_review_outreach.sh`):
state gets `emailAsked: true` when EMAIL_ASK is sent, and `main()` scans
replies when `(tiersSent && !replied) OR (emailAsked && !clientEmail)`.
The email-only reply path saves via `PATCH /api/clients/:id` and sends
EMAIL_SAVED. General lesson: a multi-turn ask chain needs a per-question
"watcher" flag, not a single terminal `replied` flag.

## CORRECTION — "would recommend" counts as recommend=True

Parser's `_recommend()` originally only matched the yes-family (yes/yeah/yep/
of course/definitely/absolutely/sure). "would recommend"/"recommended it"
phrasings are affirmative too — added to the regex. Test
`test_email_with_rating` ("8/10, email me offers at jon@example.com, would
recommend") caught it.

## Live-test flow summary (Max as Jon, phone +1786…6688)

1. Seed test client (`POST /api/clients` name="Jon Test") + session
   (`POST /api/sessions`, status=booked, start = now-5d, practitionerId must
   be a REAL practitioner like `pr-elena` or the tier message says the wrong
   practitioner's name).
2. `DRY_RUN=1` run → confirm DRY-SEND target + message; reset state file
   (`rm ~/.hermes/evals/tantra-whatsapp/review-outreach-state.json`) because
   dry-run marks tier1 sent.
3. Real run → SENT log with id; Max's phone receives tier1 within seconds.
4. Max replies ("9. I enjoyed it but there were some uncomfortable things.
   Don't know how to share them with teacher") → cron picks it up via LID
   chat, posts review (rating 9, comment preserved), sends THANKS + discount
   code, POSTs credit, sends EMAIL_ASK, marks replied + processedReplies.
5. Max replies with email → cron saves to client record, sends EMAIL_SAVED.

## Sensitive-feedback handling (from the live test)

A client reply that rates 8-10 but adds "there were some uncomfortable things"
is NOT a pure happy-review. The warm reply should acknowledge the discomfort,
offer anonymous forwarding to the practitioner, and offer a different
practitioner next time — alongside the discount. The cron's THANKS + EMAIL_ASK
flow handles the mechanical part; keep the human-touch language in the
templates (they were hand-tuned with Max present).

## Loop guard (wa-cli-loop.sh) — practitioner-intake false positive

A feedback reply containing "teacher"/"practitioner" can be misclassified as
practitioner-intake by PRAC_FOLLOWUP if the chat has ANY prior outbound
"referral network"/"free to join" welcome in history (Max's test chat did,
from an Aug 8 onboarding test). Guard added to the loop (backup
`.bak-outreach-20260817`): chats in review-outreach state (unreplied session
with tiersSent) skip practitioner classification entirely. When testing the
lane with a chat that has old practitioner-welcome history, expect this
collision and re-run the guard check.

## Discount code persistence (commit 152331b)

`addCredit` was dropping `code`+`status` (store only kept clientId/amount/
reason) — the discount code never reached the CRM. Now persists both; new
`redeemCredit(code)` (active→redeemed once, 404 on unknown/used) +
`POST /api/crm/credits/redeem` (server.js + mirror). Verified live:
post-with-code → list per client → redeem → 404 double-redeem.

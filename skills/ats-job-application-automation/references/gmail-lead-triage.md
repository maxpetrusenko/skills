# Gmail inbound lead triage — "any AI work leads we didn't reply to?"

Proven workflow (2026-08-07, main personal Gmail). Use when Max asks to
scan his inbox for work/job/AI leads, check which he hasn't replied to, and
get a ranked actionable list. This is the INBOUND/discovery side of the job
search; apply submissions live in the main SKILL.md.

## Account routing on this Mac (VERIFIED 2026-08-07 — contradicts bundled skill)

The bundled `google-workspace` skill's gws/gog table says gws=work, gog=personal.
On THIS machine that is backwards for the main account:

| CLI | Actual account (this Mac) | Use for |
|-----|---------------------------|---------|
| `gws` (`/opt/homebrew/bin/gws`) | max.petrusenko@gmail.com (MAIN personal) | Personal inbox scans, evidence gathering, main-account sends |
| `gog` (`/opt/homebrew/bin/gog`) | max.petrusenko.turkey@gmail.com (secondary) | Secondary account only |

Verify before trusting: `gws auth status` shows `"user": "max.petrusenko@gmail.com"`;
`gog auth list` shows the turkey account. For "my personal gmail" questions,
use `gws` — it is the main personal account.

## Scan pipeline

### 1. Multi-query discovery (don't rely on one keyword query)

`gws` has NO `gmail search` subcommand — use the raw users endpoint:

```bash
gws gmail users messages list --params '{"userId":"me","q":"in:inbox newer_than:180d (\"AI\" OR \"artificial intelligence\" OR \"LLM\" OR \"machine learning\" OR \"data science\" OR \"chatbot\" OR \"automation\" OR \"GPT\" OR \"OpenAI\" OR \"Anthropic\")","maxResults":60}' --format json
```

Query sets that work well (run several, dedupe by message id):
- `ai_terms` — AI/LLM/ML keywords (above)
- `yc_founder` — `in:inbox newer_than:180d (from:workatastartup OR from:ycombinator)`
- `recruiters` — `from:(recruiter OR talent OR hiring OR headhunter OR staffing OR "@clifyx.com" OR "@inasolution.com" OR "@intuitomeet")`
- `gig_terms` — `freelance OR "contract role" OR "contract work" OR "part-time" OR "side project" OR consultant OR gig`
- `ai_eng` — `(("AI Engineer" OR "ML Engineer" OR "Data Scientist" OR "full stack" OR "software engineer" OR "founding engineer") AND (hiring OR role OR position OR opportunity OR "looking for" OR "need"))`

### 2. Parse output — the banner strip gotcha

`gws` prints `Using keyring backend: keyring` before the JSON. Strip the
banner by slicing at the FIRST `{` — NOT the first `[`. The payload is a JSON
OBJECT (`{"messages": [...]}`); slicing at `[` yields a bare array that
`json.loads` then mis-parses or returns 0 results (hit this 2026-08-07).

```python
raw = r["output"]           # stdout from the gws call
idx = raw.find("{")
if idx < 0: return []
data = json.loads(raw[idx:])
ids = [m["id"] for m in data.get("messages", [])]
```

### 3. Enrich with metadata headers

`messages list` returns id/threadId only. Fetch From/Subject/Date per id:

```bash
gws gmail users messages get --params '{"userId":"me","id":"<ID>","format":"metadata","metadataHeaders":["From","Subject","Date"]}' --format json
```

### 4. Reply-status check ("did we reply?")

The core question. For each candidate message, fetch the THREAD and look for
SENT-labeled messages whose From contains max.petrusenko:

```bash
gws gmail users threads get --params '{"userId":"me","id":"<THREAD_ID>","format":"metadata"}' --format json
```

```python
def thread_has_reply(thread):
    for m in thread.get("messages", []):
        if "SENT" in m.get("labelIds", []):
            for h in m.get("payload", {}).get("headers", []):
                if h["name"] == "From" and "max.petrusenko" in h["value"].lower():
                    return True
    return False
```

Caveat: YC Work at a Startup replies happen on the platform, not in Gmail —
the notification email may show `replied=no` while the thread body shows
"From max Petrusenko at Aug 6" in the Past messages section. Read the body
before declaring a YC lead unanswered.

### 5. Pull bodies for the top candidates only

Fetch `format":"full"`, walk payload.parts, base64url-decode
`part.body.data` (text/plain first; strip HTML with regex if only
text/html). Don't download bodies for all 40+ hits — only the ones that
look like real humans/recruiters/founders.

## Classification rules

- REAL LEAD = human outreach (recruiter, founder, "sent you a message") —
  these are the ones that matter for "didn't reply".
- APPLICATION ACK = "Thanks for applying" from Ashby/Greenhouse/etc — auto
  reply, nothing to answer.
- STATUS NOTICE = USA Staffing / referral notices — informational, no reply.
- NEWSLETTER/PROMO = anything with CATEGORY_PROMOTIONS or product-update
  senders — skip.
- Community Slack/Luma digests ("sent you messages", event reminders) are
  not leads; check only if the person is named in a direct context.

## Anthropic Fellows ↔ CodeSignal "Constellation" correlation

Anthropic Fellows application emails come from `Anthropic Fellows
Application Team` but the actual assessments are delivered via CodeSignal
branded as "Constellation Programs" (Prescreen = first assessment, Debugging
= second assessment). To check assessment completion, search CodeSignal:
`from:codesignal.com assessment newer_than:30d` — a "Completed: Constellation
Programs ..." email proves the assessment was done. Don't report an overdue
assessment without checking the CodeSignal invite/completion trail.

## Execution pitfalls

- execute_code has a 50 tool-call cap — per-message gws calls blow through it
  mid-loop. Write the whole scan to a script file (`/tmp/gmail_scan.py`) that
  shells out to gws via subprocess, and run it once with terminal. Same for
  `gmail search`-style loops.
- Shell-quote the `--params` JSON with single quotes; complex queries with
  embedded quotes need the JSON built via python (`json.dumps`) then
  interpolated — hand-escaping breaks.
- Verify gws is on the main account FIRST (`gws auth status`) — don't assume.
- Report shape Max expects: ranked list, each lead with source/date,
  replied-vs-not, fit note, and a recommendation. Separate "already handled"
  from "live and unanswered". End with an offer to draft replies (never send
  without approval — the google-workspace skill's send rule applies).
- When Max replies with terseness like "1 and 2 links? for 3 move meeting for
  tuesday" or "reply yes. for kenzi 9-11am est ok send", he wants: (a) the
  exact booking/reply links printed plainly, (b) confirmation drafts shown
  inline, and (c) once he says "send"/"ok", SEND immediately — do not re-ask
  for approval of a draft he already approved by that phrasing.

## Sending replies — `gws gmail +reply` (VERIFIED 2026-08-07)

`gws` has NO `gmail search` subcommand but DOES have a `+reply` helper that
handles threading automatically (sets In-Reply-To, References, threadId):

```bash
gws gmail +reply --message-id <MSG_ID> --body "Hi X,

<text>

Best,
Max Petrusenko" --format json
# → {"id": "<NEW_ID>", "labelIds": ["SENT"], "threadId": "<ORIG_THREAD_ID>"}
```

- Get the message id from the triage scan (the ORIGINAL inbound message id —
  that's what threads the reply).
- The helper quotes the original message and uses the account default From
  (max.petrusenko@gmail.com on gws). No need to set --from for main account.
- VERIFY before claiming success: list `in:sent newer_than:1d`, fetch each
  sent message's metadata headers (To/Subject/Date) and confirm the recipient
  and subject match the reply you sent. Never trust the returned id alone.
- Send rule: Max's "reply yes" / "send" / "ok send" IS the approval — fire
  immediately. A pure "draft it" is NOT; show the draft and wait.

## "Check scheduled interviews" follow-up pattern (VERIFIED 2026-08-07)

When Max asks whether interviews are scheduled (e.g. "check friday
interviews scheduled with job ops"), triage BOTH surfaces:

1. Calendar: `gws calendar events list --params '{"calendarId":"primary",
   "timeMin":"<DAY>00:00:00-04:00","timeMax":"<DAY+1>00:00:00-04:00",
   "maxResults":30,"singleEvents":true,"orderBy":"startTime"}'` — then pull
   full details (summary/description/attendees/creator) for each event.
   Self-created placeholder events ("New Event", creator == max.petrusenko,
   no attendees) are NOT interviews — say so rather than alarming Max.
2. Gmail: `in:inbox newer_than:14d (interview OR screening OR "phone screen"
   OR calendar OR invite OR scheduled OR confirmed)` — dedupe, then read
   bodies of the human threads.

Interview-thread reality checks:
- cal.com confirmations (`from:hello@cal.com`, subject "15 min meeting
  between X and max Petrusenko") contain the real Meet link, organizer
  email, and a reschedule URL (`https://cal.com/booking/<ID>?changes=true`).
  Print the meet link + reschedule link plainly when Max asks for "links".
- Recruiter threads (e.g. BairesDev) may contain MULTIPLE generations: an
  original confirmed interview invite (Zoom link + time), a reminder email,
  THEN a cancellation note ("we've paused the hiring process"). Always read
  the LATEST message in the thread — the canceled one wins. A "Canceled
  event with note" email means the interview is OFF regardless of the old
  invite.
- "Confirm via WhatsApp" links in recruiter emails are real confirm steps —
  flag them, but do not click without Max.
- Job-ops interview checks often overlap with the triage pipeline: reuse the
  same metadata-enrich + body-read helpers.

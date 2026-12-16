# Pipeline follow-up sweep: Gmail queries, send mechanics, channel rules

Depth for the "how do I follow up / was this followed up" section of SKILL.md. Everything here runs through
`gws` (the google-workspace CLI) against the main account.

## 1. Enumerate inbound

Batch the metadata, never the bodies, for the first pass:

```bash
# ids for one query set
gws gmail users messages list --params '{"userId":"me","q":"<QUERY> newer_than:60d","maxResults":40}'

# one row per id (repeat per id; cheap, and keeps the reply evidence-backed)
gws gmail users messages get --params '{"userId":"me","id":"<ID>","format":"metadata","metadataHeaders":["From","Subject","Date"]}'
```

Query sets that between them cover a whole pipeline (run all three, dedupe by id):

| purpose | query |
| --- | --- |
| ATS / application mail | `icims OR greenhouse OR lever OR ashby OR workable OR smartrecruiters OR myworkday OR "your application" OR "thank you for applying"` |
| stage + recruiter language | `"next steps" OR interview OR referral OR "offer letter" OR rate OR availability OR recruiter OR "status update"` |
| a named employer / program | the employer name, plus its notification domain (`usastaffingoffice`, `talent.icims.com`, ...) |

Filter newsletter noise (`-category:promotions`, and drop known senders) before printing — the table is read
by a human with one eye on a call.

## 2. Read only the bodies that decide something

Recursive walk of `payload.parts`, base64url-decoding each `body.data`; strip `<style>...</style>` and tags
before printing, or a marketing mail drowns the real content in CSS. Two bodies are worth the call: the
newest inbound per employer, and any mail that asks him for information (name/address/rate/start date means
an offer is being prepared).

## 3. Check the sent folder per employer

```bash
gws gmail users messages list --params '{"userId":"me","q":"in:sent (<company> OR <recruiter domain>) newer_than:45d","maxResults":10}'
```

No row means no follow-up, whatever the inbound thread looks like. He asks this question directly and the
answer has to be evidence, not impression.

## 4. Sending

```bash
# reply: threadId in the BODY, In-Reply-To/References from the parent's headers
python3 - <<'PY'
import base64, json, subprocess
parent = "<parent message id>"
meta = json.loads(subprocess.run(["gws","gmail","users","messages","get","--params",json.dumps(
    {"userId":"me","id":parent,"format":"metadata",
     "metadataHeaders":["Message-ID","References"]})],capture_output=True,text=True).stdout)
h = {x['name'].lower(): x['value'] for x in meta['payload']['headers']}
headers = ["To: who@example.com", "Subject: Re: <subject>",
           f"In-Reply-To: {h['message-id']}",
           f"References: {(h.get('references','').strip() + ' ' + h['message-id']).strip()}",
           "MIME-Version: 1.0", "Content-Type: text/plain; charset=UTF-8", ""]
body = "<3-5 lines, one ask, sign-off>"
payload = {"raw": base64.urlsafe_b64encode(("\r\n".join(headers) + "\r\n" + body).encode()).decode(),
           "threadId": meta['threadId']}
print(subprocess.run(["gws","gmail","users","messages","send","--params",json.dumps({"userId":"me"}),
                      "--json", json.dumps(payload)],capture_output=True,text=True).stdout[:300])
PY
```

Then read every sent id back and print To/Subject/In-Reply-To/threadId. A `threadId` supplied through
`--params` is ignored by the API, so the message arrives as its own thread in his mailbox — he notices when
he goes looking for it.

## 5. Channel rules

| mail type | reply channel | action |
| --- | --- | --- |
| agency notification, auto-generated ("PLEASE DO NOT RESPOND") | the address the notice's own footer publishes for applicant inquiries | one short note: confirm referral status, state availability, then stop |
| ATS ack (`no-reply@…`) | none | it is not correspondence; only chase if a human address exists in the thread |
| recruiter / hiring manager human | them, in-thread | the normal follow-up; ask for the next concrete step |
| rejection / "position filled" / "not selected" | none | declare closed, do not draft |

A federal referral notice is informational: "referred to the hiring manager" means the manager contacts him,
so there is nothing to send and saying so is the useful answer.

## 6. Ranked follow-up ladder

1. a round live right now (today's calendar) — same-day note, or nothing if he vetoed it
2. offer in motion (legal name / rate / start date already submitted)
3. recruiter awaiting his answer (their question is older than a few days)
4. live thread silent more than two weeks (nudge the human, one ask)
5. closed — list in one line each so he stops spending attention

Re-nudge cadence after a send: one nudge a week at most, and never twice into an auto-generated address.

## 7. Shell hygiene for the one-liners

Do not put a literal `&` in a terminal command, even inside a quoted grep pattern — the wrapper reads it as
backgrounding and refuses the call. Use a separate `-e` pattern instead. Multi-step sweeps belong in
`scripts/gmail_job_sweep.py`, which avoids shell quoting entirely.

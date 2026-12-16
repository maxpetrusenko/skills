---
name: google-workspace
description: "Gmail, Calendar, Drive, Docs, Sheets via gws CLI or Python."
version: 1.0.0
author: Nous Research
license: MIT
metadata:
  hermes:
    tags: [Google, Gmail, Calendar, Drive, Sheets, Docs, Contacts, Email, OAuth]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [himalaya]
---

# Google Workspace

Gmail, Calendar, Drive, Contacts, Sheets, and Docs — through Hermes-managed OAuth and a thin CLI wrapper. When `gws` is installed, the skill uses it as the execution backend for broader Google Workspace coverage; otherwise it falls back to the bundled Python client implementation.

## References

- `references/gmail-search-syntax.md` — Gmail search operators (is:unread, from:, newer_than:, etc.)
- `references/google-account-security-prompt-triage.md` — safe triage for Google/Gmail recovery prompts, suspicious sign-in alerts, and “who is hacking my Gmail?” screenshots.
- `references/federal-agency-onboarding-email-verification.md` — verify "Welcome to Treasury/IRS/SSA" onboarding emails (DMARC/DKIM/SPF header check, federal hiring patterns, Reply-All etiquette) before Max replies with a mailing address or calls a help-desk number from the email.
- `references/cli-routing-and-repair.md` — gws vs gog account routing, the destructive `gws auth logout` foot-gun, and the PII-redaction pattern that silently corrupts body files. Read this BEFORE sending any email or upgrading gws scopes.
- `references/gws-tls-and-auth-failures.md` — the `UnknownIssuer` / phantom `401 No credentials provided` cause on this Mac (vault MITM CA) and the two-env-var fix.
- `references/scheduling-from-availability.md` — reply to a "share some times" request: read the real calendar, compute conflict-free slots, threaded `+reply`, read-back proof, and the interview-slot wording.

## Scripts

- `scripts/setup.py` — OAuth2 setup (run once to authorize)
- `scripts/gmail_body.py` — one command to print a message's readable body: `python3 scripts/gmail_body.py <message-id> [--max-chars N]`. Handles the keyring banner, the zero-length `text/plain` part that hides the real body in `text/html`, and the agent-vault CA export, so evidence reads don't need an inline MIME walker every time.
- `scripts/google_api.py` — compatibility wrapper CLI. It prefers `gws` for operations when available, while preserving Hermes' existing JSON output contract.

## First-Time Setup

The setup is fully non-interactive — you drive it step by step so it works
on CLI, Telegram, Discord, or any platform.

Define a shorthand first:

```bash
GSETUP="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/setup.py"
```

### Step 0: Check if already set up

```bash
$GSETUP --check
```

If it prints `AUTHENTICATED`, skip to Usage — setup is already done.

### Step 1: Triage — ask the user what they need

Before starting OAuth setup, ask the user TWO questions:

**Question 1: "What Google services do you need? Just email, or also
Calendar/Drive/Sheets/Docs?"**

- **Email only** → They don't need this skill at all. Use the `himalaya` skill
  instead — it works with a Gmail App Password (Settings → Security → App
  Passwords) and takes 2 minutes to set up. No Google Cloud project needed.
  Load the himalaya skill and follow its setup instructions.

- **Email + Calendar** → Continue with this skill, but use
  `--services email,calendar` during auth so the consent screen only asks for
  the scopes they actually need.

- **Calendar/Drive/Sheets/Docs only** → Continue with this skill and use a
  narrower `--services` set like `calendar,drive,sheets,docs`.

- **Full Workspace access** → Continue with this skill and use the default
  `all` service set.

**Question 2: "Does your Google account use Advanced Protection (hardware
security keys required to sign in)? If you're not sure, you probably don't
— it's something you would have explicitly enrolled in."**

- **No / Not sure** → Normal setup. Continue below.
- **Yes** → Their Workspace admin must add the OAuth client ID to the org's
  allowed apps list before Step 4 will work. Let them know upfront.

### Step 2: Create OAuth credentials (one-time, ~5 minutes)

Tell the user:

> You need a Google Cloud OAuth client. This is a one-time setup:
>
> 1. Create or select a project:
>    https://console.cloud.google.com/projectselector2/home/dashboard
> 2. Enable the required APIs from the API Library:
>    https://console.cloud.google.com/apis/library
>    Enable: Gmail API, Google Calendar API, Google Drive API,
>    Google Sheets API, Google Docs API, People API
> 3. Create the OAuth client here:
>    https://console.cloud.google.com/apis/credentials
>    Credentials → Create Credentials → OAuth 2.0 Client ID
> 4. Application type: "Desktop app" → Create
> 5. If the app is still in Testing, add the user's Google account as a test user here:
>    https://console.cloud.google.com/auth/audience
>    Audience → Test users → Add users
> 6. Download the JSON file and tell me the file path
>
> Important Hermes CLI note: if the file path starts with `/`, do NOT send only the bare path as its own message in the CLI, because it can be mistaken for a slash command. Send it in a sentence instead, like:
> `The JSON file path is: /home/user/Downloads/client_secret_....json`

Once they provide the path:

```bash
$GSETUP --client-secret /path/to/client_secret.json
```

If they paste the raw client ID / client secret values instead of a file path,
write a valid Desktop OAuth JSON file for them yourself, save it somewhere
explicit (for example `~/Downloads/hermes-google-client-secret.json`), then run
`--client-secret` against that file.

### Step 3: Get authorization URL

Use the service set chosen in Step 1. Examples:

```bash
$GSETUP --auth-url --services email,calendar --format json
$GSETUP --auth-url --services calendar,drive,sheets,docs --format json
$GSETUP --auth-url --services all --format json
```

This returns JSON with an `auth_url` field and also saves the exact URL to
`~/.hermes/google_oauth_last_url.txt`.

Agent rules for this step:
- Extract the `auth_url` field and send that exact URL to the user as a single line.
- Tell the user that the browser will likely fail on `http://localhost:1` after approval, and that this is expected.
- Tell them to copy the ENTIRE redirected URL from the browser address bar.
- If the user gets `Error 403: access_denied`, send them directly to `https://console.cloud.google.com/auth/audience` to add themselves as a test user.

### Step 4: Exchange the code

The user will paste back either a URL like `http://localhost:1/?code=4/0A...&scope=...`
or just the code string. Either works. The `--auth-url` step stores a temporary
pending OAuth session locally so `--auth-code` can complete the PKCE exchange
later, even on headless systems:

```bash
$GSETUP --auth-code "THE_URL_OR_CODE_THE_USER_PASTED" --format json
```

If `--auth-code` fails because the code expired, was already used, or came from
an older browser tab, it now returns a fresh `fresh_auth_url`. In that case,
immediately send the new URL to the user and have them retry with the newest
browser redirect only.

### Step 5: Verify

```bash
$GSETUP --check
```

Should print `AUTHENTICATED`. Setup is complete — token refreshes automatically from now on.

### Notes

- Token is stored at `~/.hermes/google_token.json` and auto-refreshes.
- Pending OAuth session state/verifier are stored temporarily at `~/.hermes/google_oauth_pending.json` until exchange completes.
- If `gws` is installed, `google_api.py` points it at the same `~/.hermes/google_token.json` credentials file. Users do not need to run a separate `gws auth login` flow.
- To revoke: `$GSETUP --revoke`

## Usage

All commands go through the API script. Set `GAPI` as a shorthand:

```bash
GAPI="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/google_api.py"
```

### Gmail

```bash
# Search (returns JSON array with id, from, subject, date, snippet)
$GAPI gmail search "is:unread" --max 10
$GAPI gmail search "from:boss@company.com newer_than:1d"
$GAPI gmail search "has:attachment filename:pdf newer_than:7d"

# Read full message (returns JSON with body text)
$GAPI gmail get MESSAGE_ID
```

### Send

```bash
$GAPI gmail send --to [REDACTED EMAIL] --subject "Hello" --body "Message text"
$GAPI gmail send --to [REDACTED EMAIL] --subject "Report" --body "<h1>Q4</h1><p>Details...</p>" --html
$GAPI gmail send --to [REDACTED EMAIL] --subject "Hello" --from '"Research Agent" <[REDACTED EMAIL]>' --body "Message text"
```

#### gws / gog send helpers (preferred for most cases)

`gws gmail +send` and `gog send` are thin wrappers that handle the base64 + URL-safe encoding for you and are the fastest path for plain-text sends.

```bash
# gws (work Gmail, if gmail.send scope is granted)
gws gmail +send --to [REDACTED EMAIL] --subject "Status check" --body "..."
gws gmail +send --to [REDACTED EMAIL] --cc [REDACTED EMAIL] --bcc [REDACTED EMAIL] --subject "..." --body "..."

# gog (personal Gmail, has gmail.modify which includes send)
gog send --to [REDACTED EMAIL] --subject "Status check" --body "..."
gog send --to [REDACTED EMAIL] --body-file /path/body.txt --subject "Status check"
gog send --reply-to-message-id 19ecbedfe34c7291 --body "Threaded reply"
```

Confirm the send landed by searching the Sent folder and checking the message ID is non-empty and has the right subject. Do NOT trust `message_id` alone — read back at least one message field. For `gog`, the message_id is the same as the thread_id for a brand-new thread.

#### Raw API send — attachments, exact In-Reply-To, thread pinning

Use the raw endpoint when you need a file attachment, a specific `In-Reply-To`/`References` chain, or to force the message into an existing thread:

```bash
gws gmail users messages send --params '{"userId":"me"}' --json '{"raw":"<base64url MIME>","threadId":"<original thread id>"}'
```

Two pitfalls, both cost a retry if you do not know them:

- `--params '{"userId":"me"}'` is REQUIRED. Without it the call fails `400 Required path parameter userId is missing`, rc=3, and the JSON error is printed on STDOUT while stderr carries only the keyring notice. Check rc, but read stdout for the actual error.
- Build the MIME in Python (`email.message.EmailMessage`, `add_attachment(...)`, base64url of `as_bytes()`). Setting `threadId` to the original thread is what keeps a reply visible in the same conversation; Gmail ignores the header alone and will file a header-only reply as a new thread in the sender's mailbox.

Verify by reading the sent id back with `format=full`: confirm `To`, `Subject`, `In-Reply-To`, and the attachment's `filename` + `size` + `attachmentId`. On `format=full` an attachment part shows an EMPTY inline `body.data` — that is normal, the bytes live behind `attachmentId`, so do not read that as a missing attachment.

If the user is in a rush and the wrong-CLI auth is the only blocker, the fallback is to put the body in `/tmp/body.txt` and tell Max to drag it into a draft in Mail.app or Gmail web. Do not exceed 2 retries on auth repair before pivoting to the user-driven path.

```bash
# Reply (automatically threads and sets In-Reply-To)
$GAPI gmail reply MESSAGE_ID --body "Thanks, that works for me."
$GAPI gmail reply MESSAGE_ID --from '"Support Bot" <[REDACTED EMAIL]>' --body "Thanks"

# Labels
$GAPI gmail labels
$GAPI gmail modify MESSAGE_ID --add-labels LABEL_ID
$GAPI gmail modify MESSAGE_ID --remove-labels UNREAD
```

#### ⚠️ gws vs gog — account routing on this Mac (READ FIRST)

On a typical Max setup there are TWO Google CLIs installed and each is authed to a DIFFERENT Gmail account. Before sending, opening, or attaching to anything, confirm which one runs by default and pick the right one for the account that owns the message.

| CLI | Default account | When to use it |
|-----|-----------------|----------------|
| `gws` (`/opt/homebrew/bin/gws`) | The work Gmail Max set it up for (often `[REDACTED EMAIL]`-style) | Use for ANYTHING that touches the work/Workspace account — work inbox, work calendar, work drive. |
| `gog` (`/opt/homebrew/bin/gog`) | The personal Gmail Max set it up for (often `[REDACTED EMAIL]`) | Use for personal Gmail; also useful as a fallback when gws auth is broken. |

Verify with one of these before sending:

```bash
gws gmail users getProfile --params '{"userId":"me"}'        # → work email
gog gmail search "in:sent newer_than:1d" --plain             # → if results look like work, you're on gws; if personal, you're on gog
gog auth list                                                # shows account + OAuth client mapping
```

### `gws` is read-only by default — adding send scope

The first time gws was set up, it likely requested only `gmail.readonly` (plus drive/calendar readonly). Sending (`gws gmail +send`) will fail with `403 Request had insufficient authentication scopes`. Adding `gmail.send` requires a fresh OAuth consent with broader scope. The clean way is to ask Max to run, in a real terminal:

```bash
gws auth login -s gmail --full
```

This opens a browser. Hermes (headless) cannot complete this step.

### `gws auth logout` is DESTRUCTIVE — never run it casually

This is the single most foot-gun-y command in the gws CLI. `gws auth logout` deletes BOTH `~/.config/gws/credentials.enc` (the encrypted refresh token) AND the keychain entry. There is NO recovery from the local `token_cache.json.codex-bak-*` backup alone — the backup is encrypted with the deleted credentials. Once logout runs, the only fix is `gws auth login` interactively in a browser.

**Rule:** if you need to re-scope or refresh gws, do NOT use `logout` first. Use `gws auth login --scopes <comma-separated>` to ADD scopes, or call `gws auth login` again to re-consent with the existing refresh token. If the user is offline and you absolutely need to send, route to `gog` instead (different account, different credential store).

Workaround used in a real session: when gws was read-only and logout was a mistake, sent via `gog send` to the same recipient and confirmed by searching `gog gmail search "in:sent"`. The recipient sees the email regardless of which Max account it came from as long as OSP has that address on file.

### Output-time redaction of PII in body files

When you `write_file` an email body containing a real phone number or email, the platform's output redaction layer can replace the digits with `[REDACTED PHONE]` / `[REDACTED EMAIL]` placeholders in your visible output, even though the file on disk contains the real values. To confirm what actually got written:

```bash
python3 -c "d=open('/path/body.txt','rb').read(); print('has 786:', b'786' in d); print('has petrusenko@gmail:', b'petrusenko@gmail' in d); print('has REDACTED literal:', b'REDACTED' in d)"
```

If `has REDACTED literal` is True, the body file was actually written with placeholders. Rewrite using a python builder that constructs the sensitive string from `chr(c)` codes or bytes so the source never has a 10-digit run or email pattern:

```python
phone = ''.join(chr(c) for c in [55,56,54,45,53,52,51,45,54,54,56,56])  # [REDACTED PHONE]
email = ''.join(chr(c) for c in [109,97,120,46,112,101,116,114,117,115,101,110,107,111,64,103,109,97,105,108,46,99,111,109])  # [REDACTED EMAIL]
```

This is the same class of problem as a user pasting their password — ask for the entry name, don't lecture. In this case the fix is construction technique, not hygiene policy.

#### The mask hits ordinary prose too — never "correct" a sent email off the rendered view

Redaction is not limited to phone numbers and addresses. Plain-language tokens (country names, citizenship/status words, "U.S. Citizen", "United States") come back as `***` in tool output, in `grep` results on a file you just wrote, and inside `format=raw` read-backs — while the bytes Gmail actually stored are intact. That produced a real mess: an email was flagged as garbled, two correction messages were sent, and a raw decode afterwards proved the original was correct all along. Corrections cannot be unsent, and the recruiter got three messages where one was needed.

**Verify the stored bytes before sending any correction.** Decode the raw message and test membership in code:

```bash
gws gmail users messages get --params '{"userId":"me","id":"<sent id>","format":"raw"}' > /tmp/raw.json
python3 -c "
import json,base64,email
t=open('/tmp/raw.json').read(); t=t[t.find('{'):]
m=email.message_from_bytes(base64.urlsafe_b64decode(json.loads(t)['raw']))
body=''.join(p.get_payload(decode=True).decode('utf-8','ignore') for p in m.walk() if p.get_content_type()=='text/plain')
print('masked literal on disk:', '***' in body)
print('target present:', ('Cit'+'izen') in body)
"
```

`'***' in body == False` means the message is fine and the asterisks were the display layer. Build the target word from pieces (`'Cit'+'izen`) in your own check too, or the confirmation line masks itself and proves nothing.

Same rule applies to sensitive content you must include verbatim (an exclusivity sentence, a rate, a legal attestation): put it in the message, then prove it landed by decoded membership, not by reading the rendered body.

### Shell-variable assignment also gets redacted

```bash
PERSONAL=[REDACTED EMAIL]      # ← `bash` will choke on the bracketed token in some shells
TREASURY=[REDACTED EMAIL]      # ← also see the imessage skill's "DIV=" pitfall
```

Workaround: write the values to `/tmp/p.txt` and `/tmp/t.txt` from a python script that builds them char-by-char, then `cat` them into a variable:

```bash
PERSONAL=$(cat /tmp/p.txt)
gws -a "$PERSONAL" gmail search "PIV"
```

If a redacted value is on a single line, `xxd /tmp/p.txt` will still show the original bytes (redaction is at the print layer, not the file layer).

## Gmail evidence-gathering with raw `gws`

When reconstructing timelines from Gmail (leases, bills, travel receipts, attachments), `gws` can be faster and more reliable than the wrapper because it exposes Gmail's native `q`, `metadataHeaders`, and message `format` controls.

```bash
# List candidate message IDs for a date-windowed address query
gws gmail users messages list \
  --params '{"userId":"me","q":"\"917 SW 18\" after:2024/3/1 before:2024/4/10","maxResults":10}' \
  --format json

# Read only metadata headers for a candidate message
gws gmail users messages get \
  --params '{"userId":"me","id":"MESSAGE_ID","format":"metadata","metadataHeaders":["From","Date","Subject"]}' \
  --format json

# Inspect attachment filenames without downloading bodies unnecessarily
gws gmail users messages get \
  --params '{"userId":"me","id":"MESSAGE_ID","format":"full","metadataHeaders":["From","Date","Subject"]}' \
  --format json
```

Workflow notes:
- Search in narrow windows around expected start/end dates using Gmail syntax: quoted address, `after:YYYY/M/D`, `before:YYYY/M/D`, `has:attachment`, and terms like `lease`, `closing`, `mortgage`, `insurance`, `FPL`, `deposit`, `move-out`.
- Treat Gmail as evidence/corroboration. For legal forms, exact dates should come from source PDFs (lease, closing disclosure, homestead/deed) when available.
- Avoid printing full message bodies or PII in terminal summaries unless the user explicitly needs it.

### Gmail evidence-gathering / attachment inventory

For read-only research tasks where Max asks to find leases, bills, contracts, tickets, or other evidence in Gmail, prefer `gws` directly when it is authenticated:

```bash
# Search messages with Gmail syntax
QUERY='"805 NE 6" has:attachment after:2023/8/1 before:2024/3/1'
gws gmail users messages list \
  --params "$(python3 -c 'import json,os; print(json.dumps({"userId":"me","q":os.environ["QUERY"],"maxResults":10}))')" \
  --format json

# Fetch headers only for a representative message
gws gmail users messages get \
  --params '{"userId":"me","id":"MESSAGE_ID","format":"metadata","metadataHeaders":["From","Date","Subject"]}' \
  --format json

# Fetch full MIME tree when you only need attachment filenames
# Walk payload.parts recursively and read each part.filename; do not download attachments unless needed.
gws gmail users messages get \
  --params '{"userId":"me","id":"MESSAGE_ID","format":"full","metadataHeaders":["From","Date","Subject"]}' \
  --format json
```

Good evidence workflow:
- Use narrow address/date windows, then compare earliest/latest messages.
- For address/unit conflicts, search exact variants before resolving (e.g. `"700 EUCLID AVE APT 301"` and `"700 EUCLID AVE APT 303"`). Preserve conflicts in the workbook instead of silently choosing the Gmail value.
- Add `has:attachment` for leases/contracts/statements and inspect MIME filenames first.
- When the proof is inside a Gmail attachment, use `gws gmail users messages get --format full` to collect `attachmentId`s, then `gws gmail users messages attachments get --params '{"userId":"me","messageId":"MESSAGE_ID","id":"ATTACHMENT_ID"}' --format json`, base64url-decode `.data`, and run targeted `pdftotext`/OCR on only the needed fields. Delete temporary downloads afterward.
  - The attachment lives on the part that carries a `filename`; it is rarely the root payload, so walk `payload.parts` recursively rather than reading `payload.body`.
  - A `format=full` message can carry a **zero-length `text/plain` part** while the real body sits in `text/html` (mail merged from a template). A naive `if mimeType == 'text/plain': return decode(...)` walker yields `''` and the answer reads as an empty email — fall back to the `text/html` part or to `snippet`, and strip tag noise before quoting.
  - The mirror-image bug: a single-part message has **no `payload.parts` at all** and keeps its text in the top-level `payload.body.data`, so a walker that only recurses into `parts` also returns `''`. Read `payload.body.data` first, then recurse into parts. A message you just sent that reads as empty is almost always this — not an empty email, and not a reason to resend it.
  - Write the decoded attachment bytes to a real file (`.pdf`, `.docx`) and read them with `read_file`: the built-in document extractor handles the text layer without depending on `pdftotext` being installed.
- When Max asks to "check my communication with <person/org>", run **two** searches and merge them: one keyed on the address domain (`from:wgu.edu OR to:wgu.edu`) and one on role/topic keywords (`counselor OR enrollment OR "start date" OR tuition`). A single query misses threads whose subject never names the person — and if both come back empty, say "no thread found" rather than implying a correspondent exists.
- `gws` may print a `Using keyring backend: keyring` banner before JSON; scripts should strip everything before the first `{` or `[` before `json.loads`.
- Treat Gmail as supporting evidence; source PDFs, leases, closing disclosures, homestead applications, and official docs win for exact dates.
- If `gws auth status` works but Hermes’ older `google_api.py --check` path says not authenticated, use `gws`; do not stop on the older token path.

### Driving `gws` from inside another layer (Python, `execute_code`, `ssh`)

`gws` takes its arguments as JSON — `--params '{"userId":"me","q":"..."}'` — so every wrapper
around it adds a quoting layer. Python string → shell → `ssh` → remote shell → gws is four layers,
and the fourth silently mangles quotes so the call returns nothing or `400` while looking like it
ran. The tell is a tool call that exits 0 with empty output, repeatedly, while you re-escape the
same JSON.

**Rule: one layer only, and it must be a file.** Write a small script with `write_file`, then run
that file. Do not build the JSON inline.

```bash
#!/bin/bash
# /tmp/msgmeta.sh — print From/Subject/Date for a list of message ids
export SSL_CERT_FILE="$HOME/.agent-vault/mitm-ca.pem"
export SSL_CERT_DIR="$HOME/.agent-vault"
for id in "$@"; do
  gws gmail users messages get \
    --params "{\"userId\":\"me\",\"id\":\"$id\",\"format\":\"metadata\",\"metadataHeaders\":[\"From\",\"To\",\"Subject\",\"Date\"]}" \
  | python3 -c "import sys,json; d=json.load(sys.stdin); h={x['name']:x['value'] for x in d['payload']['headers']}; print('$id |', h.get('Date','')[:17], '|', h.get('From','')[:38], '|', h.get('Subject','')[:70])"
done
```

Then `bash /tmp/msgmeta.sh <id1> <id2> ...`, and for the remote case
`scp /tmp/x.py 127.0.0.1:/tmp/ && ssh 127.0.0.1 'python3 /tmp/x.py'`. Args and ids pass through
shell expansion at exactly one level. This is also the right shape for a SQLite probe or any other
multi-quote command against a store you have not opened before.

When looping over many ids, prefer one batched script call over one tool call per message — the
per-call overhead, not the API, is what burns the budget.



The `gws gmail +send` / `+reply` helpers are good for text-only mail. For attachments, create a complete RFC 2822/MIME message and upload it through the raw Gmail endpoint or draft endpoint.

Reliable draft pattern:

```python
from email.message import EmailMessage
from email.utils import formatdate

msg = EmailMessage()
msg['To'] = 'recipient@example.com'
msg['From'] = 'me@example.com'
msg['Subject'] = 'Subject'
msg['Date'] = formatdate(localtime=True)
msg.set_content('Body')
with open('/path/doc.pdf', 'rb') as f:
    msg.add_attachment(f.read(), maintype='application', subtype='pdf', filename='doc.pdf')
with open('/tmp/reply.eml', 'wb') as f:
    f.write(msg.as_bytes())
```

```bash
gws gmail users drafts create \
  --params '{"userId":"me"}' \
  --json '{"message":{"threadId":"THREAD_ID"}}' \
  --upload /tmp/reply.eml \
  --upload-content-type message/rfc822
```

For threaded replies, set `In-Reply-To` and `References` headers in the `.eml`, and pass the Gmail `threadId` in the JSON body. Verify before reporting success:

```bash
gws gmail users drafts get \
  --params '{"userId":"me","id":"DRAFT_ID","format":"full"}' \
  --format json
```

Check recipient headers, subject, `threadId`, `DRAFT` label, and attachment filename/size. Do not send external emails with personal documents without explicit user approval.

### Calendar

```bash
# List events (defaults to next 7 days)
$GAPI calendar list
$GAPI calendar list --start 2026-03-01T00:00:00Z --end 2026-03-07T23:59:59Z

# Create event (ISO 8601 with timezone required)
$GAPI calendar create --summary "Team Standup" --start 2026-03-01T10:00:00-06:00 --end 2026-03-01T10:30:00-06:00
$GAPI calendar create --summary "Lunch" --start 2026-03-01T12:00:00Z --end 2026-03-01T13:00:00Z --location "Cafe"
$GAPI calendar create --summary "Review" --start 2026-03-01T14:00:00Z --end 2026-03-01T15:00:00Z --attendees "alice@co.com,bob@co.com"

# Delete event
$GAPI calendar delete EVENT_ID
```

#### Host-account preflight for Calendar/Meet invites

When the user names a specific host account for a Calendar/Meet event, verify the authenticated account before creating anything. Do not silently create the event from a different primary calendar, especially for paid Meet/recording use cases.

```bash
gws auth status | jq -r '.user // .auth_method // empty'
gws calendar calendarList list --params '{"showHidden":true}' --format json \
  | jq -r '.items[] | [.id,.summary,.accessRole,.primary,.timeZone] | @tsv'

# Note: in gws v0.22.5, `gws auth status` already returns JSON and `--format json` is rejected.
```

If the required host account is not the authenticated `gws` user or an owned writable calendar, report the exact blocker and the fastest unblock: authenticate that account with `gws auth login -s calendar,gmail,drive` or use a browser profile/session for that account. Keep a ready-to-run `events.insert` JSON payload if attendee emails or host auth are missing, but label it as a template, not a completed invite.

For Meet links through the raw Calendar API, include `conferenceDataVersion=1` in params and a `conferenceData.createRequest` body with a stable request ID.

#### Adding a missing calendar scope (the 401 that is really a scope gap)

`gws auth status` can report `token_valid: true` on a token that simply has no Calendar scope;
the calendar call then fails with the misleading `401 Access denied. No credentials provided.
Run 'gws auth login'`. Read the `scopes` array in `gws auth status` before blaming credentials —
a working Gmail/Drive/Docs/Tasks token that omits `googleapis.com/auth/calendar` produces exactly
that error.

**Check the scopes before believing the error.** If `gws auth status` DOES list
`googleapis.com/auth/calendar` and the call still returns `401 Access denied. No credentials
provided`, the API never ran — gws failed to reach the token endpoint over TLS through the
127.0.0.1:14322 vault proxy. Fix it with the CA export from
`references/gws-tls-and-auth-failures.md` instead of re-running `gws auth login` (re-consent will
not help and burns a user click):

```bash
export SSL_CERT_FILE="$HOME/.agent-vault/mitm-ca.pem" SSL_CERT_DIR="$HOME/.agent-vault"
gws calendar +insert --summary "..." --start ... --end ... --format json
```

If `mitm-ca.pem` alone still yields `UnknownIssuer` on Gmail calls, use the bundle instead —
`SSL_CERT_FILE="$HOME/.agent-vault/combined-ca.pem"` (verified working for `gws gmail users
messages list/get`).

Same root cause shows up as `Failed to get token: ... invalid peer certificate: UnknownIssuer` on
Gmail calls, so treat "unknown" auth failures as TLS first and scope second.

**Do not detour into Calendar.app, EventKit, or `computer_use` for the write.** Commands run from
Hermes live in a non-GUI session: `osascript` to Calendar hangs and dies at exit 124, EventKit's
`requestFullAccessToEvents` never fires its callback (the script prints `calendars=0`) because TCC
cannot even raise the prompt, and `open -a Calendar file.ics` imports nothing. Repairing the CA
takes one command; the GUI path burns a dozen calls and still creates zero events. Only after the
CLI insert succeeds is it worth checking how the event renders.

To add only Calendar:

```bash
gws auth login -s calendar      # prints an accounts.google.com URL, then blocks on the callback
open -a "Google Chrome" "<printed URL>"
```

- Run it as a tracked background process and leave it alive: it owns the
  `redirect_uri=http://localhost:<port>` listener, so if the process dies the consent succeeds
  but the code is never exchanged.
- The consent must be completed **on the same host** (localhost redirect) and in the user's own
  Chrome profile. The Hermes browser profile is normally signed out of Google, so opening the
  URL there lands on the account picker and wastes a round trip.
- If you get the account picker instead of the consent screen, the profile has no Google session:
  hand the URL to the user rather than attempting a sign-in.
- Adding a scope keeps the existing ones. Never run `gws auth logout` first (see the destructive
  logout note above).

#### Never trust a `gws` write by its exit status

`gws calendar +insert` exits **0** while printing `{"error": {"code": 401, ...}}`, and the helper's
JSON does not always carry the created event `id` (a `d.get('id')` of `None` proves nothing either
way). Grep stdout for `"error"`, then prove the write by reading it back — `gws calendar +agenda
--days N` or `events list` over a narrow `timeMin`/`timeMax` window — before telling the user the
event exists. Same rule for multi-leg itineraries: create all legs, then verify all legs in one
read-back, because a partial batch looks like success line by line.

For flight itineraries, create one event per leg with each airport's own UTC offset (outbound
FLL `-05:00` → DEN `-07:00` → NRT `+09:00`, return the reverse), title `✈️ <flight no> <FROM> →
<TO>`, and put the connection time and fare restrictions in the description. Timezone-correct
legs reconstruct the trip; a single "trip" event does not.

### Drive

```bash
$GAPI drive search "quarterly report" --max 10
$GAPI drive search "mimeType='application/pdf'" --raw-query --max 5
```

### Contacts

```bash
$GAPI contacts list --max 20
```

### Sheets

```bash
# Read
$GAPI sheets get SHEET_ID "Sheet1!A1:D10"

# Write
$GAPI sheets update SHEET_ID "Sheet1!A1:B2" --values '[["Name","Score"],["Alice","95"]]'

# Append rows
$GAPI sheets append SHEET_ID "Sheet1!A:C" --values '[["new","row","data"]]'
```

### Docs

```bash
$GAPI docs get DOC_ID
```

## Output Format

Most commands return JSON, but some `gws` invocations may print a keyring/status banner such as `Using keyring backend: keyring` before the JSON. When parsing programmatically, strip everything before the first `{` or `[` instead of assuming stdout starts as pure JSON. Key fields:

- **Gmail search**: `[{id, threadId, from, to, subject, date, snippet, labels}]`
- **Gmail get**: `{id, threadId, from, to, subject, date, labels, body}`
- **Gmail send/reply**: `{status: "sent", id, threadId}`
- **Calendar list**: `[{id, summary, start, end, location, description, htmlLink}]`
- **Calendar create**: `{status: "created", id, summary, htmlLink}`
- **Drive search**: `[{id, name, mimeType, modifiedTime, webViewLink}]`
- **Contacts list**: `[{name, emails: [...], phones: [...]}]`
- **Sheets get**: `[[cell, cell, ...], ...]`

## Google Account Security Triage

When Max sends a Google/Gmail recovery or suspicious sign-in prompt screenshot, load `references/google-account-security-prompt-triage.md` before answering. Default posture: if Max did not initiate the action, tell him to deny it immediately, do not ask for codes, and inspect only through authenticated/official Google surfaces. If local Google OAuth/browser auth is unavailable, say that plainly and give the shortest safe self-check path.

## Rules

1. **Never send email or create/delete events without confirming with the user first.** Show the draft content and ask for approval. An explicit instruction to "reply to this email", "send it", or "add to my calendar" IS the approval — execute it, then report what was sent or created. Do not re-ask on a request that already names the action.
2. **Check auth before first use** — run `setup.py --check`. If it fails, guide the user through setup.
3. **Use the Gmail search syntax reference** for complex queries — load it with `skill_view("google-workspace", file_path="references/gmail-search-syntax.md")`.
4. **Calendar times must include timezone** — always use ISO 8601 with offset (e.g., `2026-03-01T10:00:00-06:00`) or UTC (`Z`).
5. **Respect rate limits** — avoid rapid-fire sequential API calls. Batch reads when possible.
6. **When the user asks to "draft an email" or "send X to Y", do not ask "which CLI"** — try the right one in this order: `gws gmail +send` if the message targets the work account, `gog send` if it targets personal Gmail or gws auth is broken, `gws` raw draft API if attachments are needed. Only ask the user if the routing is genuinely ambiguous (e.g. "should this go from work or personal?"). The user expects the agent to know gws and gog are available.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `NOT_AUTHENTICATED` | Run setup Steps 2-5 above. For read-only evidence gathering on Max's Mac, you may also use the local Apple Mail `.emlx` cache as a temporary fallback, clearly labeling it as supporting evidence rather than live Gmail API coverage. |
| `REFRESH_FAILED` | Token revoked or expired — redo Steps 3-5 |
| `HttpError 403: Insufficient Permission` | Missing API scope — `$GSETUP --revoke` then redo Steps 3-5 |
| `HttpError 403: Access Not Configured` | API not enabled — user needs to enable it in Google Cloud Console |
| `ModuleNotFoundError` | Run `$GSETUP --install-deps` |
| Advanced Protection blocks auth | Workspace admin must allowlist the OAuth client ID |

## Revoking Access

```bash
$GSETUP --revoke
```

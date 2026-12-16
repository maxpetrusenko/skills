# Message forensics — resolving a context-free reply

Validated 2026-08-07 on maxiclaw (WhatsApp "Yes" case: fresh thread, no reply_to,
referent was an older webui session's unanswered questions). All paths/commands
below are local to maxiclaw.

## 1. Is the message actually context-free?

```bash
grep "inbound message" ~/.hermes/logs/gateway.log | tail -5
# e.g. 2026-08-07 16:22:56 ... msg='Yes' reply_to_id=None reply_to_text=''
# Empty reply_to fields = the user is replying to something seen on ANOTHER
# surface, not continuing this thread.
```

## 2. Is the thread brand new?

```python
import json
d = json.load(open('/Users/maxsmacmini/.hermes/sessions/sessions.json'))
for k, v in d.items():
    if any(s in k for s in ('whatsapp', 'telegram', 'matrix')):
        print(k, '->', v.get('session_id'), v.get('created_at'))
# created_at == inbound message timestamp  =>  thread was created BY this message;
# there is no in-thread history to search.
```

## 3. Recent sessions across ALL surfaces

```bash
sqlite3 ~/.hermes/state.db \
  "SELECT id, source, chat_id, datetime(started_at,'unixepoch','localtime') AS started, message_count \
   FROM sessions ORDER BY started_at DESC LIMIT 20;"
```

- `source` values seen: cli, cron, webui, tool, whatsapp. The referent is almost
  always the newest NON-cron session whose last assistant message asked the user
  something (an unanswered clarify or a final "what I need from you").
- `chat_id` on whatsapp rows is the user's `@lid` id; `session_key` column holds
  `agent:main:<platform>:dm:<bridge-number>`.

## 4. Read the candidate session's tail

```bash
sqlite3 ~/.hermes/state.db \
  "SELECT role, substr(content,1,400) FROM messages WHERE session_id='<id>' ORDER BY rowid DESC LIMIT 12;"
```

or `session_search(session_id='<id>')`. Look for the last user instruction and the
last assistant message: the pending ask is usually spelled out there.

## 5. Channel freshness (WhatsApp bridge)

```bash
ls -lt ~/.hermes/logs/whatsapp-pair-*.log ~/.hermes/logs/pair-code-*.log
```

- `whatsapp-pair-*.log` shows QR/connect events; a `connected` line includes the
  bridge's WhatsApp id (`<number>:4@s.whatsapp.net`).
- Bridge binary: `~/.hermes/hermes-agent/scripts/whatsapp-bridge/bridge.js`;
  credentials/session dir: `~/.hermes/whatsapp/session`.
- A first message arriving minutes after a fresh pairing is plausibly a
  connectivity test — say so, don't over-infer.

## 6. "Continue the thread" from the CLI — no referent at all

The referent is a SESSION, so there is nothing on disk to grep. Two cheap read-only
queries settle it (open the DB with `file:...?mode=ro` so a 3 GB live state.db is never
locked or mutated).

```bash
# candidates by LAST ACTIVITY, not by started_at
sqlite3 "file:$HOME/.hermes/state.db?mode=ro" \
  "SELECT session_id, max(id) AS last_id, count(*) FROM messages GROUP BY session_id ORDER BY last_id DESC LIMIT 8;"

# every user turn of one session, in order — what he asked, and whether anything is unanswered
sqlite3 "file:$HOME/.hermes/state.db?mode=ro" \
  "SELECT id, role, substr(content,1,300) FROM messages WHERE session_id='<id>' AND role='user' ORDER BY id;"
```

- **A session whose LAST message is a user turn is STALLED** — that turn never ran (provider
  dropped, process killed, pane left waiting). A session whose last message is the assistant's own
  question is merely parked waiting on him. "Continue the thread" means the stalled one; an open
  question from the assistant is not a thread he is waiting to resume.
- **The same short message can land in two sessions** — a liveness ping typed into a pane that was
  already dead, then again in a fresh session. Duplicate text and timestamp ties do not identify the
  thread; the unanswered user turn does.
- **`session_search` truncates and can spill.** Read mode returns the first ~20 plus the last ~10
  messages of a long session; scroll mode needs an `around_message_id` that actually exists (a large
  sentinel id errors out); a wide window over a big session can spill its entire result to
  `~/.hermes/cache/spillover/`. Parse that file in python and print role/content rather than
  re-requesting the same window, and use `session_search` only when you need the tool calls or tool
  output from the middle of a session.
- **After locating the thread, rebuild its state from artifacts** (worktrees, branch vs `origin/main`,
  dirty files, the project's own `--check`), never from the transcript: a transcript records intentions
  and can end mid-flight, while the working tree records what actually exists. Report the measured gap
  and the remaining chain, and say which thread you read the ask as.

## Judgment rules (the actual lesson)

- A one-word approval is NOT consent for external identity-bearing actions: job
  applications, legal/government forms with attestations, payments, public writes.
  Locate the referent; if still ambiguous, `clarify` with 2-4 sharp options.
- `clarify` on WhatsApp DM times out after ~10 min (`user_response` =
  `"[user did not respond within 10m]"`). When the user is away, follow it with a
  compact plain-text recap listing the candidate referents and exactly which data
  you need (e.g. "meal app needs income figures; Upwork needs your login; staff
  job needs SSN/history") so the reply can be one short message.

---
name: imessage
description: Send and receive iMessages/SMS via the imsg CLI on macOS.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [iMessage, SMS, messaging, macOS, Apple]
prerequisites:
  commands: [imsg]
---

# iMessage

Use `imsg` to read and send iMessage/SMS via macOS Messages.app.

## Prerequisites

- **macOS** with Messages.app signed in
- Install: `brew install steipete/tap/imsg`
- Grant Full Disk Access for terminal (System Settings → Privacy → Full Disk Access)
- Grant Automation permission for Messages.app when prompted

## When to Use

- User asks to send an iMessage or text message
- Reading iMessage conversation history
- Checking recent Messages.app chats
- Sending to phone numbers or Apple IDs

## When NOT to Use

- Telegram/Discord/Slack/WhatsApp messages → use the appropriate gateway channel
- Group chat management (adding/removing members) → not supported
- Bulk/mass messaging → always confirm with user first

## Quick Reference

### List Chats

```bash
imsg chats --limit 10 --json
```

### View History

```bash
# By chat ID
imsg history --chat-id 1 --limit 20 --json

# With attachments info
imsg history --chat-id 1 --limit 20 --attachments --json
```

### Read-only Messages DB fallback

If `imsg` is unavailable (it is NOT installed by default on most Macs — `brew install steipete/tap/imsg` is required), the local macOS Messages database is still readable directly. Use SQLite in **read-only** mode for investigation tasks; never modify `chat.db`.

**A. List chats ranked by message volume** (so you can find unnamed group chats — most iMessage groups have no `display_name` in the DB, so you have to identify them by content):

```bash
DB="$HOME/Library/Messages/chat.db"
sqlite3 -readonly "$DB" "
select c.ROWID, c.chat_identifier, c.display_name, count(*) as msgs
from chat c join chat_message_join cmj on c.ROWID=cmj.chat_id
group by c.ROWID order by msgs desc limit 30;"
```

**B. Find which chat contains a keyword** (PIV, training, orientation, etc.):

```bash
sqlite3 -readonly "$DB" "
select distinct cmj.chat_id, c.chat_identifier, c.display_name
from message m
join chat_message_join cmj on m.ROWID=cmj.message_id
join chat c on cmj.chat_id=c.ROWID
where m.text like '%KEYWORD%' limit 20;"
```

**C. Pull the thread with sender attribution** (REQUIRED for "who do I follow up with" questions):

```bash
DIV=1000000000  # Apple Cocoa NSDate divisor; never use a different value
DB="$HOME/Library/Messages/chat.db"
sqlite3 -readonly "$DB" "
select datetime(m.date/$DIV + strftime('%s','2001-01-01'),'unixepoch','localtime') as dt,
       case when m.is_from_me=1 then 'ME' else coalesce(h.id,'') end as who,
       substr(replace(replace(m.text,char(10),' | '),char(13),' '),1,500) as text
from message m
left join handle h on m.handle_id=h.ROWID
join chat_message_join cmj on m.ROWID=cmj.message_id
where cmj.chat_id in (select ROWID from chat where chat_identifier='CHAT_ID_FROM_STEP_A')
order by m.date desc
limit 50;"
```

**D. List distinct senders in a chat with message counts** (helps name the most active peers):

```bash
sqlite3 -readonly "$DB" "
select distinct coalesce(h.id,'') as sender, count(*) c
from message m
left join handle h on m.handle_id=h.ROWID
join chat_message_join cmj on m.ROWID=cmj.message_id
where cmj.chat_id in (select ROWID from chat where chat_identifier='CHAT_ID')
group by sender order by c desc;"
```

**PITFALLS**

- The date divisor is `1000000000` (10⁹), not `1000000`. Apple stores `NSDate` as nanoseconds since 2001-01-01. If you see 2286-xx-xx dates in your output, the divisor is wrong.
- Do NOT type the divisor inside a heredoc that goes through any redaction/logging layer (it can get mangled). Put it in a `DIV=1000000000` env var or hardcode the number inside the SQL.
- Sender `h.id` is a phone number or email — partial numbers are fine for the user to identify, but never echo them to a third party.
- `chat_identifier` is the chat_id you pass to `imsg history --chat-id`. It can be a phone number (1:1), a `chat[ID]` (legacy group), or a `+1[REDACTED PHONE]@g.us`-style iMessage group ID.
- The `display_name` field is empty for most iMessage groups. Do not assume a chat is empty just because `display_name` is null — look at message count.
- When `imsg` IS installed, prefer it. The sqlite fallback is for read-only triage only and has no send/watch support.

### Send Messages

```bash
# Text only
imsg send --to "+14155551212" --text "Hello!"

# With attachment
imsg send --to "+14155551212" --text "Check this out" --file /path/to/image.jpg

# Force iMessage or SMS
imsg send --to "+14155551212" --text "Hi" --service imessage
imsg send --to "+14155551212" --text "Hi" --service sms
```

### Watch for New Messages

```bash
imsg watch --chat-id 1 --attachments
```

## Service Options

- `--service imessage` — Force iMessage (requires recipient has iMessage)
- `--service sms` — Force SMS (green bubble)
- `--service auto` — Let Messages.app decide (default)

## Rules

1. **Always confirm recipient and message content** before sending
2. **Never send to unknown numbers** without explicit user approval
3. **Verify file paths** exist before attaching
4. **Don't spam** — rate-limit yourself

## Example Workflow

User: "Text mom that I'll be late"

```bash
# 1. Find mom's chat
imsg chats --limit 20 --json | jq '.[] | select(.displayName | contains("Mom"))'

# 2. Confirm with user: "Found Mom at +1555123456. Send 'I'll be late' via iMessage?"

# 3. Send after confirmation
imsg send --to "+1555123456" --text "I'll be late"
```

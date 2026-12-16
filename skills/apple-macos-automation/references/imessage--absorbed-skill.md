# Absorbed skill: imessage

Original active skill package: `apple/imessage`. Archived package will be under `.archive/umbrella-pass-20260604-163916/apple/imessage`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `imessage--` prefix when present.

Support files re-homed:

---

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

If `imsg` is unavailable but the local macOS Messages database is readable, use SQLite in read-only mode for investigation-only tasks. This is useful for security-alert triage, recovering a recent group thread, or pulling a specific sender's recent messages without sending.

```bash
DB="$HOME/Library/Messages/chat.db"
# Always pass the Cocoa-epoch divisor as a shell variable. If the literal token
# ever gets redaction-filtered in tool output the SQL silently fails; a
# variable survives intact.
DIV=[REDACTED PHONE]
sqlite3 -readonly "$DB" "
select datetime(m.date/$DIV + strftime('%s','2001-01-01'),'unixepoch','localtime') as dt,
       coalesce(h.id,'') as sender,
       substr(replace(replace(m.text,char(10),' '),char(13),' '),1,240) as text
from message m
left join handle h on m.handle_id=h.ROWID
where h.id like '%[REDACTED PHONE]%'
   or m.text like '%Cash App%'
   or m.text like '%new device login%'
order by m.date desc
limit 25;"
```

Keep this fallback read-only. Do not modify `chat.db`; do not dump whole conversations when a focused query answers the question.

#### Finding a specific group chat (unnamed groups)

iMessage group chats with no display name (common — most ad-hoc group iMessages never get a name) have a `chat_identifier` of the form `chat<hex>`, e.g. `chat17755366120473463`. To pull a thread by topic instead of by ROWID:

```bash
DIV=[REDACTED PHONE]
sqlite3 -readonly "$HOME/Library/Messages/chat.db" "
select datetime(m.date/$DIV + strftime('%s','2001-01-01'),'unixepoch','localtime') as dt,
       case when m.is_from_me=1 then 'ME' else coalesce(h.id,'') end as who,
       substr(replace(replace(m.text,char(10),' | '),char(13),' '),1,500) as text
from message m
left join handle h on m.handle_id=h.ROWID
join chat_message_join cmj on m.ROWID=cmj.message_id
join chat c on cmj.chat_id=c.ROWID
where c.chat_identifier='chat17755366120473463'
order by m.date desc
limit 50;"
```

Pitfalls when scanning group threads:

- The `chat` table has a blank `display_name` for unnamed iMessage groups. Don't filter on it; identify by `chat_identifier`.
- Senders in `handle.id` are partial phone numbers in `+1...` form. Don't assume a full E.164 is on disk; if you need the rest, ask the user before redacting it back.
- `m.is_from_me = 1` is the only reliable way to find your own messages — your own handle ROWID is not 0.
- For topic search across all chats (useful when the user says "the gov group" or "the work chat"), use `text like '%keyword%'` and join `chat_message_join` so you can show the chat id next to each hit.
- The Cocoa-epoch divisor is `[REDACTED PHONE]` (Apple NSDate seconds since 2001-01-01). Always pull it from a shell variable, not as a literal in the SQL string, since redaction layers can swallow the numeric token.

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

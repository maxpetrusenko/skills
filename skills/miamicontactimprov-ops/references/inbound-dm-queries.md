# Answering "what did <person> say" and "who's committed" from the CI WhatsApp store

Max regularly asks what a specific dancer, venue contact, or partner last sent, and whether someone
followed through on something they promised in chat. The answer is in the sender host's WhatsApp
store, not in the ledger (the ledger is outbound only) and not in Gmail.

## Which database to open

On the host that owns the CI lane (the main Mac, `~/Desktop/CI/scripts/sender/`):

| File | Reality |
|---|---|
| `~/.wacli/wacli.db` | **The real message store.** ~75 MB, tables for chats, contacts, messages. |
| `~/.wacli/messages.db` | 0-byte placeholder — queries return no tables, which reads as "empty store". |
| `~/.wacli/store.db` | 0-byte placeholder, same trap. |
| `~/.wacli/session.db` | Auth/session only; no message text. |

Open read-only so the live sender's WAL is never disturbed:

```python
import sqlite3
c = sqlite3.connect("file:/Users/<user>/.wacli/wacli.db?mode=ro", uri=True)
```

Relevant tables: `chats` (`jid`, `kind`, `name`, `last_message_ts`, `unread_count`),
`contacts` (`jid`, `phone`, `push_name`, `full_name`, `first_name`), `messages` (`chat_jid`,
`chat_name`, `sender_jid`, `sender_name`, `ts`, `from_me`, `text`, `display_text`, `media_type`,
`filename`), `groups`, `group_participants`, and a `messages_fts` index over the same text.

## Finding a person

Search `chats` **before** `contacts`, and match on a saved-name pattern:

```sql
select jid, kind, name, last_message_ts, unread_count
from chats where lower(name) like '%<q>%' order by last_message_ts desc limit 15;
```

Why chats first: a person Max talks to gets a saved chat name (`Martin Dancer CI`, `Social`,
`Miami contact improv`), which is what he will call them. The `contacts` table returns every
address-book collision — a search for one first name matched a dozen Martina/Martinez entries and
buried the one that mattered. `contacts` is for filling in a phone number or a second alias after
the chat is found.

Use the FTS index when the name is unknown and only a topic is:

```sql
select chat_name, sender_name, datetime(ts,'unixepoch','localtime'), from_me,
       substr(coalesce(display_text, text, ''), 1, 200)
from messages where messages_fts match '<phrase>' order by ts desc limit 20;
```

## Reading a DM thread

```sql
select datetime(ts,'unixepoch','localtime'), from_me,
       coalesce(display_text, text, ''), media_type, filename
from messages where chat_jid = '<jid>' order by ts desc limit 45;
```

Read newest-first, then narrate oldest-to-newest. Two details that carry most of the meaning:

- `from_me` distinguishes an actual reply from an inbound message; a wall of `from_me = 0` rows is
  a thread the user has not answered.
- `media_type` / `filename` explain the gaps. A conversation that appears to skip is usually
  images or audio; report "sent an image" rather than "said nothing".

## Contracts and commitments hide in these threads

When the question is "is X still on for Y", the commitment is usually three or four messages before
the last one, phrased as an offer. Read the whole recent window, then state the open loop
explicitly — who promised what, on what date, and what has not happened since. That is the answer
Max actually needs; the last message alone is rarely it.

## Luma side

`python3 scripts/luma events` on the CI root prints `start_utc, slug, event_id, name` for upcoming
events — use it to name the next date before quoting it, and never reuse a slug from a page footer,
which is often the previous week. `scripts/luma guests <event> --json` gives registrations.

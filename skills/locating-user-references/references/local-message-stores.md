# Local message stores on this Mac (iMessage/SMS + WhatsApp)

Read-only forensics over the consumer message databases. Use when the question is "what did <person>
send about <place / time / price / address>" — quotes, addresses, prices and appointment times arrive
by SMS/iMessage and WhatsApp, not by mail. The Messages lane in `apple-local-automation` covers the
`imsg` CLI (sending, and history when it is installed); this file is the DB-level depth for when it is not.

## Where the data lives

| Store | Path |
|---|---|
| iMessage + SMS | `~/Library/Messages/chat.db` |
| WhatsApp | `~/Library/Group Containers/group.net.whatsapp.WhatsApp.shared/ChatStorage.sqlite` |
| Telegram Desktop | `~/Library/Application Support/Telegram Desktop/` (cache; last-resort lane) |
| Name ↔ number | `~/Library/Application Support/AddressBook/` |

Always open read-only: `sqlite3 -readonly "$DB" "..."`, or in Python
`sqlite3.connect(f"file:{path}?mode=ro", uri=True)`. Never write; the owning app holds the live file.

## iMessage: the body is in `attributedBody`, not `text`

Since macOS Ventura, `message.text` is NULL for most messages — the content is an NSAttributedString
archive in the `attributedBody` BLOB. A keyword hunt over `text` alone reports "not found" for a thread
that is right there. Search both columns:

```sql
select cmj.chat_id,
       datetime(m.date/1000000000 + 978307200,'unixepoch','localtime') as dt,
       m.is_from_me, m.text, m.attributedBody
from message m
join chat_message_join cmj on m.ROWID = cmj.message_id
where lower(coalesce(m.text,'')) like '%term%'
   or lower(cast(m.attributedBody as text)) like '%term%'
order by m.date desc limit 40;
```

Dates: `message.date` is nanoseconds since 2001-01-01 → divide by 1000000000 and add 978307200 for unix
epoch. A divisor of 1000000 yields year-2286 timestamps. Keep the divisor in a `DIV=` variable or
hardcode it inside the SQL; do not push it through a heredoc a redaction layer may rewrite.

### Extracting the text from the blob

```python
import re
def body(blob):
    if not blob:
        return ''
    s = blob.decode('utf-8', 'ignore')
    parts = re.findall(r'NSString\x01?\s*(.{0,800}?)[\x00]', s)
    return ' / '.join(p.strip() for p in parts if p.strip())
```

The regex misses messages whose text is split across several `NSString` runs — contractions, and any
substring the OS data-detected (an address arrives as `8275 s Dixie Hwy` + `Miami Fl 33143` as two
separate strings). Fallback for those: decode `latin-1`, pull printable runs, and READ them:

```python
strs = [x.strip() for x in re.findall(r'[ -~\n]{5,}', s) if len(x.strip()) > 5]
```

The human text is in there among `streamtyped`, `NSDictionary`, `NSNumber`, `DDScannerResult` and base64
noise. Read it; do not try to parse the archive properly.

### Chats and threads

```sql
-- find an unnamed group by content (display_name is usually NULL)
select c.ROWID, c.chat_identifier, c.display_name, count(*) n
from chat c join chat_message_join cmj on c.ROWID = cmj.chat_id join message m on m.ROWID = cmj.message_id
group by c.ROWID order by n desc limit 30;

-- recently active chats, inbound only: one row per counterparty. A same-day outreach burst to a dozen
-- businesses is a dozen chat rows; the one that matters is the one with the newest INBOUND message.
select cmj.chat_id, max(m.date/1000000000 + 978307200) last, count(*) n
from message m join chat_message_join cmj on m.ROWID = cmj.message_id
where m.is_from_me = 0 group by cmj.chat_id order by last desc limit 30;
```

`chat_identifier` is what `imsg history --chat-id` wants. Sender `handle.id` is a phone number or Apple
ID — redact it in anything echoed back or written to a file.

## WhatsApp

`ZWAMESSAGE` holds rows, `ZWACHATSESSION` the counterparty.

```sql
select datetime(cast(m.ZMESSAGEDATE as integer) + 978307200,'unixepoch','localtime') dt,
       c.ZPARTNERNAME, c.ZCONTACTJID, m.ZISFROMME, substr(m.ZTEXT,1,300)
from ZWAMESSAGE m left join ZWACHATSESSION c on m.ZCHATSESSION = c.Z_PK
where cast(m.ZMESSAGEDATE as integer) + 978307200 > cast(strftime('%s','2026-09-16') as integer)
order by m.ZMESSAGEDATE desc limit 60;
```

`ZTEXT` is NULL for media-only rows. JID suffix tells you the shape: `@g.us` group, `@s.whatsapp.net` /
`@lid` 1:1, `.status` status broadcast. Same 2001 epoch as iMessage.

## The date-filter pitfall that silently returns nothing (bites both stores)

`strftime('%s','2026-09-16')` returns TEXT. Comparing it to an INTEGER column returns NO rows and no
error — SQLite's type ordering puts every INTEGER below every TEXT, so the predicate is false for every
row. Wrap it: `cast(strftime('%s','2026-09-16') as integer)`. Recognise the symptom: a "today / last N
days" query comes back empty while the same query with the date clause removed returns rows.

## Reading and reporting rules

- Never `select *` and dump a conversation. Filter by chat, term, or time window; print `substr(text,1,300)`.
- Redact phone numbers and emails from anything reported back to the user or persisted to a file.
- Re-read candidate threads right before answering — a counterparty reply can land while you are still
  searching (that is how an appointment address arrives).
- Sending is a separate, confirmed action: confirm recipient and exact text first, never bulk-message,
  never text unknown numbers.

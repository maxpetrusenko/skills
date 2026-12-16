# Read-only iMessage `chat.db` forensics

Use when the ask needs filtering the `imsg` CLI cannot express, or when `imsg` is not installed. Open read-only, always:

```python
con = sqlite3.connect("file:" + os.path.expanduser("~/Library/Messages/chat.db") + "?mode=ro", uri=True)
```

## Decode the message body

`text` is NULL for a large share of rows. The body lives in `attributedBody`, an NSKeyedArchiver streamtyped blob: the `NSString` marker, then `\x01\x94\x84\x01+`, then a one-byte length, then UTF-8 bytes.

```python
def ab(blob):
    if blob is None:
        return None
    if isinstance(blob, str):
        blob = blob.encode('utf-8', 'surrogateescape')
    i = blob.find(b'NSString')
    if i == -1:
        return None
    j = blob.find(b'\x01\x94\x84\x01+', i)
    if j == -1:
        return None
    k = j + 5
    return blob[k+1:k+1+blob[k]].decode('utf-8', 'replace')

body = row_text or ab(row_attributedbody)
```

A `LIKE` over `text`, or over `cast(attributedBody as text)`, misses these rows and returns zero — which reads as "they never said it". Decode in Python and filter there; that also removes any doubt about `LIKE` behaviour on Cyrillic and other non-ASCII scripts.

## Dates

Apple epoch is nanoseconds since 2001-01-01.

```sql
datetime(m.date/1000000000 + CAST(strftime('%s','2001-01-01') AS INTEGER),'unixepoch','localtime')
```

Filter with `date(...) BETWEEN 'YYYY-MM-DD' AND 'YYYY-MM-DD'` or `>= date('now','localtime','-40 days')`.

**Never write `m.date > strftime('%s','2026-09-01')`.** SQLite returns `strftime` as TEXT and a number always sorts below text, so the predicate is silently false for every row and the result set is empty even though the data is there. Cast the right-hand side, or compare formatted dates.

## Find the thread

```sql
select c.ROWID, c.chat_identifier, c.display_name, count(*) n
from chat c join chat_message_join cmj on c.ROWID = cmj.chat_id
group by c.ROWID order by n desc limit 30;
```

Group chats usually have a NULL `display_name`; identify them by volume and content, not by that column. Ranked volume plus the contacts lookup below is how an anonymous giant thread gets named.

## Keyword scan across a window

```sql
select datetime(...) dt, cmj.chat_id, c.chat_identifier, m.is_from_me, m.text, m.attributedBody
from message m
join chat_message_join cmj on m.ROWID = cmj.message_id
join chat c on c.ROWID = cmj.chat_id
where date(...) BETWEEN '2025-09-01' AND '2025-10-05'
order by m.date;
```

Run a per-month histogram (`group by strftime('%Y-%m', ...)`) and one probe string you know exists before concluding there is no mention. Keep the dump in a file and grep it rather than printing thousands of rows.

## Handle -> person

```python
srcs = glob.glob(os.path.expanduser("~/Library/Application Support/AddressBook/Sources/*/AddressBook-v22.abcddb"))
# plus ~/Library/Application Support/AddressBook/AddressBook-v22.abcddb
```

```sql
select Z_PK, ZFIRSTNAME, ZLASTNAME, ZNICKNAME, ZBIRTHDAY, ZORGANIZATION from ZABCDRECORD;
select ZOWNER, ZFULLNUMBER from ZABCDPHONENUMBER;
select ZOWNER, ZADDRESS from ZABCDEMAILADDRESS;
```

Messages and contacts share the iCloud account, so the handle that looks anonymous in `chat.db` is a named record here. The record often also carries the person's birthday and their employer, free, before you search anywhere else.

## Two Macs, one account

Same account means the same chats, but the `text` column can be populated on one machine and sparse on the other. Confirm two rows are the same thread without printing the number (terminal output redacts long digit runs anyway):

```python
hashlib.sha256(chat_identifier.encode()).hexdigest()[:8]
```

Matching prefixes = same handle. Then run the query on whichever machine has the bodies.

## Reading the output

- `Loved “...”` / `Reacted 🥲 to “...”` rows are tapbacks, not the sender's words.
- Long runs of undecodable rows are media-only stretches, not gaps in sync.
- Chat history holds logistics far more than preferences. Where the ask is "what do they want", treat it as supporting evidence and expect the durable answer in the note store.

# Local Apple Mail.app read-only access (no AppleScript required)

When the user asks to "check the spam folder" or "find the onboarding email" and Mail.app is the only place the message exists, you can read it programmatically without granting Terminal AppleScript access. The data lives in two places on disk: a global SQLite index, and per-account `~/Library/Mail/V10/...` mbox bundles.

## When to use

- User asks to read email content (subject, body, headers) from the local Mac.
- AppleScript automation is denied or not authorized (the common case — Mail requires Automation permission under Privacy & Security, and Hermes terminal sessions usually don't have it).
- You need to verify whether a specific message landed in Inbox, Spam, Trash, or a custom mailbox.
- The message is too big to scroll for in Mail.app and you need a text dump.

## When NOT to use

- Sending mail — this recipe is read-only. Use `himalaya` or a Mail.app send action.
- The user only has webmail access (Gmail in a browser, O365 in a browser) and the message is not synced locally.

## Quick recipe: find a message

The global index at `~/Library/Mail/V10/MailData/Envelope Index` has every message across every account. Subjects are stored in a separate `subjects` table; the join is required.

```bash
DB="$HOME/Library/Mail/V10/MailData/Envelope Index"
sqlite3 "$DB" "
select m.ROWID, datetime(m.date_sent,'unixepoch','localtime') sent,
       s.subject, mb.url, a.address as sender
from messages m
join subjects s on m.subject=s.ROWID
join mailboxes mb on m.mailbox=mb.ROWID
left join addresses a on m.sender=a.ROWID
where s.subject like '%PIV%' or s.subject like '%orientation%'
order by m.date_sent desc limit 25;"
```

`mb.url` looks like `imap://<account-uuid>/%5BGmail%5D/All%20Mail` or `imap://<account-uuid>/INBOX`. The account UUID is a directory under `~/Library/Mail/V10/`. Each account has its own `INBOX.mbox`, `Junk.mbox`/`Spam.mbox`, `Trash.mbox`, etc.

## Quick recipe: read the body

Once you have `m.ROWID`, find the `.emlx` file. The path pattern is:

```
~/Library/Mail/V10/<account-uuid>/<mbox>.mbox/<bundle-uuid>/Data/4/3/1/Messages/<ROWID>.emlx
```

The `<bundle-uuid>` is consistent within an account (it's a Core Data / SQLite sidecar identifier — usually a single one per account). Use `find` if you're not sure:

```bash
find ~/Library/Mail/V10 -name "134282*" 2>/dev/null
```

Then parse it. **Important:** `.emlx` files start with a byte-count line followed by a newline, then the RFC-822 message. Strip it before parsing.

```python
import email
from email import policy
with open(path,"rb") as fh: raw = fh.read()
if raw[:8].strip().isdigit():
    raw = raw.split(b"\n", 1)[1]
msg = email.message_from_bytes(raw, policy=policy.default)
print("FROM:", msg["From"], "TO:", msg["To"], "CC:", msg["Cc"])
for part in msg.walk():
    if part.get_content_type() == "text/plain":
        print(part.get_content()[:5000])
        break
```

## Pitfalls

- **`.partial.emlx` means only headers are on disk.** The full body wasn't downloaded. Check the size: if the Envelope Index `messages.size` is much larger than the on-disk file, the body is gone until Mail.app re-syncs. Plan B: tell the user to open the message in Mail.app to trigger the download, then re-read.
- **Many onboarding emails from "Microsoft", "Google", "Apple" land in Spam.** Peers in onboarding group chats regularly report "I found it in spam." Always check the Spam/Junk mbox of every account that has one — `ls ~/Library/Mail/V10/<account-uuid>/` to see which mboxes exist.
- **Account UUIDs are random per Mac and per account.** Don't hard-code them. Walk `~/Library/Mail/V10/*/` and look for `INBOX.mbox` (or `Junk.mbox` for spam specifically).
- **CC fields are huge on enterprise onboarding threads** (orientation "Reply All" blasts can have 20+ recipients). Show `To` and a count, not the full list, unless the user needs the contacts.
- **HTML bodies are massive and full of inline styles.** Prefer `text/plain` parts; fall back to a tag-stripped HTML version only if there's no plain text. The `re.sub(r'<[^>]+>', ' ', payload); re.sub(r'\s+', ' ', text)` pattern is good enough.
- **Don't print full PII (phone, address, SSN) back in chat.** The provisioning P4P emails contain a home address and phone. Truncate to last 4 if the user needs verification, never echo the full value.

## Example: find the equipment-shipping email

```bash
sqlite3 ~/Library/Mail/V10/MailData/Envelope\ Index "
select m.ROWID from messages m join subjects s on m.subject=s.ROWID
where s.subject like '%Remote Access and Equipment Setup%' order by m.date_sent desc limit 1;"
# → 134282
find ~/Library/Mail/V10 -name "134282*" 2>/dev/null
# → .../Messages/134282.partial.emlx
# (only headers; warn user that body needs Mail.app to redownload)
```

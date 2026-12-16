# Local Apple Mail `.emlx` fallback

Use this when IMAP/Himalaya/Gmail API access is unavailable but the task is an email investigation on Max's macOS machine. Apple Mail keeps locally indexed Gmail/IMAP messages under `~/Library/Mail/V*/.../Messages/*.emlx`.

## When to use

- User asks to "check emails" and configured email CLIs/tokens are missing or stale.
- Need quick evidence from already-synced mail without sending or mutating anything.
- Searching for receipts, permit approvals, renewal notices, delivery failures, or historical support threads.

## Pattern

1. Search narrow first with `search_files` instead of shell `find`/`grep`:

```text
search_files(
  path="~/Library/Mail/V10",
  file_glob="*.emlx",
  pattern="Resident Parking Rate|ParkingResidentRate|PayByPhone|fortlauderdaleparking",
  output_mode="content",
  context=2,
  limit=50,
)
```

2. Read likely hits with `read_file`; `.emlx` starts with a byte-count line, then RFC822 headers/body, then Apple plist metadata.
3. For multi-message timelines, parse only the candidate file paths — do not recursively parse all of `~/Library/Mail` unless tightly bounded.
4. If MIME parts are base64/quoted-printable, a short Python `email.parser.BytesParser(policy=policy.default)` script can extract `text/plain` bodies and sort by `email.utils.parsedate_to_datetime`.

## Useful searches

- Permit / resident-rate threads: `Resident Parking Rate|Reduced Parking Rate|resident rate discount|fortlauderdaleparking\.t2hosted|ParkingResidentRate`
- PayByPhone receipts: `PayByPhone Parking Receipt|CITY OF FORT LAUDERDALE|Location Number|License Plate|Parking Cost`
- Delivery failures: `Delivery Status Notification|Message not delivered|Account inbounds disabled`

## Pitfalls

- There may be duplicate Gmail stores and localized mailbox names (`All Mail.mbox`, `Вся почта.mbox`). Search the whole `~/Library/Mail/V*` tree if the first account path misses.
- `.partial.emlx` files can still contain useful text and headers; don't ignore them.
- Receipt emails often include noisy CSS before the meaningful fields. Search for `Location Number`, `Location Name`, `License Plate`, `Parking Cost`, `Payment Date` inside the message.
- Local mail evidence is read-only and may lag server state. For current status, use the provider portal or contact the issuer after reconstructing the timeline.

# Fort Lauderdale Resident Parking Renewal

## Overview

Use this for Max's Fort Lauderdale Resident Parking Rate Program renewals. The workflow is annual and document-sensitive. The goal is to keep resident parking active for the household cars without making Max re-find documents every year.

Primary local packet:

`/Users/maxpetrusenko/Documents/Max/Car/FLL-resident-rate-Tesla-2026-packet`

Primary program page:

`https://www.fortlauderdale.gov/government/departments-i-z/transportation-and-mobility/resident-parking-rate-program`

Observed portal/login:

`https://fortlauderdaleparking.t2hosted.com/appreqs/index.aspx`
`https://fortlauderdaleparking.t2hosted.com/cmn/auth.aspx`

## When to Use

Use when Max says any of:

- renew Fort Lauderdale/FLL resident parking
- resident parking rate stopped showing in PayByPhone
- submit Tesla/Toyota for FLL resident rate
- attach registration / license / housing proof to the city email
- check the T2 parking portal
- remind or autosubmit annual parking renewal

Do not use for unrelated parking tickets, citations, or non-Fort-Lauderdale permits.

## Hard Requirements

From City email guidance:

1. Driver's license.
2. Current vehicle registration for the target car.
3. Proof of residence/ownership.
   - Owner proof: property tax bill or warranty deed.
   - Renter proof: full lease with lease terms and landlord signature.
   - Utility bills are explicitly not accepted.
4. Address must match across all required documents.
5. Program approval is valid for one year only. Prior approval does not renew automatically.

## Current Known Files

Session-specific 2026 resume notes live in `references/2026-renewal-session.md` (original skill: `references/2026-renewal-session.md`).

Packet directory:

`/Users/maxpetrusenko/Documents/Max/Car/FLL-resident-rate-Tesla-2026-packet`

## Standard Renewal Flow

1. Load related skills first:
   - `civic-permit-applications`
   - `google-workspace`
   - `ocr-and-documents`
   - optionally `gstack-setup-browser-cookies` when using a logged-in browser session.

2. Check email history — search Gmail for `fortlauderdale.gov`, `Resident Rate Program`, `Parking Services`, `Pay By Phone`, vehicle plates, and `T2 Systems`.

3. Verify the packet — use file metadata and OCR/vision only as needed. Confirm document class, current/expired status, and address match.

4. Portal path — prefer the existing T2 account/login for Max's email. Do not silently reset or create accounts.

5. Email fallback — if portal login or accepted owner proof is blocked but a city email thread is active, create or update a Gmail draft reply.

## Gmail Draft with Attachments Pattern

Text-only `gws gmail +reply` is not enough for attachments. Build a complete `.eml` and upload it as `message/rfc822`:

```bash
gws gmail users drafts update \
  --params '{"userId":"me","id":"DRAFT_ID"}' \
  --json '{"message":{"threadId":"THREAD_ID"}}' \
  --upload /tmp/fll_packet_reply.eml \
  --upload-content-type message/rfc822
```

## Browser/Cookie Notes

Hermes' normal browser tool and Playwright sessions are isolated. Being logged in through Brave does not automatically mean the agent browser is logged in.

Observed working path:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" goto 'https://fortlauderdaleparking.t2hosted.com/appreqs/index.aspx'
"$B" cookie-import-browser brave --domain fortlauderdaleparking.t2hosted.com
"$B" goto 'https://fortlauderdaleparking.t2hosted.com/appreqs/index.aspx'
"$B" text | grep 'Welcome,'
```

## Common Pitfalls

1. Treating utility bills as proof. City explicitly rejects them.
2. Treating homestead application or mortgage 1098 as guaranteed final proof.
3. Sending personal docs without approval. Draft first, verify, then ask Max to say `send`.
4. Creating duplicate T2 accounts before trying existing login/reset.
5. Claiming portal submission without a confirmation page or email.
6. Forgetting portal upload size limits (3072 KB per-file limit observed in 2026 T2 page).
7. Stopping at email fallback when portal auth is actually available.
# Absorbed skill: fll-resident-parking-renewal

Original active skill package: `productivity/fll-resident-parking-renewal`. Archived package will be under `.archive/umbrella-pass-20260604-163916/productivity/fll-resident-parking-renewal`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `fll-resident-parking-renewal--` prefix when present.

Support files re-homed:
- `references/fll-resident-parking-renewal--2026-renewal-session.md`

---

---
name: fll-resident-parking-renewal
description: Use when renewing or troubleshooting Max's Fort Lauderdale Resident Parking Rate Program for Tesla/Toyota, including packet prep, Gmail draft escalation, T2 portal login, and annual reminders.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [Fort-Lauderdale, Parking, Resident-Rate, Civic, Gmail, Documents]
    related_skills: [civic-permit-applications, google-workspace, ocr-and-documents]
---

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

Session-specific 2026 resume notes live in `references/fll-resident-parking-renewal--2026-renewal-session.md`. Load that reference before resuming the active Tesla renewal, portal upload, or Gmail draft.

Packet directory:

`/Users/maxpetrusenko/Documents/Max/Car/FLL-resident-rate-Tesla-2026-packet`

Known files there as of the 2026 renewal attempt:

- `driver_license.jpg` — driver's license, current Fort Lauderdale address.
- `tesla_registration_current_2026_RPDT79.jpg` — current Tesla registration, valid through 2026.
- `tesla_registration_expired_2025.jpg` — old/supporting only.
- `homestead_application_supporting.pdf` — property/residence support, not guaranteed accepted as final proof.
- `mortgage_1098_supporting_2025.pdf` — property/residence support, not guaranteed accepted as final proof.
- `flhsmv_tesla_renewal_confirmation_summary.pdf` — support only.
- `README_status.txt` — current packet status.

For a clean portal application, keep searching for or download an accepted property tax bill or warranty deed. Do not pretend homestead/1098 equals the city's requested owner proof unless the city accepts it.

## Standard Renewal Flow

1. Load related skills first:
   - `civic-permit-applications`
   - `google-workspace`
   - `ocr-and-documents`
   - optionally `gstack-setup-browser-cookies` when using a logged-in browser session.

2. Check email history.
   - Search Gmail for `fortlauderdale.gov`, `Resident Rate Program`, `Parking Services`, `Pay By Phone`, vehicle plates, and `T2 Systems`.
   - Read the latest city thread, not just snippets.
   - Extract status, required docs, named staff contact, and thread/message IDs.

3. Verify the packet.
   - Use file metadata and OCR/vision only as needed.
   - Confirm document class, current/expired status, and address match.
   - Update `README_status.txt` whenever a blocker changes.

4. If a fresh registration photo arrives from Max:
   - Copy it into the packet immediately with a clear filename, e.g. `tesla_registration_current_2026_RPDT79.jpg`.
   - Update `README_status.txt` so future follow-up jobs do not keep treating registration as missing.

5. Portal path.
   - Prefer the existing T2 account/login for Max's email.
   - Do not silently reset or create accounts.
   - If Max says he is logged in through Brave, use a real-browser/CDP or cookie-import path if available. Plain Hermes browser sessions are isolated and will not automatically inherit Brave cookies.
   - Submit only when all required docs are present and the final application fields are verified.

6. Email fallback.
   - If portal login or accepted owner proof is blocked but a city email thread is active, create or update a Gmail draft reply in that thread.
   - Attach only relevant documents. For full packet escalation, attach registration, driver's license, and residence/property proof/supporting docs.
   - Do not send external email with personal documents unless Max explicitly says to send.
   - Verify draft headers, thread ID, `DRAFT` label, and attachment filenames/sizes.

7. Follow-up automation.
   - If blocked, schedule a business-hours cron follow-up with a self-contained prompt.
   - Include packet path, portal URL, city thread/draft IDs, known blockers, and a rule not to claim submission unless portal/email confirmation is verified.

## Gmail Draft with Attachments Pattern

Text-only `gws gmail +reply` is not enough for attachments. Build a complete `.eml` and upload it as `message/rfc822`:

```bash
gws gmail users drafts update \
  --params '{"userId":"me","id":"DRAFT_ID"}' \
  --json '{"message":{"threadId":"THREAD_ID"}}' \
  --upload /tmp/fll_packet_reply.eml \
  --upload-content-type message/rfc822
```

Verify:

```bash
gws gmail users drafts get \
  --params '{"userId":"me","id":"DRAFT_ID","format":"full"}' \
  --format json
```

Check `To`, `Cc`, `Subject`, `In-Reply-To`, `threadId`, `DRAFT`, and all attachment filenames.

## Browser/Cookie Notes

Hermes' normal browser tool and Playwright sessions are isolated. Being logged in through Brave does not automatically mean the agent browser is logged in.

Observed working path for this portal:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" goto 'https://fortlauderdaleparking.t2hosted.com/appreqs/index.aspx'
"$B" cookie-import-browser brave --domain fortlauderdaleparking.t2hosted.com
"$B" goto 'https://fortlauderdaleparking.t2hosted.com/appreqs/index.aspx'
"$B" text | grep 'Welcome,'
```

If it shows `Welcome, MAKSYM PETRUSENKO!`, the session imported successfully. Do not print cookie values.

Possible paths:

- Best for gstack browsing: run the `gstack-setup-browser-cookies` workflow and import cookies for `fortlauderdaleparking.t2hosted.com` from Brave/Chromium if supported.
- Best for exact live user session: connect to a real Chromium-family browser via CDP when the browser was launched with remote debugging. A normal already-open Brave window usually cannot be controlled unless it was launched with remote debugging enabled.
- If cookie import/CDP is not available, ask Max to complete the portal manually or provide login/reset permission.

Never dump cookie values into logs or final replies. Report only domains and cookie counts.

## Common Pitfalls

1. Treating utility bills as proof. City explicitly rejects them.
2. Treating homestead application or mortgage 1098 as guaranteed final proof. They support the story but may not satisfy the accepted owner-proof list.
3. Sending personal docs without approval. Draft first, verify, then ask Max to say `send`.
4. Creating duplicate T2 accounts before trying existing login/reset.
5. Claiming portal submission without a confirmation page or email.
6. Letting scheduled jobs use stale blocker state after a new registration/photo is added.
7. Forgetting portal upload size limits. The 2026 T2 page showed a 3072 KB per-file limit in JavaScript; combine or shrink support PDFs when needed, and verify images are under the limit before upload.
8. Stopping at email fallback when portal auth is actually available. If Max says he is logged in through Brave, try gstack cookie import for the T2 domain before declaring portal blocked.

## Verification Checklist

- [ ] Latest city email/thread checked.
- [ ] Packet directory exists and current files are named clearly.
- [ ] Driver's license present.
- [ ] Current registration present for each target car.
- [ ] Accepted property tax bill/deed or lease present, or support docs clearly labeled as support only.
- [ ] Portal login/session verified before attempting submission.
- [ ] Gmail draft verified if using email fallback.
- [ ] Follow-up job updated with any newly solved blockers.
- [ ] Final response names draft ID, portal status, and exact remaining blocker.

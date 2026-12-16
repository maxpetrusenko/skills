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

1. Driver's license — MUST be current/valid. An expired DL is rejected (City flagged the expired DL on file in 2026-08). Verify expiry by OCR/vision before upload; the old packet DL (driver_license.jpg) expired 07/23/2024 and shows the old Miami Beach address — do not reuse.
2. Current vehicle registration for the target car.
3. Proof of residence/ownership.
   - Owner proof: property tax bill or warranty deed.
   - Renter proof: full lease with lease terms and landlord signature.
   - Utility bills are explicitly not accepted.
   - Homestead exemption / homestead application is explicitly NOT accepted as proof of residence (City confirmed 2026-08).
4. Address must match across all required documents.
5. Program approval is valid for one year only. Prior approval does not renew automatically.
6. ONE online application under Max's name covers MULTIPLE vehicles when his name appears on each registration (City confirmed 2026-08: upload both registrations in one request; no need for separate applications).

## Where Vehicle Docs Live

Canonical consolidated folder (created 2026-08-05):

`/Users/maxpetrusenko/Documents/Max/Car/Vehicle-Docs/`
- `registrations/` — tesla_registration_2026-2027_RPDT79.jpg, prius_registration_2026-2027_49AAZB.jpg
- `driver-license/` — driver_license_current_2024_2032_front.jpg / _back.jpg (+ EXPIRED_driver_license_2024.jpg marked clearly)
- `residence-proof/` — warranty_deed_accepted_owner_proof.pdf, housing_proof_supporting_combined.pdf

Notion is the secondary/backup source. Registration and license photos are stored on Notion pages:
- Tesla Registration 2026-2027: `3b3272b5-6797-8080-a129-d5f3dbe8151e` (page id)
- prius 2015: `984efef7-aac0-4798-ac9e-194576b60e89`
- ID driver license: `5fd29e7f-95fc-4c00-8143-107da57eff4c` (notes: exp 07/23/2032, iss 06/10/2016; images under "Fl driver license new" are the CURRENT DL — IMG_8521/8522)
- Query with `ntn api /v1/search -d '{"query":"Tesla"}'` or `ntn pages get <page_id>`

To pull the current DL from Notion: `ntn pages get 5fd29e7f-95fc-4c00-8143-107da57eff4c`, extract the signed S3 URLs for IMG_8521 (front) / IMG_8522 (back), download with curl, verify with macOS Vision OCR (`swift /tmp/ocr.swift <file>` pattern). Current DL verified 2026-08-05: MAKSYM PETRUSENKO, 917 SW 18TH CT, FLL 33315-3332, P362-540-91-263-0, ISS 03/11/2024, EXP 07/23/2032.

## Current Known Files

Session-specific 2026 resume notes live in `references/2026-renewal-session.md`. Load that reference before resuming the active Tesla renewal, portal upload, or Gmail draft.

Packet directory:

`/Users/maxpetrusenko/Documents/Max/Car/FLL-resident-rate-Tesla-2026-packet`

Known files there as of the 2026 renewal (updated 2026-08-05):

- `driver_license_current_2024_2032_front.jpg` / `_back.jpg` — CURRENT driver's license (ISS 03/11/2024, EXP 07/23/2032, 917 SW 18TH CT FLL 33315-3332). USE THIS ONE.
- `driver_license.jpg` — OLD/EXPIRED DL (07/23/2024, Miami Beach address). Do not upload.
- `tesla_registration_2026-2027_RPDT79.jpg` — current Tesla registration, valid through 09/25/2027.
- `prius_registration_2026-2027_49AAZB.jpg` — current Prius/Toyota registration, valid through 07/23/2027.
- `tesla_registration_current_2026_RPDT79.jpg` — prior-year Tesla registration (supporting only).
- `tesla_registration_expired_2025.jpg` — old/supporting only.
- `warranty_deed_accepted_owner_proof.pdf` — accepted owner-proof class, created 2026-05-19 from local warranty deed scans at `/Users/maxpetrusenko/Documents/Max/Home/deed/`; two pages and under the observed upload limit.
- `housing_proof_supporting_combined.pdf` — combined support PDF (homestead application + mortgage 1098). Supporting only — City does NOT accept homestead as proof of residence.
- `homestead_application_supporting.pdf` — supporting only.
- `mortgage_1098_supporting_2025.pdf` — supporting only.
- `flhsmv_tesla_renewal_confirmation_summary.pdf` — support only.
- `README_status.txt` — current packet status.

Consolidated folder: `/Users/maxpetrusenko/Documents/Max/Car/Vehicle-Docs/` holds the canonical copies of registrations, current DL, and residence proof (see "Where Vehicle Docs Live" below).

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
   - Copy it into the packet immediately with a clear filename, e.g. `tesla_registration_2026-2027_RPDT79.jpg`.
   - Also copy into `Vehicle-Docs/registrations/` (canonical consolidated folder).
   - Update `README_status.txt` so future follow-up jobs do not keep treating registration as missing.

5. Driver's license check (critical): before any submission, OCR/vision the DL that will be uploaded and confirm it is NOT expired and shows the current Fort Lauderdale address. The 2026-08 submission was blocked because the packet's DL was expired (07/23/2024, old Miami Beach address) while the current DL lives in Notion ("ID driver license" page, exp 07/23/2032). Pull from Notion if the packet DL looks old. Upload the front image; back is optional but recommended.

6. Portal path.
   - Prefer the existing T2 account/login for Max's email.
   - Do not silently reset or create accounts.
   - If Max says he is logged in through Brave, use a real-browser/CDP or cookie-import path if available. Plain Hermes browser sessions are isolated and will not automatically inherit Brave cookies.
   - Submit only when all required docs are present and the final application fields are verified.
   - For ONE application covering multiple vehicles: upload the first registration to the required field and each additional registration to the optional second/third/fourth registration fields.

7. Email fallback.
   - If portal login or accepted owner proof is blocked but a city email thread is active, create or update a Gmail draft reply in that thread.
   - Attach only relevant documents. For full packet escalation, attach registration, driver's license, and residence/property proof/supporting docs.
   - Do not send external email with personal documents unless Max explicitly says to send.
   - Verify draft headers, thread ID, `DRAFT` label, and attachment filenames/sizes.

8. Follow-up automation.
   - If blocked, schedule a business-hours cron follow-up with a self-contained prompt.
   - Include packet path, portal URL, city thread/draft IDs, known blockers, and a rule not to claim submission unless portal/email confirmation is verified.

9. macOS computer-use note (2026-08-05): the `computer_use` tool was broken in-session (cua-driver symlink pointed at the Mac mini home). Fix with `hermes computer-use install`, then start the daemon: `cua-driver serve --socket ~/Library/Caches/cua-driver/cua-driver.sock`. Screen Recording must be granted to the app hosting the session — for VS Code it is `com.microsoft.VSCode` in TCC (system DB showed DENIED 2026-08-05). Accessibility alone is enough for osascript/System Events keystrokes and AX tree reads (`cua-driver call get_window_state`), which can navigate Brave to the portal and read fields. Coordinate clicks need Screen Recording.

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
2. Treating homestead application or mortgage 1098 as guaranteed final proof. City explicitly confirmed (2026-08) that homestead exemption is NOT accepted as proof of residence; use property tax bill or warranty deed.
3. Uploading the expired DL from the packet. Always verify DL expiry/address before upload; the current DL is in Notion "ID driver license" and Vehicle-Docs/driver-license/.
4. Sending personal docs without approval. Draft first, verify, then ask Max to say `send`.
5. Creating duplicate T2 accounts before trying existing login/reset.
6. Claiming portal submission without a confirmation page or email.
7. Letting scheduled jobs use stale blocker state after a new registration/photo is added.
8. Forgetting portal upload size limits. The 2026 T2 page showed a 3072 KB per-file limit in JavaScript; combine or shrink support PDFs when needed, and verify images are under the limit before upload.
9. Stopping at email fallback when portal auth is actually available. If Max says he is logged in through Brave, try gstack cookie import for the T2 domain before declaring portal blocked.
10. Submitting separate applications per vehicle. City confirmed ONE application under Max's name covers multiple vehicles whose registrations list him.
11. Assuming the computer_use tool works out of the box on this Mac. cua-driver may be missing or symlinked to the wrong host; run `hermes computer-use install` and grant Screen Recording to the session host app (VS Code = com.microsoft.VSCode).

## Verification Checklist

- [x] Latest city email/thread checked (2026-08-05: City confirmed ONE application covers both vehicles; homestead NOT accepted; DL must be current).
- [x] Packet directory exists and current files are named clearly.
- [x] Driver's license present (CURRENT: driver_license_current_2024_2032_front.jpg, exp 07/23/2032).
- [x] Current registration present for each target car (Tesla RPDT79 + Prius 49AAZB, 2026-2027).
- [x] Accepted property tax bill/deed present (warranty_deed_accepted_owner_proof.pdf).
- [x] Portal login/session verified before attempting submission.
- [x] Gmail draft verified if using email fallback.
- [x] Follow-up job updated with any newly solved blockers.
- [x] Final response names draft ID, portal status, and exact remaining blocker.
- [x] SUBMITTED 2026-08-05: confirmation page + City email received (see README_status.txt).

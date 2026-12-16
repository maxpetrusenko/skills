# 2026 Fort Lauderdale Resident Parking renewal session notes

## Why this exists

Session-specific detail for Max's 2026 Resident Rate Program renewal. Keep the main skill class-level; use this reference when resuming the exact 2026 Tesla/T2/Gmail flow.

## Current packet

Packet directory:

`/Users/maxpetrusenko/Documents/Max/Car/FLL-resident-rate-Tesla-2026-packet`

Known useful files:

- `tesla_registration_current_2026_RPDT79.jpg` — current Tesla registration, copied from Max's uploaded photo; under the observed 3072 KiB T2 upload limit.
- `toyota_registration_current_2026_49AAZB.jpeg` — original current Toyota registration, but slightly over the observed 3072 KiB T2 upload limit.
- `toyota_registration_current_2026_49AAZB_portal_under_3MB.jpeg` — compressed portal-sized Toyota registration copy created 2026-05-19.
- `driver_license.jpg` — driver's license.
- `warranty_deed_accepted_owner_proof.pdf` — accepted owner-proof class, created 2026-05-19 from local warranty deed scans at `/Users/maxpetrusenko/Documents/Max/Home/deed/`; two pages and under the observed upload limit.
- `housing_proof_supporting_combined.pdf` — combined support PDF made from homestead application + mortgage 1098.
- `homestead_application_supporting.pdf` — supporting only.
- `mortgage_1098_supporting_2025.pdf` — supporting only.
- `README_status.txt` — packet state and blockers.

Important caveat: City guidance said owner proof should be a property tax bill or warranty deed. Use `warranty_deed_accepted_owner_proof.pdf` as the primary owner proof; keep homestead + 1098 as supporting only.

## Gmail draft state

Draft id:

`r6476009914182777411`

Thread id:

`19e3b0d73f450580`

The draft was updated and then sent on 2026-05-18 after Max explicitly said `send`.

Sent Gmail message id:

`19e3bc350c42cf32`

Sent thread id:

`19e3b0d73f450580`

Sent attachments:

- `tesla_registration_current_2026_RPDT79.jpg`
- `toyota_registration_current_2026_49AAZB.jpeg`
- `driver_license.jpg`
- `housing_proof_supporting_combined.pdf`

Wording asked the city for the best way to update two vehicles: one online request with both registrations, separate requests for each vehicle, or staff updating both from the attached documents.

## Portal state

Portal page reached while logged in:

`https://fortlauderdaleparking.t2hosted.com/appreqs/documentation.aspx`

The Brave login session was imported into the gstack browser using cookie import for:

`fortlauderdaleparking.t2hosted.com`

Verified logged-in text on 2026-05-18 included `Welcome, MAKSYM PETRUSENKO!`.

2026-05-19 follow-up: gstack browse was no longer logged in. Re-importing Brave cookies for `fortlauderdaleparking.t2hosted.com` imported 3 cookies but still landed on `/cmn/auth.aspx` login. Do not treat the old session as active unless the page is re-verified.

Observed request form fields:

- phone number text area, required
- current driver's license upload, required
- Proof of Residency upload, required
- First Official State Vehicle Registration upload, required
- optional second/third/fourth registrations
- receipt email, prefilled
- final Submit button

Observed upload size limit in page JavaScript:

- 3072 KB per uploaded file

This is why the two housing PDFs were combined into a small `housing_proof_supporting_combined.pdf`, while the large current registration image remained under the limit.

## Resume checklist

1. Re-open or verify the gstack portal session; do not print cookie values.
2. If session expired, import Brave cookies again for `fortlauderdaleparking.t2hosted.com`.
3. Fill the required phone number only if Max provides/approves it.
4. Upload:
   - DL to driver's license field
   - `housing_proof_supporting_combined.pdf` to proof of residency
   - current Tesla registration to first vehicle registration
5. Submit only after explicit approval.
6. Verify a confirmation page or email before claiming completion.

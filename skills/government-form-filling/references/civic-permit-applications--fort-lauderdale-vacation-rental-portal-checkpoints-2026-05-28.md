# Fort Lauderdale vacation-rental portal checkpoints, 2026-05-28

Session-specific details worth reusing for future Fort Lauderdale / Broward / Florida vacation-rental filings.

## DBPR payment verification

After Max pays a Florida DBPR Vacation Rental Dwelling application, do not treat payment as license issuance. Return to the DBPR account application status list and verify the row.

Observed confirmation pattern:

- License type: Vacation Rental - Dwelling
- Application number: 548709
- Submission date present
- Status: Open
- Notes: Application processing in progress

Interpretation: payment/submission moved forward and the application is now processing. It is still not the issued DBPR license/certificate. Downstream Broward BTR and Fort Lauderdale city packet should wait for the actual license/certificate where required.

Save evidence as a portal screenshot in the packet, usually under `portal-screenshots/`, and update the DBPR progress note.

## DOR handoff checkpoint

Florida DOR sales-tax registration starts at:

`https://taxapps.floridarevenue.com/taxregistration`

For new users, the first hard stop is `Create New User Profile` because it requires username, email, and password. The agent can open the page and stage non-sensitive facts, but Max should choose the password and personally enter SSN/FEIN, banking data, and final certification.

For direct/off-platform bookings, use the DOR path, not platform-tax letters as the primary proof.

## DOR non-sensitive prefill pattern

Once Max creates/logs into the Florida DOR profile, the agent can safely prefill non-sensitive vacation-rental registration fields before stopping for ownership/tax-ID decisions.

Observed useful entries for the 917 SW 18 Court Fort Lauderdale vacation rental:

- Reason for applying: New Registration
- Date of first taxable activity: 06/01/2026
- Legal name format for jointly owned property: `PETRUSENKO MAKSYM & MURADIAN VALERIIA`
- DBA / business name: `917 SW 18TH COURT VACATION RENTAL`
- Physical and mailing address: property address, USPS-standardized if prompted
- County code: Broward = `06`
- Remote-sales marketplace / out-of-state seller questions: answer `No` for a local Florida physical short-term rental unless the facts changed
- NAICS: `721199` — All Other Traveler Accommodation
- SIC: `7011` — Hotels and Motels

The next hard stop is the DOR `Business Type` / ownership-form screen. Do not guess this. For two individual owners, `Partnership` may be the honest lane unless an LLC/EIN/trust/entity exists, but Max must choose because it changes SSN/EIN requirements, liability/tax posture, and later certification language.

Also stop when DOR asks for SSN/FEIN or final certification. Focus the visible browser field and ask Max to type sensitive identifiers directly into the portal.

## Email evidence consent

Gmail can help find DBPR payment receipts, but treat email search as an explicit consent boundary during permit workflows. If a Gmail command is denied by the user/runtime, do not retry with different query wording or another email route. Ask Max to approve email access for that step, or ask him to save the receipt into the packet manually.

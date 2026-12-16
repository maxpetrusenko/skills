# Fort Lauderdale vacation rental — Florida DOR submission flow notes (2026-05-28)

Use this as a session-specific reference for continuing a Fort Lauderdale/Broward vacation-rental licensing packet after the Florida DOR married-couple/partnership Business Partners step.

## Context

- Property: 917 SW 18 Court, Fort Lauderdale, FL 33315.
- Registration purpose: direct/off-platform vacation rentals, so Florida DOR Sales and Use Tax registration is needed in addition to platform tax handling.
- Business type used: married-couple/partnership in the individual owners' names, matching DBPR/deed posture rather than reusing an unrelated software LLC.

## DOR Business Partners checkpoint

When Max has typed sensitive partner SSNs directly into the visible DOR browser:

1. Verify each partner appears in the Existing Partners table without exposing values in chat/files.
2. If Max explicitly asks to save the visible identifier, store it in Doppler/Bitwarden only, then verify by key/name existence without printing the value.
3. Continue only after at least two partners are present for the married-couple/partnership lane.

Known secret names used for this packet:

- `MAX_PETRUSENKO_SSN`
- `VALERIIA_MURADIAN_SSN`

Both belonged in Doppler project `api_keys`, config `dev_personal`, restricted visibility.

## Post-partner DOR page sequence used

For the vacation-rental/direct-booking path, the portal continued through many unrelated tax screens. The field-tested choices were:

- Sales, Rentals, or Repairs of Products: `None of the above`.
- Property Rentals, Leases, or Licenses: select `Rent or lease living or sleeping accommodations to others for periods of six months or less`.
- Real Property Contractors: `None of the above`.
- Services: `None of the above`.
- Fuel: `None of the above`.
- Secondhand Goods or Scrap Metal: `None of the above`.
- Coin-Operated Amusement Machines: `None of the above`.
- Coin-Operated Vending Machines: `None of the above`.
- Purchases / use-tax permit questions: `None of the above`.
- Prepaid Wireless Fee: `No`.
- Solid Waste / new tire / battery / rental-car surcharge: all `No`.
- Gross Receipts Tax on Dry-cleaning: `No`.
- Reemployment Tax: no employees, no leased workers, no applicable contractor-services answer for this small owner-rental flow.
- Communications Services Tax: `No`.
- Communications Services Direct Pay Permit: `No`.
- Documentary Stamp Tax written-obligations question: `No`.
- Gross Receipts Tax on Electrical Power and Gas: both `No`.
- Severance Taxes / Lake Belt Fees: `No`.

## Enrollment and authorization

- DOR electronic filing/payment enrollment can be skipped during the application to avoid adding bank/payment details mid-flow; it can be enabled later if Max wants.
- Email authorization is useful: checking it causes DOR to ask for contact first name, last name, phone, and email.
- For this packet, contact was Maksym Petrusenko, Max's usual phone, and `max.petrusenko@gmail.com`.
- Signature page has Kendo dropdowns for available authorities and signatories; selecting the existing partner from the dropdown populates read-only name/title fields.
- The final `Submit Application` button opens a confirmation modal with another `Submit`; submit the modal only if Max has authorized final submission.

## Confirmation artifact

The successful submission page showed:

- Confirmation number: `297-9650-6224`.
- Submission date/time: `05/28/2026 02:38 PM`.
- Applicant: `PETRUSENKO MAKSYM & MURADIAN VALERIIA`.
- DOR instruction: return after three days to verify status; certificate/notification by U.S. Mail within 7–10 days if approved.

Do not treat the DOR confirmation number as the issued sales-tax certificate/account number. Downstream Broward/City filings likely need the issued DOR certificate or account details.

## Artifact hygiene

- Keep screenshots that show SSNs or confirmation-page PII in a private packet folder, not the client-safe/shared packet.
- Progress notes should record secret key names and confirmation numbers, not raw SSNs.

# Fort Lauderdale vacation rental license workflow notes

Use this reference when helping with Fort Lauderdale / Broward / Florida vacation-rental licensing packets, especially Airbnb/direct-booking setups.

## Canonical sequence

For a Fort Lauderdale short-term/vacation rental that will accept direct/off-platform bookings, expect multiple registrations, not a single Airbnb form:

1. Florida DBPR vacation rental dwelling license.
2. Florida Department of Revenue sales tax registration.
3. Broward County Tourist Development Tax registration.
4. Broward County Business Tax Receipt, if required for the property/use case.
5. Fort Lauderdale Vacation Rental Registration / LauderBuild city application.
6. Noise monitoring compliance proof and local responsible-party details.

If the user later decides to use platform-only bookings, tax documentation may differ; do not reuse the direct-booking path blindly.

## Operating pattern

- Build or update a packet directory with a master checklist, application URLs, expected fees, blockers, and per-portal progress logs.
- Treat state/license/tax portals as live workflows: save browser session state/cookies only when needed for continuity, and note that saved cookies are plaintext session data that should be deleted after the workflow.
- Let the user type SSNs, passwords, and payment details directly into the browser. Do not ask them to paste sensitive values into chat or durable docs.
- Stop at every checkout/payment screen and ask for manual approval/action before selecting payment method or submitting payment.
- Record portal-generated application numbers, fee totals, and current URL in a progress file immediately after reaching a checkpoint.

## Fort Lauderdale-specific reminders

- Property folio and proof-of-ownership documents are usually needed for downstream city/county applications.
- Responsible party / 24-7 local representative details are required; confirm the exact name, phone, email, and spelling once, then reuse.
- Fort Lauderdale vacation-rental rules include a noise monitoring requirement with 180-day data retention and guest alerting. Prefer devices/plans that explicitly support 180+ day retention; document the selected device and proof source in the packet.

## Speedups to ask the user for

Ask for these only when they materially unblock the next forms:

- Whether bookings are direct/off-platform or platform-only.
- Exact owner/spouse/entity spelling.
- Responsible party details.
- Permission to proceed to payment pages, while still stopping before payment submission.
- Whether a compliant noise monitor is already installed or should be selected.
- Live availability to enter SSN/FEID/password/payment fields in the browser.

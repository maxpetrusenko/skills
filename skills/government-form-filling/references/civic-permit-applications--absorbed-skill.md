# Absorbed skill: civic-permit-applications

This file preserves the original SKILL.md body from the archived `civic-permit-applications` package. Relative reference paths were rewritten to this umbrella skill's `references/` directory.

---

---
name: civic-permit-applications
description: "Handle municipal/civic permit and resident-program applications using email history, local documents, public records, and portal submission workflows."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [Civic, Permits, Municipal, Documents, Email, Public-Records]
    related_skills: [himalaya, google-workspace, ocr-and-documents, notion]
---

# Civic Permit & Resident Program Applications

## Vacation rental / short-term rental licensing

When Max asks for Airbnb, B&B, vacation-rental, short-term-rental, tourist-tax, DBPR lodging, county BTR, or city vacation-rental registration help, use the staged-packet workflow and Fort Lauderdale/Broward details in `references/civic-permit-applications--fort-lauderdale-vacation-rental-licensing.md`. For Fort Lauderdale packets where direct/off-platform bookings, tax registration, noise-device compliance, or visible handoff for sensitive fields comes up, also use `references/civic-permit-applications--fort-lauderdale-vacation-rental-direct-bookings-and-noise-devices.md`. For SSNs/tax IDs/security answers/payment cards or Max asking to save portal-visible secrets to Doppler/Bitwarden, use `references/civic-permit-applications--sensitive-data-vaulting-for-civic-applications.md`.

Key habits for this class:

- Classify first: standard Airbnb/whole-home rental is usually **Vacation Rental – Dwelling**, not “bed and breakfast,” unless food/breakfast service is actually planned.
- Verify the folio/parcel against official property records before filling forms; old notes often contain adjacent/wrong folios.
- Search email/public records for prior applications and active licenses before starting duplicate portal work.
- Respect licensing order: state/county tax/license items first, then city portal registration.
- If direct/off-platform bookings are planned, do not rely on Airbnb/platform tax letters as primary proof; register for Florida DOR sales tax and Broward TDT.
- For SSN/tax ID, passwords, security answers, card details, and partner SSN/Visa fields, open a visible browser, prefill non-sensitive fields, focus the sensitive field, and tell Max where to type. Never ask him to paste SSN/card data into chat. On DOR Business Partners pages, safe prefill is name/title/phone only; stop before SSN/Visa and personal home address if it is not already known from non-sensitive context. If a sensitive value is already legitimately visible and Max asks to preserve it, save it to approved secret storage (Doppler/Bitwarden) using the vaulting reference, verify without printing, and never fall back to plaintext notes.
- Treat ownership/legal structure selections as a real stop point, not a formality. For DOR-style registrations, do not guess sole proprietor vs partnership vs LLC/trust/corp; explain the likely lane briefly and have Max choose or select it in the portal. For jointly owned vacation rentals where the property/deed and DBPR packet are in the individual owners' names, prefer the matching two-owner/partnership lane unless Max intentionally forms/uses a dedicated rental entity. Do not casually reuse an unrelated existing LLC just because it has an EIN.
- Separate packet preparation from submission/payment; surface missing fields and credential blockers before portal checkout. Stop at payment/checkout unless Max explicitly approves same-session payment and a limit.
- For Fort Lauderdale, confirm noise-device compliance: owner/responsible-party alerts, guest alerts, 180-day data retention, and export availability.
- After the user pays a portal fee, verify by returning to the application/status page, not by assuming the receipt means issuance. For DBPR vacation-rental applications, “Open” + “Application processing in progress” confirms payment/submission moved forward, but it is not the issued license/certificate. Save a screenshot/status note and wait for the license/certificate before downstream applications that require state proof.
- If email evidence would help, ask before searching Gmail. A denied Gmail/tool action is a user-consent boundary, not a tool failure; do not retry through another path unless Max explicitly re-approves email access for that step.
- Put detailed research, drafted letters, parking exhibits, email evidence, payment URLs, and missing-fields checklists in the packet README/files; keep Max’s chat closeout short.

## Resident parking / city renewal programs

When Max asks to apply for or renew city resident parking / resident-rate programs, use the document-first workflow in `references/civic-permit-applications--south-florida-resident-parking-renewals.md`:

- Search Gmail for prior approvals, purchase confirmations, expiration notices, and city-specific sender domains before starting a new application.
- Search local Documents and the Notion mirror for leases, IDs, registrations, bills, and property/tax docs; verify candidates by content, not filename alone.
- Classify every found document against the exact city’s accepted proof list. Nearby-city proof is not interchangeable.
- Stage candidate packets with symlinks plus a README under `~/Documents/Max/Car/...` so source files remain canonical.
- For annual programs, schedule a recurring renewal check that re-verifies current requirements and mailbox status, but never submits, pays, or uploads without same-session approval.


Use this when Max asks to apply, renew, verify status, or gather proof for a municipal/civic program: resident parking, city permits, school/residency programs, property-owner programs, vehicle/account registrations, etc.

## Operating rule

These workflows combine sensitive personal documents and user-visible external portals. Be active, but separate preparation from submission:

- It is fine to search email, local files, Notion/brain exports, and public records.
- It is fine to prepare a document bundle and draft application answers.
- Before creating accounts, setting passwords, submitting forms, or emailing agencies, verify the exact identity/account/vehicle fields and destination.
- Final replies should be concise: what was found, what is ready, what is missing/blocking, and the next concrete action.

## Standard workflow

1. Establish the program requirements from the current agency email/page.
   - Capture accepted document classes exactly.
   - Pay attention to negative requirements: e.g. "utility bills not accepted".

2. Build an email evidence timeline.
   - Search by agency domain, program name, account/plate/folio/permit numbers, and exact phrases.
   - Read full threads because agency replies often quote Max's original submission and attachments.
   - Extract dates/statuses, not raw PII.

3. Find local/Notion documents.
   - Search by address, folio/parcel/account number, program terms, vehicle plate, and owner/applicant names.
   - For PDFs, use `pdftotext`/PyMuPDF first; for images, use vision/OCR only for the minimum facts needed.
   - Track exact file paths and whether each document satisfies the agency's stated requirement.

4. Verify public records when local proof is missing or weak.
   - Property programs: check county property appraiser/tax collector/official records.
   - Vehicle programs: check registration images/docs, not email subject typos.
   - Public record APIs/search indexes are often easier and more reliable than their JS/Cloudflare frontends.

5. Prepare the application packet.
   - Driver license / ID.
   - Vehicle registration(s), if vehicle-linked.
   - Accepted proof of residence/ownership, preferring the exact class requested by the agency.
   - Any prior approval/renewal evidence for context.
   - A short README/status file that separates requirement-satisfying documents from merely supporting evidence.

6. If one required document or portal credential is missing, stage the packet and schedule a business-hours follow-up/autosubmit attempt with a self-contained prompt. Do not pretend supporting evidence satisfies a hard document requirement.

7. Submit or escalate.
   - If the portal supports all needed items, submit there after confirming account/password-sensitive fields.
   - If the portal cannot represent the real-world state (multiple vehicles, plate mismatch, document upload limit), submit the primary application and draft/send a short agency email asking them to attach/update the edge case.

## Pitfalls

- Do not assume a utility bill proves residency. Many city programs reject it even when it looks obvious.
- Do not trust email subject/body plate/account typos when a vehicle registration image is available.
- Do not expose full addresses, license numbers, DOBs, VINs, folios, or account numbers in the final unless Max explicitly needs them.
- Do not create a new portal account before checking whether an existing account/reset path is likely; duplicate accounts can make municipal workflows worse.
- Do not call a Cloudflare block a dead end. Try public APIs/search indexes, official-record alternate search modes, or manual-browser flow.

## References

- `references/civic-permit-applications--fort-lauderdale-vacation-rental-license-workflow.md` — Fort Lauderdale/Broward/Florida vacation-rental licensing sequence, sensitive-data/payment stop rules, packet docs, and noise-monitor compliance reminders.
- `references/civic-permit-applications--fort-lauderdale-vacation-rental-portal-checkpoints-2026-05-28.md` — DBPR post-payment status interpretation, DOR user-profile handoff point, and Gmail consent boundary from the 2026-05-28 filing session.
- `references/civic-permit-applications--fort-lauderdale-vacation-rental-dor-partnership-flow-2026-05-28.md` — DOR married-couple/partnership business-type decision, why not to reuse an unrelated LLC, safe Business Partners prefill, and SSN/Visa handoff gate.
- `references/civic-permit-applications--fort-lauderdale-vacation-rental-dor-submission-flow-2026-05-28.md` — field-tested DOR post-partner Sales and Use Tax page sequence, email/signature submission pattern, confirmation handling, and private screenshot hygiene.
- `references/civic-permit-applications--sensitive-data-vaulting-for-civic-applications.md` — safe pattern for Doppler/Bitwarden storage of portal-visible SSNs/tax IDs/payment-adjacent secrets without leaking values into chat, files, or screenshots.

- `references/civic-permit-applications--fort-lauderdale-resident-parking.md` — session notes and field-tested tactics for Fort Lauderdale Resident Parking Rate renewals.

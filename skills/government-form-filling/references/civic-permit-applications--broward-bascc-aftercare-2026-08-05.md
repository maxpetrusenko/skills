# BCPS BASCC aftercare application (Bayview Bunch) — portal path + audit (2026-08-05)

Session-specific detail for the `government-form-filling` umbrella's portal-automation section.
Verified live 2026-08-05 while auditing/attempting the BASCC aftercare application for Theo Muradian (Bayview Elementary VPK).

## Audit result (the "did we apply?" answer)

- School records: **NO aftercare application on file**. Jhermelle S. Jackson, Bayview Aftercare Supervisor (jhermelle.jackson@browardschools.com, 754-322-5400) replied to the Aug 4 follow-up: "an application has not been submitted to our aftercare program, according to our records."
- The Jul 20 attempt (after the district reset VPN/server) never landed — no confirmation email ever existed, which was the red flag.
- Once an application IS submitted, Theo goes on the waitlist (staffing-limited); families are contacted in timestamp order. No timeline promised.
- Payment: $256 + $25 activity fee per child per pay period; wait for approval email before paying.

## Real application path (NOT the generic Microsoft Form)

- District BASCC page: `browardschools.com/bcps-departments/strategy-innovation/before-and-after-school-child-care-bascc`
- The `forms.microsoft.com/r/vwSDhJxRuf` link on that page is the generic "BCPS Enrollment Inquiry" — NOT the aftercare application. Do not waste time on it.
- The flyer URL `basccbroward.com` redirects to the district BASCC page.
- The actual application is the PDMS site directory: `https://pdmsweb.browardschools.com/PDMSSiteDirectory/`
- Row: Bayview Elementary / Provider SBO / phone 754-322-5433 / app opens Jul 20 / After School Program → "Register" → `https://pdmsweb.browardschools.com/PDMSRegistration`

## Wizard flow (Blazor Server)

1. reCAPTCHA v2 gate first (site key `6LezbfslAAAAACbD2ocLK0KfLnxDlQzqj_1z6FWq`).
2. New Application → acType: school select = Bayview Elementary, check "After Care" (not "1 Hour Staff") → Next.
3. studentSearch: "Does your child have a Broward Student ID?" → Yes → FSI 0626022343, last name Muradian, DOB 2021-10-16 → Search → "Student Found!".
4. studentInfo: Grade = Prek, School = Bayview Elementary, Requested Starting Date = 2026-08-10 (first school day), race/ethnicity/gender/hair/eyes/height/weight = Max-authorized values.
5. parentGuardian1 (required email + parent password for later updates; case-sensitive, no spaces), optional parentGuardian2.
6. isBCPSSection: "current BCPS employee?" = No; "court order limiting contact?" = No.
7. canBePhotographedSection: "I permit my child to be photographed or videotaped for program events and activities?" — defaulted No (privacy-preserving; reversible).
8. medicalInfoSection: 5 Yes/No radios — medical concerns, allergies, medications, special considerations, IEP/504 — defaulted all No (flag to Max for review).
9. authorizedreleasecontactPG1Section / authorizedreleasecontactPG2Section: authorized contacts (registering parents cannot be contacts); electronic signature fields `PG1_Auth_Signature`/`PG1_Auth_Register`, `PG2_Auth_Signature`/`PG2_Auth_Register` (register = relationship to student, e.g. Father/Mother).
10. mediaReleaseSection: media release signature.
11. acknowledgmentSection: 9 acknowledgement checkboxes + signature.
12. completedSection: confirmation + "Add Sibling" option (separate application per child).

Field names (Blazor `pdms_Registration.*`): `.Grade` (values Prek/KG/1-12), `.School`, `.StartDate`, `.Race`, `.LivesWith`, `.HairColor`, `.EyeColor`, `.Ethnicity`, `.Gender` (M/F), `.Height` (select `3'7"` style), `.Weight`, `ParentGuardian1_*`/`ParentGuardian2_*` (FirstName, LastName, PrimaryAddress, City, State, Zip, CellPhone, CellPhoneProvider, Email, Password). The acType school select has NO `name` attribute and id `#studentSchool` (different from the studentInfo `.School` select which has the name). After Care checkbox id `#baasccTypeAC`.

## Blazor quirks seen on this portal (worked examples)

- Selects set via JS showed `class="form-select valid"` (NOT `modified valid`) until forced: set to a different option then back → then `modified valid` appears → Next passes.
- The After Care checkbox reverted to unchecked after JS clicks; trusted CDP click on the checkbox ref registered it (`checked=true`, `modified valid`).
- Validation summary "At least one choice is required" persisted in studentInfo even with all fields filled — it was stale from the first failed Next (School select not registered). Clicking Next again after registering School did not clear it immediately; re-advancing through the wizard was needed.
- `#formType` (New Application) stayed hidden until captcha token injected.
- **Session loss on reload**: any page reload / Blazor reconnect drops ALL wizard state (no draft persistence). After a reload you must re-solve captcha, click New Application, and refill every section from scratch. Budget for 2-3 full passes; a fresh 2Captcha solve is ~$0.003 and takes 1-3 min.
- **Reveal-for-inspection desync**: manually showing a hidden section (`sec.classList.remove('collapse'); sec.style.display='block'`) does NOT advance the wizard (server state still controls Next) and can desync Blazor's render — e.g. the After Care checkbox block vanished from `acType` after JS manipulation and only returned once the school select was re-registered server-side. Prefer snapshot refs + trusted CDP clicks to advance; use manual reveal only to inspect field names.
- **Native select options have no box model**: clicking an `<option>` ref fails with `DOM.getBoxModel: Could not compute box model`, and keyboard ArrowDown/Enter on a native select did not reliably change value. Use the JS set-different-then-target toggle on the select element itself.
- **Checkbox conditional rendering**: the After Care / 1 Hour Staff checkbox block in `acType` only renders AFTER the server accepts the school select. Check `html.includes('After Care')` before hunting for the checkbox ref; if absent, re-register the school select first.

## Data used (from GBrain, not invented)

- Student: Theo Muradian, FSI 0626022343, DOB 2021-10-16, Prek at Bayview Elementary, start 2026-08-10.
- Parent 1: Max Petrusenko, max.petrusenko@gmail.com, 786-543-6688, 917 SW 18th Ct, Fort Lauderdale FL 33315 (GBrain fort-lauderdale-airbnb private address).
- Parent 2: Valeriia Muradian, leramuradyan@gmail.com, 216-856-1144 (mother; Guardian Dental member RAL319271 under Boostlingo per GBrain).
- 2Captcha key: Doppler `api_keys/dev:APIKEY_2CAPTCHA` (approved per AGENTS.md).

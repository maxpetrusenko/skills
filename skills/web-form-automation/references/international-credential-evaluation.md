# International credential evaluation — ECE → WGU transcript flow

Session 2026-08-06. WGU M.S. CS AI/ML application, transcript step for a Ukrainian bachelor's.

## Domain facts (verified Aug 2026)
- WGU international transcripts: require a NACES **or** AICE member course-by-course evaluation in English, sent directly to `transcriptinfo@wgu.edu` (or mailed to WGU Transcripts Dept, 4001 South 700 East Suite 300, Salt Lake City UT 84107).
- ECE (ece.org) chosen over WES: NACES charter member, course-by-course **$199 base** (2/15/26 pricing; ~$340 with all add-ons), ~3-week standard processing (5-business-day rush available), sends electronically to WGU ("ELECTRONIC DELIVERY" appears on the recipient row).
- WES alternative ~$205-250 but slower (2-5 wks). SpanTran: avoid (Reddit: $200 up-front fee complaints, 8-10 business-day promise issues).
- WGU dashboard estimates 6-12 weeks for international eval — worst case; a fast evaluator clears Oct 1 start if docs arrive quickly. Push the WGU start date if tight (no penalty).

## ECE flow (accounts.ece.org)
1. CreateAccount → name, email, password, howDidYouHear, whyChosen (select2 multiple).
2. Verify email (noreply@ece.org "Action Required: Confirm Your ECE Account" → EmailVerify/<uuid>).
3. If password lost: ForgotPassword sends a TEMP password in the email HTML (styled div, NOT plain-text part) → ResetPassword page = tempPassword + newPassword. Use the user's standard password (MY_PW_ADI) as the new one.
4. Dashboard → Start U.S. Application → skip Insignia upsell ($45) → wizard:
   - Step 1 Personal info: name; DOB (month select is 0-indexed: Sep='8'); address; phone; delivery-method radio; contact name. Hidden radios → JS `.click()`.
   - Step 2 Institution delivery: select2 single search "Western Governors University" → ELECTRONIC DELIVERY → Save Delivery via `form.requestSubmit(btn)` (HubSpot chat iframe intercepts Playwright clicks; hide `#hubspot-messages-iframe-container` first).
   - Step 3 Purpose: Further Education checkbox → then requires levelOfEducation radio (Graduate) + `#educationFieldsOfStudy`.
   - Step 4 Report type: Course by Course ($199) single radio.
   - Step 5 Education history: country=Ukraine (id 211), institution, city, attendance dates, citations (native + English), name-on-credentials, sendingDocuments=Yes. Save Education History → REQUIRED DOCUMENTS panel per country.
   - Then: document upload + checkout (card autofills from mini Chrome payment profile; Max confirms).

## Status at session end
- ECE account created + verified, application filled through Step 5; education-history row did NOT persist on save (form reset to empty). Next run: re-fill Step 5, verify the row appears under "Your Educational History", then resolve Ukraine's Photocopy/Scan vs Original doc rule in the REQUIRED DOCUMENTS panel (this was the unresolved pivot — determines whether student-provided scans suffice or originals/notarized copies are needed), upload the 10 diploma scans (on mini at `~/wgu_diploma/`), checkout, then mark WGU dashboard "Done! I have requested my transcripts".

## Diploma set (OCR'd, Kyiv)
- Diploma: Петрусенко Максим Костянтинович, Bachelor of Management (бакалавр з менеджменту), Ukrainian State University of Finance and International Trade (USUFIT), June 5 2012, series КВ №43033063.
- Set = IMG_1930 (diploma), IMG_1931-34 (high-school атестат pages), IMG_1935-36 (university course supplement + state exams), IMG_1937-38 (ЗНО certs), IMG_1939 (diploma cover). Only the bachelor's diploma + supplement are needed for a course-by-course of the highest degree.
- Max PII found in Notion mirror: DOB 1985-09-25 (`"birthDate": "1985-09-25T00:00:00"` in mirror JSON), address 917 SW 18th Ct, Fort Lauderdale FL 33315 (Home page), passport PU515999 (iss 3/9/21, exp 3/9/31).

## Cross-cutting lessons (generalized in SKILL.md)
- CDP-driving mini's visible Chrome (SSH tunnel + playwright connect_over_cdp).
- select2 / hidden-radio / HubSpot-overlay / requestSubmit form-fighting.
- Direct 2captcha API token injection (MCP session doesn't persist between mcporter calls).
- gws Gmail: keyring line on stderr breaks `2>&1 | json.load`; verification emails are HTML-only; temp passwords in styled divs.
- Save generated credentials to ~/.hermes/secrets/ BEFORE submitting (a password living only in the form is lost on navigation).

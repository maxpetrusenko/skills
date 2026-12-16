# ECE / WGU Session Detail — 2026-08-06

Verified facts from driving Max's WGU M.S. CS (AI & ML) application + ECE evaluation end-to-end.

## Situation
- Max: bachelor's from USUFIT (Ukrainian State University of Finance and International Trade, Kyiv) — Management, graduated 2012-06-05, diploma КВ №43033063, ID 228779760 (high school cert). DOB 1985-09-25 (from local notion mirror `"birthDate": "1985-09-25T00:00:00"`).
- WGU dashboard flagged it "International Institution — Estimated time: 6 to 12 weeks" (worst-case; actual ECE ~3 weeks).
- WGU requirement: NACES or AICE course-by-course evaluation in English, sent to transcriptinfo@wgu.edu or mailed to WGU Transcripts Dept, 4001 South 700 East, Suite 300, Salt Lake City, UT 84107.

## Cost reality (ECE, Aug 2026)
- Course-by-Course report: US $199
- Institution electronic delivery: US $30 (WGU = "WESTERN GOVERNORS UNIVERSITY - TRANSCRIPTS DEPARTMENT", electronic)
- ECE Translation Waiver: US $85
- Order total shown: US $279.00 (their server total won over my line-item math of $314 — trust the form)
- 5-day rush: US $90 (ONLY selectable at the rush step, before order submit)
- Insignia upsell $45 (skip — copies are $30-45 each, $20 with Insignia)

## Ukraine required-documents rules (from ECE country page, last updated 08/22/2024)
- Diploma 2000+ → Original OR photocopy IF verifiable at https://info.edbo.gov.ua/edu-documents/ (only Diploma verifiable; DB may be down due to war)
- Diploma Supplement (Додаток до диплома) → NOT verifiable → ORIGINAL must be mailed (required for course-by-course / grade average)
- High school docs not needed when post-secondary evaluated
- Language: Ukrainian (or bilingual) accepted

## ECE flow step IDs (for re-drive)
- CreateAccount → EmailVerify/{uuid} (link from Gmail: noReply@ece.org, "Action Required: Confirm Your ECE Account")
- webapplication.webapplication/startinsignia?countryId=214 → startapplication → step1 personal info → step2 institution delivery → purpose → report type → step2 education history (appStep=5) → required docs review (appStep=6) → step3 insignia (appStep=8) → rush/translation (appStep=9) → customer agreement (appStep=11, certificationName + acceptTerms) → payment choice (appStep=12) → payment (appStep=13, Stripe).
- Key selectors: #firstNameStp1/#middleNameStp1/#lastNameStp1, #dobMonthStp1/#dobDayStp1/#dobYearStp1 (months 0-indexed: Sep=8), #address1, #countryId=214 (US), #stateId=12 (FL), #deliveryPostalCode, #phoneStp1, #quantityEvaluee, #evalueeContinueBtn, #countryEdHistory=211 (Ukraine), #nameOfInstitution, #attendanceMonthStart/YearStart/End, #citation/#englishCitation, #additionalNameInput, radios by id (#yes, #yesOn, #sendingDocumentsYes), #acceptReadReqDoc, #acceptTerms, #certificationName, #stepContinueBtn, #orderTotal, #submit (Pay Now).
- Institution search = select2 single: click .select2-selection → type in .select2-search__field → click .select2-results__option.

## Form quirks hit (all worked around via Playwright JS)
- select2 multi (whyChosenOptions): set native select values + dispatch change; label-click gets intercepted by the widget.
- Hidden radios/checkboxes: `element.click()` via JS (Playwright check() fails "not visible").
- HubSpot chat iframe intercepts clicks: hide `#hubspot-messages-iframe-container` first.
- Submit buttons sometimes "not visible"/click times out: use `form.requestSubmit(btn)` via JS; navigation destroys the execution context → verify page state in a SEPARATE tool call.
- Case-sensitive text search gotcha: saved education row renders institution in ALL CAPS ("UKRAINIAN STATE UNIVERSITY...") — search case-insensitively.
- ECE "forgot password" emails a TEMP password in HTML (`<div ...font-weight:bold>tmMtnwYm</div>`); ResetPassword form needs temp + new; set new = Max's standard Doppler secret (MY_PW_ADI, project api_keys, env dev_personal or dev).

## Payment page failure (important)
- Reaching appStep=13 then RELOADING or Back → Stripe payment session invalidates → page shows "An unexpected error occurred." (their generic banner; websearch found no site-wide outage — session-level).
- Fix: navigate directly to `showstep?appStep=12&applicationUUID=<uuid>` then click Continue → fresh Stripe session, error gone, total intact.

## Document set (Max's diploma scans, IMG_1929-1939)
- IMG_1929 = dental plan (not diploma — verify before assuming a batch)
- IMG_1930 = diploma page 1 (name, 2012, USUFIT, КВ №43033063)
- IMG_1931/1932 = high school аттестат supplement (2008)
- IMG_1933/1934 = high school cert covers + аттестат
- IMG_1935/1936 = university diploma supplement (course list + state exams) ← the ORIGINAL that must be MAILED
- IMG_1937/1938 = ЗНО certificates (math 170/200, Ukrainian 166/200)
- IMG_1939 = diploma cover

## Notion diploma hunt (lesson)
- Diploma photos were NOT findable via Notion keyword search (image attachments are title-invisible). The Documents hub (page 229c348b...) has passport/ID/lease children but no diploma. Found via: user re-uploaded to ~/Downloads + a Notion page "Diploma" (3b4272b5-6797-806d-b8ec-c2a93bd34a88) whose toggle contains the images. Recipe that works: live API search with Ukrainian variants, local mirror grep (`~/Desktop/Projects/max/living-knowledgebase/raw/notion-live`), recent-edits sweep (sort last_edited_time desc), check Documents/Docs/Education pages.

## WGU program facts (for the credential context)
- M.S. CS AI & ML admission: any bachelor's + FOCS at WGU Academy (non-CS grads) — no GRE.
- Program itself: no math prereqs, shallow (see r/WGU_CompSci 1qp5qml grad review), finishers in ~1 month with CS background.
- Tuition ~$4,530/6-mo term; GT OMSCS ~$7,350 total is the depth alternative.

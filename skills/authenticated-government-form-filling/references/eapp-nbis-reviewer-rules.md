# eApp / SF85P / SF86 NBIS Reviewer Audit Rules

Use this reference when filling or auditing NBIS/eApp forms, especially SF85P/SF86 packages with residence, employment, foreign travel, foreign contacts, and People Who Know You Well sections.

## Reviewer-risk rules to enforce

- Do not enter `I don't know`, `Unknown`, `N/A`, or similar evasive placeholders in free-text fields unless the form explicitly provides that option as a controlled checkbox/radio choice.
- People Who Know You Well must be unique individuals and should not be reused as residence, employment, education, unemployment, or other verifiers elsewhere in the package.
- Residence verifiers must be named people: landlord, leasing agent, neighbor, roommate, or another individual. A property company, apartment complex, school, or business name alone is not enough.
- Verifiers should not repeat across unrelated activities. Reuse is acceptable only when the same person is verifying the exact same activity/date block.
- Foreign travel described as visiting friends or family requires the visited individuals to be represented in Foreign Contacts where applicable.
- Family members are not cohabitants for eApp cohabitant purposes; cohabitant means spouse-like/romantic partner/fiance(e)/similar domestic partner.
- Self-employment needs a legal business/entity framing and a third-party verifier. The applicant cannot verify themselves.
- Previous supervisors should be named when possible, even if HR/company contact details are used for phone/address/email.

## Audit sequence before live entry

1. Scan local JSON/PDF/cache/workbook drafts for prohibited user-entered strings such as `unknown`, `don't know`, `n/a`, `not sure`, and company-only verifier names.
2. Build a contact-role table with columns: section, activity/date block, entered name, relationship, source file/page, and whether the person appears anywhere else.
3. Normalize company-only entries into unresolved questions, not form answers. Example: `Villa Torino leasing office` becomes `need named leasing agent or resident verifier for Villa Torino`.
4. Check Section 16 / People Who Know You Well against every other verifier/contact table before saving that section.
5. Cross-link foreign travel and foreign contacts: any trip reason involving visiting a named person should have a corresponding foreign-contact assessment.
6. If blocked by authentication, open a headed browser for user login and stop at the login gate. Do not claim live-form state from local cache alone.
7. After authentication, inspect the live review page or section pages and compare live entered names against the local audit table.
8. Save progress only after resolving reviewer-risk issues; never submit/certify without explicit user instruction.

## Reporting format

Keep reports terse and actionable:

- `Pass`: rule has no visible violation.
- `Fix before submit`: form contains a likely reviewer rejection issue.
- `Need source/name`: missing individual name or unsupported contact detail.
- `Live form blocked`: authentication/session prevents verification.

Redact SSNs, passport numbers, credentials, and similar sensitive identifiers in all notes and reports.
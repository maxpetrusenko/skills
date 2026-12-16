# eApp / SF85P / SF86 session notes

Session class: completing an NBIS/eApp clearance form from a local source-of-truth workbook, local PDFs, and Notion.

## Durable lessons

- A local evidence ledger is the safest center of gravity. Use it to decide what is confirmed, then use Notion/local PDFs only to resolve missing details.
- eApp review pages expose both substantive missing data and mechanical validation issues. Treat them differently:
  - Mechanical: missing yes/no, middle-initial checkbox for single-letter middle names, no-middle-name checkbox, stale save state.
  - Substantive: supervisor/contact/verifier/current-address details, reasons for leaving, relationship details, travel dates.
- Some eApp clicks time out even when navigation or selection succeeds. Re-read the page/snapshot before retrying or changing approach.
- For verifier/contact fields, weak web snippets are not enough. Do not invent supervisor names/titles/phone numbers. Employer-level public address/phone can be used for employer fields, but not as personal supervisor/verifier data unless the source explicitly supports it.
- If a required field permits `I don't know`, use it only when the source review genuinely found no confirmed data and the form needs that response to proceed. Flag it for review.
- For family/relatives, fill confirmed identity facts from approved family tree/source docs, but leave unknown DOB/place/citizenship/address fields unresolved rather than guessing.
- For long applications, always state in the closeout that final certify/sign/submit was not touched.

## Useful final-report shape

When interrupted or capped, report:

1. Sections completed or partially completed.
2. Current page/section.
3. Remaining gap classes, without sensitive values.
4. Explicit final-action status: not certified/submitted.
5. Any source files that remain useful for the next pass.

## Sensitive-output rule

Do not echo raw SSNs, passport numbers, certificate numbers, DOBs, phone numbers, or private email addresses in the final unless Max explicitly asks for a verification readback. For normal progress reports, use field labels and categories only.

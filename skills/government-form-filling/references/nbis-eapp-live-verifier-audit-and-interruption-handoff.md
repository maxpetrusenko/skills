# NBIS/eApp live verifier audit and interruption handoff

Use this reference when cleaning up SF85P/SF86 eApp reviewer-risk fields after Max has already authenticated a live session.

## What worked

- Treat reviewer guidance as a semantic checklist, not just validation errors. The live form can save successfully while still containing reviewer-risky answers.
- Audit verifier collisions across sections:
  - People Who Know You Well must be unique and should not be reused as residence, education, employment, or other verifiers.
  - Residence verifiers should be actual people where possible, not only companies/buildings.
  - Employment supervisor entries should be named people with titles/emails when known.
- Use both expanded form fields and collapsed summaries:
  - Collapsed summaries are efficient for checking existing names/titles across a section.
  - Expanded fields reveal disabled `I don't know` checkboxes, blank subfields, and fields hidden by summary formatting.
- After editing a live verifier/title field:
  1. Save the section.
  2. Verify the save state or absence of problem banners.
  3. Re-scrape the relevant summary.
  4. Compare against the reviewer checklist before moving on.

## Pitfalls

- Do not assume a green save means reviewer acceptance. eApp can save entries with form-provided `I don't know` checkboxes that may still be undesirable before final review.
- Do not rely only on the collapsed summary. It can make a block look complete while an expanded contact/verifier subsection is actually unknown/disabled.
- Do not spend the authenticated browser window writing broad explanations. Fill, save, verify, then summarize tersely.
- If tool-call budget or context interruption hits mid-form, final handoff should be operational, not narrative.

## Interruption handoff shape

When stopped by tool budget/context/session timeout, report:

1. Live sections actually edited and saved.
2. Local source/audit files updated.
3. Current known verifier/people/travel summaries.
4. Remaining blocker classes, not raw sensitive values.
5. Explicit note that final certify/submit was not touched.

For NBIS specifically, include remaining checks for:

- People Who Know You Well reuse.
- Residence verifier gaps.
- Education contact/verifier `I don't know` fields.
- Travel date/purpose inconsistencies.
- Package review errors after all section edits.

# NBIS/eApp Source Hierarchy and Desktop PDF Cache Notes

Use these notes for SF-85/SF-86/eApp/NBIS sessions where Max says a form is already filled on the desktop.

## Source hierarchy

When Max points out an already-filled desktop form, treat it as the primary source before Notion or ledgers:

1. Existing filled PDF/application export on Desktop or the task folder.
2. Signed/supporting PDFs that prove specific facts.
3. Task-specific local workbook/ledger Markdown.
4. Notion only for missing data or cross-checking.
5. Web search only for public organization-level fields, never personal verifier/supervisor details.

This order matters. If the user says “you have the form already filled on desktop,” stop roaming Notion first and inspect/extract the filled file.

## PDF extraction pattern

For fillable SF86/SF85-style PDFs, extract AcroForm fields to a reusable JSON cache before entering data:

- Use Python + pypdf/PyPDF2 to enumerate fields and values.
- Save the cache in the task folder, e.g. `sf86_prefilled_review3_fields.json`.
- Use the cache to map already-filled sections and detect sections that are mostly blank/placeholder-only.
- Do not assume that a visually filled PDF has later sections complete; verify field values by section.

## eApp session recovery

- NBIS/eApp sessions expire. Let Max handle password/MFA and only resume once the logged-in form is visible.
- If automation injected/entered data immediately before a timeout, verify persistence after login; do not assume the entry saved.
- Report the exact current auth/form state and the next section to resume, not a vague “continue later.”

## Accuracy pitfall

A support letter or sponsorship letter can establish identity/address/context for people, but it often lacks enough contact detail for eApp verifier/contact fields. Use it as evidence for what it actually says; do not promote “mentioned in a letter” into a fully valid relative/contact entry without corroborating address/phone/email/date facts.

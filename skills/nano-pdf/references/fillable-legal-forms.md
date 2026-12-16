# Fillable legal/government PDF forms

Use this when the PDF is a fillable legal/government form (SF86, immigration forms, benefits forms, background-check forms), especially if it has AcroForm/XFA-like field names.

## Durable workflow

1. Treat the document as legally sensitive. Do not invent values. Prefill only confirmed or low-risk facts and make conflicts explicit.
2. Inspect fields before editing visible text. Use Python + `pypdf` to list field names, current values, widgets, page locations, and repeated header fields.
3. Build a field map/workbook alongside the filled PDF:
   - section/question
   - PDF field name(s)
   - proposed value
   - source/evidence
   - confidence/status: filled, missing, conflict, needs user confirmation
4. Fill using `pypdf` field updates rather than visual PDF editing. For repeated fields like SSN headers, fill by pattern/loop and then verify all repeated values match.
5. For identity evidence, extract from source documents with OCR/vision and preserve exact values as evidence notes: certificate number, A-number, issue date/place, passport/driver license number, etc.
6. For long history sections (residence/employment/education/relatives), generate a missing-questions checklist instead of guessing. Ask for only the narrow fields needed to satisfy the form. For SF86 specifically, residence rows are not complete without verifiers, relatives need Latin legal names/DOB/birthplace/citizenship/current address/employment, and employment rows need employer address/supervisor/contact/reason-left plus discipline/fired yes-no.
7. Leave high-risk adjudicative sections (legal/police/drugs/security violations/financial delinquencies) unfilled or marked for explicit user confirmation unless source evidence is direct and the user has authorized that exact answer.
8. Round-trip verify after writing:
   - reopen output PDF with `pypdf`
   - count populated fields
   - compare intended values to actual field values
   - report mismatches separately
8. Keep the final response short: output path, number of fields filled, major conflicts, and next exact questions.

## Pitfalls

- Natural-language visual PDF editors are the wrong tool for high-stakes fillable forms; they may alter appearance without updating fields correctly.
- XFA/AcroForm field names can be nested and ugly. Do not hand-type large maps blindly; generate field inventories and scripts.
- Source systems may contain stale/incorrect identity data. Prefer government-source documents over casual notes, but flag contradictions instead of silently overwriting them.
- If an external account is not authenticated (Amazon, Google, LinkedIn), do not encode that as a tool failure. Ask the user to log in/export data or use another source.
- For SF86 residence history, leases/deeds/emails can establish address ranges, but Section 11 is not ready to fill until each residence also has the required verifier/contact. Keep approximate date ranges in the companion workbook and mark them `needs-verifier` rather than silently filling the PDF.

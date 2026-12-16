# Fillable PDF official forms from personal knowledge sources

Use when Max asks to fill a government/legal/personal PDF form from Notion or local records.

## Workflow

1. Inspect the PDF first, before searching data:
   - Use `pypdf.PdfReader(path).get_fields()` to count and identify AcroForm fields.
   - Extract first pages' text to understand section order and legal warnings.
   - If PyMuPDF is unavailable, do not install just for fields; `pypdf` is enough for AcroForm inspection/filling.

2. Pull facts from both live Notion and the local Notion mirror:
   - Live Notion API search can return broad/irrelevant database results.
   - The local mirror under `.../living-knowledgebase/raw/notion-live` often preserves nested personal pages and attachment filenames that live search misses.
   - Search narrow terms by domain: passport, citizenship, naturalization, SSN, driver license, residence, employment, education, spouse, relatives, foreign travel.

3. Classify data before filling:
   - Low-risk facts with clear source: name, DOB, contact info, document numbers/dates from explicit personal docs.
   - Needs confirmation: conflicting facts, legal status, other names, address/employment histories, foreign citizenship/passports, criminal/financial/medical/security yes-no sections.
   - Never infer penalty-of-false-statement answers from notes or vibes.

4. Fill only verified low-risk fields on the first pass:
   - Use `PdfWriter(clone_from=reader)` then `writer.update_page_form_field_values(page, values, auto_regenerate=True)` over all pages.
   - Re-open the output and verify every intended field value round-trips via `get_fields()`.
   - Save as a clearly marked draft, e.g. `*-prefilled-known-fields.pdf`.

5. Produce a separate missing-info checklist:
   - Put exact questions in a `.md` file next to the PDF.
   - Keep terminal reply privacy-light: file paths and categories, not SSNs/passport numbers unless explicitly requested.

## SF86-specific pitfall

SF86 has thousands of fields and many legal/security yes-no sections. Do not try to “complete” it from Notion alone. First pass should be a verified partial draft plus a missing-info checklist for SSN, birthplace conflicts, other names, physical identifiers, residence/employment/education histories, relatives, foreign contacts/travel, Selective Service, and all legal/security yes-no sections.

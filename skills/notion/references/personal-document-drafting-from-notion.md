# Personal document drafting from Notion/local mirror

Use when Max asks to draft a real-world personal/legal-ish document using info “in Notion” (travel consent letters, school forms, applications, authorization letters, etc.).

## Session-proven workflow

1. Load `notion` first and search live Notion for the people/documents named by Max.
   - Example searches: child name, spouse name variants, `passport`, `docs`, `birth certificate`, `Maksym`, `Petrusenko`.
2. If live Notion search is too broad or misses nested content, search the local Notion mirror:
   - `/Users/maxpetrusenko/Desktop/Projects/max/living-knowledgebase/raw/notion-live`
   - `search_files` is good for names and labels; `read_file` around hits is faster than walking every block.
3. Reconcile facts before drafting:
   - names and relationships
   - DOB
   - address/contact info
   - passport numbers, issuing country/type, issue dates, and expiration dates
   - stated travel/application dates and destinations
4. Resolve ambiguity instead of taking the first hit:
   - For Max's personal/family letters, use his personal email, not a work email found in school/employment records.
   - If a person has multiple passports in Notion, choose the passport appropriate to the document/nationality context (e.g. a U.S. travel consent letter may need the U.S. passport even if a Ukraine passport appears earlier).
   - Prefer newer/current document blocks over older nested child pages; verify labels like `Passport USA`, `new`, `old`, `Iss`, and `Exp`.
   - For travel-period language, avoid accidentally constraining the trip with school-return wording unless Max explicitly wants that. Use bounded-but-flexible phrasing such as “through [date], including any earlier return or reasonable extension if agreed by both parents.”
5. Keep terminal replies privacy-light. It is OK to put necessary PII inside the generated local document, but do not dump sensitive fields in the final reply unless Max needs them.
6. Produce editable + printable artifacts when the ask implies “download/sign/print”:
   - `.docx` for editing
   - `.pdf` for printing/signing
   - optional `.txt` for quick review
   - save under `~/Downloads/` unless Max gives a destination.
7. Verify files exist and sizes are nonzero. Read back the text/preview when possible.
8. Flag operational gotchas discovered while drafting, not as legal advice:
   - passport validity windows (e.g. Indonesia requires six months beyond arrival date and two blank visa pages)
   - visa duration mismatch (e.g. Bali e-VOA is 30 days + one 30-day extension; 2–3 month stays may require a different visa)
   - notarization/sign-in-front-of-notary requirements when the document is meant for airlines/immigration.

## PII hygiene

- Do not save full passport numbers, SSNs, passwords, or document URLs into memory or skill main text.
- Reference this workflow, not the user’s raw personal data.
- If a Notion block search returns passwords/secrets unrelated to the task, ignore them and do not repeat them.

## Useful commands/patterns

Search local Notion mirror:

```bash
rg -n "Valeriia|Valeriya|Theo Muradian|Passport #|passport number|Maksym|Petrusenko" \
  /Users/maxpetrusenko/Desktop/Projects/max/living-knowledgebase/raw/notion-live
```

Check Python document tooling:

```bash
python3 - <<'PY'
for m in ['docx', 'reportlab']:
    try:
        __import__(m); print(m+'=yes')
    except Exception as e:
        print(m+'=no', e)
PY
```

For `.docx` use `python-docx`; for PDF use `reportlab` when `pandoc`/LibreOffice is unnecessary or unavailable.

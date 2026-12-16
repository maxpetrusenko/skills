# DOCX resume tailoring workflow

Use when Max gives a `.docx` resume and asks to tailor it for a role/company.

## Session-proven pattern

1. Extract existing DOCX content and structure with `python-docx` first:
   ```bash
   python3 - <<'PY'
   from docx import Document
   from pathlib import Path
   p = Path('/path/to/resume.docx')
   print('exists', p.exists(), 'size', p.stat().st_size if p.exists() else None)
   doc = Document(str(p))
   for i, para in enumerate(doc.paragraphs):
       txt = para.text.strip()
       if txt:
           print(f'P{i}: {txt}')
   print('TABLES', len(doc.tables))
   PY
   ```
2. Research the target role from authoritative pages, not generic search snippets. For Firecrawl specifically, Google may CAPTCHA; go directly to `https://www.firecrawl.dev/careers`, then follow Ashby job links and use `document.body.innerText` / browser snapshot to capture role language.
3. Pull Max context from Notion/GBrain before rewriting:
   - `gbrain query "Max <role/company> resume ..."`
   - Notion search for target/company and resume-life notes when available.
4. Preserve the original resume. If rewriting from a role-specific source file, create a sibling backup like `*.original_before_<target>.docx` before saving generated output.
5. Save the tailored resume on Desktop with a target-specific name, e.g. `/Users/maxpetrusenko/Desktop/petrusenko_resume_firecrawl_product_engineer.docx`.
6. Verify by reopening the generated DOCX with `python-docx`, checking file size, paragraph count, and presence of target keywords.

## Positioning lesson from Firecrawl

Do not reuse federal/enterprise wording for tiny-team AI infra startups. Reframe toward:
- product owner who can engineer
- developer-facing APIs and DX
- agent/web/API tooling
- browser automation, scraping, web data, and integrations
- dogfooding, customer signal, ambiguity, fast shipping
- reliability controls only as product/DX enablers, not compliance theater

## Pitfalls

- Shell wrappers may reject here-doc scripts containing `&` as suspected backgrounding. If so, write a temporary Python file or run via the environment where `python-docx` is installed.
- The sandboxed execute_code Python may not have `docx`; local `python3` may. Prefer terminal/local Python for DOCX manipulation on Max's machine.
- Do not overwrite the only copy of the user-provided resume unless explicitly asked. Produce a Desktop copy and backup the source.

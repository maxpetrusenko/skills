---
name: legal-document-drafting
description: Use when drafting or revising a legal/official document.
---

# Legal / official document drafting

Turn source documents (photos of paper, scans, an already-notarised instrument) into a finished,
notary-ready document — with maximum fidelity to the source and no invented data. Also covers
producing an editable Word version of a printed document that exists only as photographs.

## Standing rules

1. **Maximum fidelity to the source template.** When the user points at an existing official
   document and asks for a variant, copy its structure, clause order, wording and typography
   verbatim. Change only the parties, the object, and the grant verb. Do not add clauses. Do not add
   restrictive or negative clauses ("без права продажи, отчуждения, дарения..."). Do not reorganise,
   retitle or "improve" the drafting, and do not replace the source's wording with your own
   paraphrase of the same idea. If something genuinely looks missing, raise it in chat — never in the
   document body. A notarised source is the authority on how the instrument is drafted; agent-authored
   additions read as untrustworthy and get deleted in review, which costs a full rebuild.

2. **Scope is the grant verb, not a restriction list.** Bound the authority by writing the action
   narrowly — "поставить на государственный кадастровый учет и зарегистрировать право собственности".
   A power of attorney grants only what it states, so a narrow verb does the work a "без права ..."
   block would, while leaving the source's conventions intact.

3. **Never invent identity, property or date data.** ФИО, date and place of birth, citizenship, sex,
   passport series/number/issuer/department code, СНИЛС/ИНН, registration address, property address
   and cadastral number all come from a document the user supplied. Leave a marked blank (`____`)
   instead and list it in the fill-in file. One invented digit fails at the notary.

4. **One deliverable per folder.** A folder holding the source scans plus a first-pass OCR plus two
   candidate .docx will make the user ask "which doc do I check?". Ship exactly one deliverable, named
   `<DocType>_<Party>_<Purpose>.docx`; name reference artifacts so they cannot be mistaken for it
   (e.g. `Source_OCR_...`); delete superseded builds; and state the full path in the reply. Do not
   paste the document body into chat as the deliverable.

5. **Reply shape.** The path of the one file to open; what differs from the source and why; the exact
   blanks still to fill. Short, lowercase, no preamble. Never call a document finished or ready to
   sign — say which fields remain.
6. **Names in the source's script only.** A Cyrillic source means Cyrillic throughout: no Latin transliteration in parentheses even when the underlying passport is bilingual, and no shortening or initialling the source does not use. Keep the case each slot requires — the representative after "уполномочиваю" takes the accusative, the principal after "Я, гр." the nominative.

## Procedure

1. **Read every source image individually.** One `vision_analyze` call per page. Ask for an exact
   transcription preserving line breaks, headings, numbering, page numbers and any catchword, and ask
   explicitly whether the shot is a single page or a two-page spread and whether a column is cut off.
   Do not try to read several photos in one call — whole-page requests return one page. Then re-read every proper noun, number, date and address on a cropped, upscaled copy before it enters the document (`references/photo-ocr-verification.md`): a whole-page read is a good index and a bad witness, because it silently normalises a surname to a more common spelling.
2. **Reconstruct page order and de-duplicate.** Printed documents carry a catchword (контрольное
   слово) at the foot of a page — the first letters of the next page's first word ("2. Калу-" → next
   page opens "га"). Use it to prove order and detect gaps. A photo of a two-page spread usually
   duplicates, in a cut-off facing column, a page that another photo shows in full: keep the full one,
   drop the fragment. Join sentences that break mid-word across the catchword. Before drafting, confirm the roles in one line — who owns, who acts, what the act is — because roles are per matter: the principal in the source may be the representative, or absent, in the new instrument. Never carry a role forward from a previous document, or from your own earlier transcription of one.
3. **Pick the build path by the source.** If the source is itself a `.docx`, copy that file and substitute into it — layout, style parts and every clause you did not enumerate come along for free, and that is what "change only the names" means. The block-list path below is for photo/text-only sources and genuinely new documents: a rebuild silently drops the sections it does not enumerate (court and administrative-procedure paragraphs, ЖК/ТСЖ/РЭУ, closing boilerplate) and reads as a different document to the person who wrote the original. Recipe: `legal-instrument-drafting` → `references/docx-derivative-editing.md`.
   Keep the body as a list of `(kind, text)`
   tuples in a script and build with `python-docx`, so a revision is one edited block plus a re-run —
   that is what makes "remove your text" a ten-second change instead of a re-layout. See
   `templates/notarial_docx_builder.py` for the working skeleton and the exact styling: Times New
   Roman 12, justified, 1.15 line spacing, 1.25 cm first-line indent, margins 2 / 2 / 2.5 / 1.5 cm,
   centred bold 14 pt title, and bold lead-in runs for the clause openers the source bolds
   ("с правом представления и получения ...").
4. **Emit a plain-text twin** of the same blocks next to the .docx — readable in a terminal, diffable
   against the source OCR.
5. **Write a fill-in checklist** listing every `____`, what goes in it, and which file each already
   filled datum came from. Add the practical blockers the user will hit at the notary — see
   `references/ru-notarial-conventions.md`.
6. **Verify the built file.** Read it back (`read_file` auto-extracts .docx) and, when the instruction
   was to remove text, assert the removal in code: grep the extracted text for each banned stem and
   print absent/FOUND. Report what the check returned rather than asserting it.

## Pitfalls

- "Translate to <X>" where the source is already in X is a no-op. Say so in one line and deliver the
  verbatim text; never manufacture a translation or a paraphrase.
- Dates and the place of execution in a notarial instrument stay blank for the notary by default, but fill what the user asks for: when the user says to place today's date, write it in words in BOTH the header and the certification block ("одиннадцатого сентября две тысячи двадцать шестого года"), because the user's instruction overrides the default. An instrument
  without a date is void (ст. 186 ГК РФ).
- A property in a different country invalidates the authorities list: the registration body follows the
  object's location. When the source's organs list no longer matches the object, flag it in the reply —
  do not silently rewrite the list, and do not silently leave it either.
- Russian legal sites often serve windows-1251. Decode cp1251 when utf-8 yields mojibake, before
  concluding a page is empty or unreadable.
- Keep the source OCR as a separate, clearly named artifact. It is reference material, not a second
  deliverable, and it must not sit next to the real one looking equally final.
- A Cyrillic word containing one Latin lookalike letter (К/k, С/c, р/p, В/B, М/M, а/a, е/e) renders identically on screen and breaks search and copy-paste. Grep the built text for it before shipping.
- The user may delete the generator and the build between turns. Keep the generator script in the matter folder next to the deliverable so a rebuild is one command rather than a re-derivation.

## Support files

- `references/ru-notarial-conventions.md` — mandatory реквизиты, address/date formats, when notarial
  certification is required, foreign-passport handling, RF vs UA registration bodies.
- `references/ru-legal-source-lookup.md` — reaching Russian legal template sources: rotating Brave key
  wrapper, direct fetch with cp1251 fallback, which sources are canonical.
- `references/photo-ocr-verification.md` — crop-and-upscale recipe, the character-confusion classes to check, and the cheap cross-checks to run before a name or number enters an instrument.
- `templates/notarial_docx_builder.py` — copy-and-modify docx generator for notarial-form documents.

# Deriving an instrument from an existing `.docx`

When the user hands over a document that already went through a notary and asks for "the same thing, different names", the deliverable is that file with substitutions, not a rebuilt lookalike. Everything here serves that goal: the source's own layout, the source's own clause wording, and a provable diff of exactly what changed.

## Why copy instead of rebuild

A `.docx` is a package. Layout, fonts, margins, spacing and page size live outside the text, so a rebuilt document can only approximate them — and to the person who wrote the original it reads as a different document.

A rebuild also loses text silently: whatever the new block list does not enumerate simply disappears. The sections that go missing this way are the ones that look optional — court and administrative-procedure paragraphs, the ЖК/ТСЖ/РЭУ paragraph, the closing boilerplate, the tail of a long powers clause. Nothing in the output flags their absence.

Tell-tales of a rebuilt or hand-rolled file, in the order you will hit them:

| Symptom | What it means |
| --- | --- |
| Extracted text contains literal `<w:t …>` / `xml:space="preserve"` strings | the writer escaped markup into the run text |
| No `word/styles.xml`, `word/fontTable.xml`, `word/numbering.xml` in the zip | built from scratch, not derived |
| Same text but different pagination than the source | paragraph/spacing properties were replaced |
| A whole clause missing mid-document | the builder's block list was incomplete |

## The substitution recipe

1. `shutil.copyfile(source, target)` — the copy is the working document.
2. Open the copy with `python-docx`; hold a `(old, new)` list of exactly the fields that change.
3. Apply every pair to every paragraph, then assert each pair matched exactly once.
4. Save, verify at the package level (below), report the changed paragraphs.

```python
import shutil
from docx import Document


def replace_in_paragraph(par, old, new):
    """Replace old with new inside one paragraph, keeping its formatting."""
    full = par.text
    pos = full.find(old)
    if pos < 0:
        return False
    runs = par.runs
    if not runs:
        return False
    if len(runs) == 1:                                  # the common case
        runs[0].text = full[:pos] + new + full[pos + len(old):]
        return True
    # the match spans several runs: locate them, write into the first, clear the rest
    start_run = end_run = None
    start_off = end_off = skip = 0
    for i, r in enumerate(runs):
        rlen = len(r.text)
        if start_run is None and pos < skip + rlen:
            start_run, start_off = i, pos - skip
        if start_run is not None and pos + len(old) <= skip + rlen:
            end_run, end_off = i, pos + len(old) - skip
            break
        skip += rlen
    if start_run is None or end_run is None:
        return False
    if start_run == end_run:
        r = runs[start_run]
        r.text = r.text[:start_off] + new + r.text[end_off:]
    else:
        runs[start_run].text = runs[start_run].text[:start_off] + new
        for i in range(start_run + 1, end_run):
            runs[i].text = ""
        runs[end_run].text = runs[end_run].text[end_off:]
    return True


shutil.copyfile(SRC, DST)
doc = Document(DST)
counts = {i: 0 for i in range(len(PAIRS))}
for par in doc.paragraphs:
    for i, (old, new) in enumerate(PAIRS):
        if replace_in_paragraph(par, old, new):
            counts[i] += 1          # no `break`: one paragraph can need several pairs
bad = [PAIRS[i][0][:60] for i, n in counts.items() if n != 1]
assert not bad, ("pair did not apply exactly once", bad)
doc.save(DST)
```

Two lines in that snippet are load-bearing:

- **No early `break` after a match.** One sentence often carries more than one field change — the grant verb at the head and a sub-grant list further in. Stopping at the first pair leaves the old scope in the document.
- **The count assertion.** An `old` string copied out of an extraction can fail to match the stored XML over invisible differences (non-breaking space, `«»` versus `"`), and nothing downstream will tell you. On a zero match, print the paragraph list and copy the paragraph from there rather than editing the string by eye.

## Anchoring a pair: substring, whole paragraph, or list order

A pair matches as a substring of any paragraph — correct for a field living inside a sentence (party block, object address, a date in a phrase). Two collisions prove it is wrong for a field that occupies a line of its own; both abort at the count assertion instead of corrupting the file:

- **A short pair also matches inside data you just inserted.** Replacing the standalone certification line `Российская Федерация` with a bare pair counts 2 matches, because the party block substituted earlier in the same run ends `гражданство: Российская Федерация`. Handle a standalone line as a whole-paragraph map keyed on `par.text`:

  ```python
  EXACT = {"Российская Федерация": DASH, "Город Калуга, Калужская область": DASH}
  exact = {k: 0 for k in EXACT}
  for par in doc.paragraphs:
      if par.text in EXACT and par.runs:
          par.runs[0].text = EXACT[par.text]
          for r in par.runs[1:]:
              r.text = ""
          exact[par.text] += 1
  assert all(n == 1 for n in exact.values()), exact
  ```

- **Overlapping pairs resolve in list order.** A header line reading `<city>, <region>, <date>` contains the standalone city line verbatim, so a bare city pair consumes the header first and the longer pair then matches nothing (count 0). List the longer, more specific pair first.

Both failures raise before `doc.save()`, so the file at the target path is still the untouched `shutil.copyfile` copy — an aborted build leaves a plain duplicate of the source wearing the deliverable's name. Never report from that file: re-run to exit 0 and verify afterwards. Run the builder **unpiped** and read its own exit code; `| tail` or `| grep` returns the pipe's status and hides the assertion failure.

## Verification battery

`scripts/docx_delta_verify.py <source.docx> <edited.docx>` runs all of this and exits non-zero on failure.

1. **Package parts.** Every zip member except `word/document.xml` (and the doc-property parts) must hash identical to the source; that is what proves the copy kept the source's layout.
   ```bash
   unzip -p "$SRC" word/styles.xml | shasum
   unzip -p "$DST" word/styles.xml | shasum
   ```
2. **Paragraph count and non-text XML.** Strip every `<w:t>` from each `<w:p>` and compare what remains: a paragraph whose non-text XML differs is a formatting change nobody asked for. On a substitution edit the expected answer is an empty list.
3. **Changed-paragraph delta.** Print before/after for every paragraph whose text changed — this doubles as the report to the user.
4. **String scan.** Assert the outgoing parties, old object address, old amounts and old registry number are gone and the incoming ones are present. A substitution that silently failed is a wrong party in a legal document.
5. **Render check.** `soffice --headless --convert-to pdf --outdir /tmp/render <edited>` proves a real word processor opens it. Compare the page count against the source render only as a sanity check: removing text legitimately shortens the file, so a smaller page count is not a defect.

Reading the finished text back with `read_file` on the `.docx` is how you read the document; it is not proof that the file opens.

## Report shape

Lead with the path. Then the delta as a number — "N of M paragraphs changed, the rest byte-identical" — then each changed paragraph's before/after, then the judgment calls as swappable one-liners: a grammar quirk kept because the source has it, a field the ID does not carry, the date, anything the user may want flipped. Name the builder script second so the next correction is one edit and one re-run.

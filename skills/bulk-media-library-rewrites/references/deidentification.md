# De-identifying a library: stripping real names from metadata, paths and keys

Class of task: a finished library's human-readable metadata carries real people's names
(instructors, performers, models, subjects) that must be replaced before it is served, published
or handed on. The edit is a find-and-replace, which is exactly why it is dangerous: it under-applies
silently, and the person who wrote the map is the worst possible auditor of it.

## Build the name list from the SOURCE, by grammatical position

Extract people from the source tree by the grammar around them, never by capitalisation or token
frequency:

- `by X`, `X teaches|discusses|shares|demonstrates|explains`
- `her|his|their model X` — and cover misspellings of the cue word, which exist (`model` -> `mode`)
- `X and Y` coordination lists
- possessives, with any apostrophe encoding and with none at all

**Never curate the list from the credited field.** An `author`/`artist`/`contributor` column is the
smallest possible view: it holds only the people someone chose to credit, and only for the rows they
did. The prose is far wider and carries the performers the field omits entirely.

Run the extraction over the WHOLE source tree and map every name it returns in one pass. Expect a
long tail of names appearing in one or two rows — those are the ones a hand pass drops.

Measured scale of getting this wrong: a map hand-curated from the credited field (~40 people) looked
complete, passed its own residue check with zero survivors, and had missed 25 further people and 250
occurrences of their names. Three of the missed names each outranked several mapped people by row
count (52, 37 and 21 rows against 1-2 each). The extraction is cheap; the hand scan is the mistake.

## Rule shape for the replacement map

- One `<original><TAB><replacement>` per person in a plain TSV, so the mapping is reviewable and
  diffable.
- **Longest pattern first.** Sort by pattern length descending so a fuller form wins: `ms-reemah`
  before `reemah`, `hajime-kinoko` before `kinoko`, `fred-hatt` before `fred`.
- Word-boundary anchored and case-insensitive. A trailing possessive then needs no special case:
  the boundary turns `Gorgone's` into `Vera's` on its own.
- **But a pattern that ENDS in punctuation never fires under a trailing `\b`.** The trailing boundary
  asserts "a word character follows", so `\bAnna Bones'\b` cannot match `Anna Bones' Single-Column
  Tie`, where a space follows the apostrophe. The source form needing it is common — sources write
  quote-only possessives — so the rule is present, counted in the rule total, and completely inert.
  Compile the trailing guard as `(?!\w)` instead: identical for every pattern ending in a word
  character, while punctuation-terminated rules start firing. Verify such a change by enumerating the
  rules whose pattern ends in a non-word character — that list IS the entire blast radius — then grep
  the output for doubled suffixes (`Adlerss`, `Adler'ss`) to prove the longest-first ordering held.
  Because it cannot change behaviour for any other rule, this is a safe edit to make to a map that is
  already working.
- **Emit every rule containing an apostrophe in BOTH encodings**, ASCII `'` and typographic
  `\u2019`, generated automatically rather than remembered. Prose uses U+2019; a hand-written ASCII
  rule silently never fires, and its ASCII survivor count really is 0 — so the check passes over
  live residue. This is the highest-value one-line fix in the whole procedure.
- **Plural and apostrophe-less possessive forms are separate entries.** `\bBanana\b` cannot match
  `Bananas`. A human reads `Banana's Agura Harness` and `Bananas Lacing Forearm Binder` as one word;
  the regex does not.
- **Two forms per person**: the display form for prose and the slug form for the machine field.
  Normalise the machine field to lowercase kebab after scrubbing, or it ends up mixed (`Vera`
  beside `otto-brandt`) and stops joining.
- **Apply the map inside the builder on every write**, not as a one-off pass over the output. The
  builder reads the unscrubbed sources, so the next rebuild silently restores every name removed.
- **Document the deliberately unmapped tokens in the map file itself**, or a later editor will
  "fix" them.

## Collisions: tokens that are both a person and a noun

A blind find-and-replace corrupts the text. Real examples:

| token | why it is dangerous |
|---|---|
| `Bones` | a tie name (`Bones & Ropes Third Rope`), not the performer Anna Bones |
| `Fred` | bare `Fred` is one performer's model; `Fred Hatt` is a different, credited instructor |
| `Cat` | `model Cat` is a person; `cat` is otherwise an ordinary word |
| `Lavender` | both a performer and a public tie name (`Lavender Harness`) |
| `Doll` | a compound handle contains it; bare `doll` does not mean a person |
| `Diamond`, `Bamboo`, `Basket`, `Tengu`, `Mermaid` | rope vocabulary and tie names, never people |

Rules learned:

- Where a bare token is both a person and a common noun, map a **context-qualified phrase**
  (`model Cat`) rather than the bare token, and accept that the bare form stays.
- **Disambiguate a bare first name from the machine field, not from the string.** `Fred's Leg Ties`
  and `freds-leg-ties` look like the standalone model, but that program's credited author is the
  other instructor, so the possessive belongs to the instructor. Deciding from the string alone gets
  it backwards.
- **A harness or tie named after its performer carries her name and travels with her**
  (`Lavender Harness` -> `Lila Harness`, `Doll's Bamboo Harness` -> `Vesper's`, `<X> Harness` ->
  `<pseudonym> Harness`). Treat `<name> Harness` as part of that person's entry set, not as rope
  vocabulary.

## Paths are slugs, so the prose rules do not match them

Directory and program names are slugs, so `\bGorgone\b` never fires on `gorgones`. Cleaning only
the text fields leaves the names in the trees, leaking through every path field in the index and
sidecars.

- Path components need their own rules, and the possessive/plural forms must be **derived
  mechanically for every person** in the map. Hand-picking a handful of plurals leaves the rest:
  one pass covered six plurals and still missed `kinokos` (14 directories), `dolls`, `bananas`,
  `xana`, `misungui`, `lexi`, `miah` and several full-name directory slugs.
- **Take the count of name-bearing directories off the disk, not off the rules written.** The same
  pass reported 24 renamed directories and believed that was the set; the real number was 51.
- Path-scoping is safe where prose-scoping is not: bare `lavender` inside a path is unambiguously
  the performer.

### Renaming a directory breaks any join back to the source

The source tree keeps its original directory names forever, so a renamed program directory no
longer matches its payload:

- Keep an old -> new dirmap and **translate the directory back before the payload lookup**, or
  every renamed program silently loses its titles and descriptions.
- **Merge the dirmap, never overwrite it** — a later run renaming one more directory must not erase
  the earlier mappings.
- **Take program identity from the index entry, not from the payload join.** A row built from the
  payload alone is written with no program/title/author whenever the lookup misses, and nothing
  raises. `NO PAYLOAD MATCH: 0` is the tell that the map is wired correctly.

## Do not rename the object keys as part of a text scrub

Keys and any id derived from them (`videoId`-style, built by stripping the extension and replacing
`/` with `--`) are load-bearing: buyer progress, bookmarks and analytics rows join on them. A key
rename is a migration with a cutover, not a find-and-replace — but size it honestly. Renaming a key
is a server-side copy inside the store, so a thousand objects move between key names with **no
re-upload of the media at all**; the bytes never travel. The expensive half is the database cutover,
so a cost objection to re-keying is almost always wrong, and the real reason to sequence the work
carefully is the cutover, not the transfer.

So the keys keep the real names and only the human-readable fields and local paths get cleaned. Say
that explicitly when reporting, so it does not read as an oversight. Same for a source brand or
publisher name in the text: it is not a person, has no map entry, and needs a decision rather than a
rule.

## Verification: the map cannot verify itself

Five independent traps, every one of which has produced a false "clean" result:

1. **Checking the input.** A residue scan that greps the source proves nothing about the shipped
   value.
2. **Scanning for the map's own keys.** Circular: it can only find names someone already thought to
   map. It reports zero survivors while unmapped people sit in the shipped text.
3. **A stale join after a rename.** Any checker holding pre-rename paths reports `NO LEDGER ROW`
   for exactly the files in renamed directories. That is a stale join, not data loss — translate
   through the dirmap, and treat a failure count equal to the renamed-directory count as that
   signature.
4. **A matching row count.** One file can be absent from the library while every remaining row
   verifies clean.
5. **The map's replacement column vouching for itself.** Every sweep below compares the output against
   the sources or the map, so nothing ever questions the map's right-hand side and a real, identifiable
   person sitting there passes all of them. Worst in a credit position ("inspired by <name>"), which
   credits a stranger with work they had no part in. Adjudicate the pseudonym list by hand and prefer
   paraphrasing a credit to inventing a person for it.

Run `scripts/verify_deidentification.py --source <src> --shipped <out> --map <map.tsv>`. It derives
the names from the source itself, checks the shipped values, and fails loudly.

Then have an independent agent attack the result. Give it these instructions, because each one is a
way the first attempt lied:

- Build the person list yourself from the SOURCE. Do not read the name map to build it.
- Do not trust the map, the index, or any self-report — including your own.
- Every name check runs against the SHIPPED value, never the input.
- Translate old paths through the dirmap before joining, and check whether a failure count equals
  the renamed-directory count before believing it is data loss.
- Assume the fix introduced new problems.

That review is what found the unmapped people, the encoding bug and the unrenamed directories, after
the map-driven self-check had reported a clean result. Spot-check the verifier's numbers before
acting — but do not assume the verifier is the one that is wrong; when its directory count
disagreed with a recount here, the recount was the flawed one.

Finish with a scan for capitalised person-like tokens that are neither pseudonyms nor domain
vocabulary, to surface any remaining tail.

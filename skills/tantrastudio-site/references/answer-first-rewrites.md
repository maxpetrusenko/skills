# Answer-first rewrites of localized article routes (2026-09-16)

Lane: `site/blog/{yoni-healing,what-is-tantra-massage,tantra-vs-regular-massage}.html` rewritten
answer-first, FAQPage extended, booking-by-request block added, 236 catalog entries across de/es/fr/ru.
Merged as `4e73c24` (PR #44). Read this before touching any localized article route.

## Which routes are localized (this is the cost driver)

The locale set is 14 routes per locale, eight of them blog articles. Editing an ENGLISH string on a
localized route is not English-only work: the locale pages are generated from a catalog keyed by the
English string, so every new or changed string needs entries in `site-tools/locales/{de,es,fr,ru}.json`
and a regenerated locale page. Check first:

```bash
python3 site-tools/gen-locales.py --check          # which routes are in the catalog set
ls tests/fixtures/sd-baseline/tantra/ | grep -c "^de__"
```

A page that is NOT in the set (e.g. `tantra-vs-regular-massage`) is an English-only edit.

## Parallel-lane rule: fragments, never the shared catalogs

Two lanes editing `de.json` concurrently clobber each other. Contract that worked: each lane owns one
article plus one fragment file (`site-tools/locales/_additions-<slug>.json`, shape
`{"de": {"<EN string>": "<translation>"}, "es": …, "fr": …, "ru": …}`), and the parent merges with a
dry-run-first merger that refuses to overwrite an existing translation. `
_additions-*.json` are scratch:
delete after merging so they never land in a commit.

Every fragment key must be a verbatim substring of the edited page, otherwise the extractor never emits
it and the translation is dead weight. Verify with the generator's own extractor:
`gen-locales.translatable_strings(path)` on the edited file — the fragment key set must equal
`extracted − already-translated`.

## Load-bearing generator order (this broke the sweep twice)

`gen-locales` → `gen-courses` → `gen-sitemap`.

`gen-courses` owns the localized Courses dropdown. Running `gen-locales` AFTER it rewrites 14 pages with
English dropdown titles, which turns `check-courses-nav` and `test-courses-gen` red. If you regenerate
locales for any reason, re-run `gen-courses` afterwards and confirm idempotency
(`gen-courses --check` → `OK — … in sync`).

The gate wrapper prints `ALL GATES GREEN` when green (red is `GATE SET RED`). Scripting against
`GATE SET GREEN` silently never commits.

## sd-check baselines move when you add a JSON-LD block

Adding a FAQPage block changes the shape digest for the page **and each of its four locale twins**. The
fixture set is flat: `tests/fixtures/sd-baseline/tantra/{,de__,es__,fr__,ru__}blog__<slug>.json`, with
`_index.json` holding the per-route digests. Recapture per route:

```bash
for r in /blog/<slug> /de/blog/<slug> /es/blog/<slug> /fr/blog/<slug> /ru/blog/<slug>; do
  python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml --update-baseline --route "$r"
done
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml   # want error=0
```

Pitfalls: `--report-only` prints a summary and NO findings, so grepping its output for findings yields
an empty list and a loop over it silently does nothing. Finding lines start with whitespace, so
`grep "^\[E\]"` misses them — use `grep -F "[E]"`.

## A duplicate JSON-LD identity can come from translation, not markup

`duplicate-type-conflict … Question node with one identity carries conflicting values for:
acceptedAnswer` on `/ru/blog/what-is-tantra-massage`: Russian has no article, so `What is tantra massage?`
and `What is a tantra massage?` both translated to `Что такое тантра-массаж?` → two Question nodes, one
identity, two answers. Fix in the catalog (disambiguate one wording), not in the HTML. English hides this
because the article makes the strings distinct. Any article-less target language (ru, and zh/ja if added)
can hit it whenever two FAQ questions differ only by an article.

## Catalog internals worth knowing

- `_identical_ok` is a top-level list in each catalog holding strings that are legitimately identical
  across languages: dates, phone, brand line. A new date string (e.g. a `dateModified` bump) must be
  appended there or the locale reports it untranslated.
- A visible byline like `· 2026-08-14 · 8 min read` is a single catalog key including the date; the enum
  value `· 2026-09-16 · 10 min read` must be added to all four catalogs. The house rate is ~230 wpm
  (5 min read ↔ ~1,150 words), so recompute the read time when a rewrite changes length materially.
- Keep the visible freshness line equal to the schema `dateModified`. A page whose schema says modified
today while its visible line still shows August is an inconsistency an editor will spot.

## Do not chase the red Browser Tests check

`.github/workflows/browser-tests.yml` ("Browser Tests") fails on essentially every run, main included:
`Error: http://127.0.0.1:3311/api/status is already used` — the suite tries to boot its own server on a
hardcoded port on the shared `contabo-builder` runner. Confirm with `gh run list --workflow
browser-tests.yml --limit 10`; if main is red too, it is environmental, not your diff. It is not a required
check for merge.

## gh from a worktree

`gh pr merge --delete-branch` fails with `fatal: 'main' is already used by worktree at …` because another
checkout holds `main`. Merge through the API instead:

```bash
gh api -X PUT repos/<owner>/<repo>/pulls/<n>/merge -f merge_method=squash
```

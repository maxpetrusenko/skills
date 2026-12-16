# Search Console query export → content decisions

Turning a GSC query table into shipped pages and answer blocks, and vetting the
link targets a published dataset is meant to earn. Read-only audit posture lives
in the skill's SKILL.md; this file is the decision procedure.

## What the export can and cannot support

- The query table has **no average-position column and no Pages dimension**. It
  supports coverage verdicts ("N impressions exist for this intent and no live URL
  states it verbatim"), never ranking verdicts ("this page ranks for it"). Never
  write a position number or a "we rank #N" claim from a query-level export.
- **Anonymised queries are withheld.** The export is incomplete by design, so "no
  query for X" is not "no demand for X". Say which direction the check ran.
- A property's impressions are that property's, not the market's: a query showing
  183 impressions on a small site is a niche signal, not volume.
- Row counts: assert the parsed row count equals the export's own "N of N" footer,
  and cross-check summed clicks/impressions against the summary counters before
  the numbers go into any page, chart or report.

## Step 1 — the verbatim-coverage test

For every query, ask whether the live corpus states that intent in words. Strip
`<script>`/nav/footer first, then search BODY copy — the shared header, footer and
related-card boilerplate match lots of phrases and produce false COVERED verdicts.

```bash
python3 - <<'PY'
import re, pathlib, json
queries = json.load(open('queries.json'))          # [{'q':..., 'clicks':..., 'impressions':...}]
pages = {}
for p in pathlib.Path('site').rglob('*.html'):
    t = p.read_text()
    t = re.sub(r'<(script|style)\b.*?</\1>', ' ', t, flags=re.S|re.I)
    t = re.sub(r'<(header|footer|nav)\b.*?</\1>', ' ', t, flags=re.S|re.I)
    pages[str(p)] = re.sub(r'<[^>]+>', ' ', t).lower()
for row in queries:
    q = row['q'].lower().strip()
    hits = [f for f, body in pages.items() if q in body]
    print(('COVERED ' if hits else 'MISSING '), row['impressions'], q, hits[:2])
PY
```

Report per intent: COVERED (with the URL) / PARTIAL (the words appear, but not as
an answer to the question) / MISSING. A cluster of misses on one intent is the
finding — not the individual rows.

## Step 2 — cluster shape → the work

| Cluster shape | Verdict |
|---|---|
| Impressions, 0 clicks, a page exists but no verbatim match | **On-page answer block**, not a new page: a question-shaped H2 plus a self-contained literal answer in the first sentence, mirrored into the page's FAQ/structured data |
| Impressions and **no URL at all** for the intent | Build the page (then run the wiring checklist below) |
| 1-5 impressions across 1-3 queries | Fold into the nearest existing page; below the signal threshold for its own page |
| Brand / navigational queries | Served by the homepage; no work |
| Junk rows (operator strings like `-site:`, single tokens, `yes`/`ja`/`de mi ez?`, typo harvests) | Excluded from the report; never used as evidence of demand |
| A cluster whose page is deliberately noindex (funnel/gate page) | The indexable answer belongs on a different page — do not flip the noindex |

Two readings worth internalising:

- **A definitional cluster with impressions and 0% CTR is an AEO play, not a click
  play.** "what is X" traffic is answered on the SERP itself; the durable win is
  being the cited/expanded source, so measure impressions and citation, not clicks.
- **Most "gaps" are answer gaps, not page gaps.** When the hits show the intent
already has a page but the page never says the phrase, adding pages multiplies
  thin URLs; tightening the existing page is what moves it.

## Step 3 — non-English demand

Check CTR per language before building a translation: a single query in another
language can be the highest-CTR cluster in the whole export. A translated page is a
new URL with its own hero, hreflang pairing, sitemap and llms.txt entry, and copy
written natively rather than machine-translated — the funnel for a sensitive service
lives in the wording. Its hero SHOULD be the English counterpart's (see the hero
rules in the site skill); exempt translation pairs from duplicate-image findings.

## Step 4 — wiring checklist for every new route

Page → `sitemap.xml` → `llms.txt` → index/blog card → structured-data baseline
entry. The repo's own validator names what is missing (`validate-site.py`,
`sd-check.py --update-baseline`), so run it before pushing. Verify live after the
deploy by curling the new URL for a marker only the new build contains — the
sitemap listing it is not proof it returns 200.

## Step 5 — link-target vetting for the published dataset

A citable data page earns links by being citable, not by submission volume.

- **Verify dofollow on the RENDERED listing, not in the pitch.** Fetch the page a
  listing would appear on and read the `rel` on its outbound anchors.
- **A page where some outbound links are `nofollow`/`sponsored` (ads, affiliate
  blocks) and editorial listings are not is the signal that the distinction is
  deliberate.** A page where nothing is escaped is either honest or careless; say
  which you observed.
- **Reject a free tier whose dofollow requires a reciprocal badge or a top-N
  ranking position.** That is a link exchange or a paid placement in disguise, and
  the badge is a negative on a sensitive-niche site.
- **Treat a "DR N free backlink" pitch as self-promotion when the account pushing
  it is the directory's own operator.** Check the site for the linked social
  handle before evaluating the directory on its merits.
- **Rank targets by who cites data**: data-journalism publications with submission
  guidelines, researcher/journalist data pages, niche-exact directories, and
  roundups that already link to comparable datasets. Mass "launch directory"
  lists are mostly nofollow and low-value; expect a handful of referring domains
  per asset, not dozens.
- Publishing the dataset under an open licence (e.g. CC BY 4.0) with an explicit
  citation block and CSV/JSON downloads is what makes it quotable — state the
  licence and the attribution line on the page and in the export itself.

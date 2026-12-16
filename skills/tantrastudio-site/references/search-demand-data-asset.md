# First-party search-demand data pages

Turning a pasted Search Console export into a citable dataset page on `tantrastudio.app`.

## Trigger

Max pastes an export ("here is info from GSC") and asks to update the brain and/or use it, or asks for backlinks for a Max-owned site. For this brand the cheapest citable asset is its own query data: the win is being the first credible source that publishes the number (ranked tactics live in the manager brain at `shared/ops/ai-search-traffic-playbook-2026`; the source tweet that framed this session reduces to "be the claim, structure the page to be cited, do not beg or buy links").

Shipped instance: `/research/tantra-massage-search-demand-2026` (`site/research/tantra-massage-search-demand-2026.html`), dataset at `site/data/tantra-massage-search-demand-2026.{csv,json}`, 212 queries, window 2026-08-05..2026-09-10, 167 clicks, 1,317 impressions, 12.68% CTR. Analysis lives in `brain/shared/projects/tantra-studio-seo-gsc.md`.

## Procedure

1. **Transcribe the pasted export VERBATIM** into a TSV (`query<TAB>clicks<TAB>impressions`) outside the repo, one row per line. Do not normalise, re-order, or fix typos.
2. **Parse and classify in one script** with explicit regex families: city/place, definitional (`^(what is|what's|define|definition|meaning|means|difference|how to)`), modality (tantra, lingam, yoni, shibari/rope, gong/sound, somatic, reiki+NLP+energy, movement/breath, orgasm-pleasure gap, good girl syndrome), `near me`, branded, and non-English markers (FR/DE/NL/SV/AR). Long operator queries (a `-site:` exclusion string) are not organic intent — classify them out and keep them note-only.
3. **Assert before writing anything into HTML**: parsed row count == the export's own row footer (`1-212 of 212`), and the clicks/impressions sums == the totals quoted in copy. A mismatch means the transcription is wrong, not the export.
4. **Emit three artifacts**: `site/data/<slug>.csv` and `site/data/<slug>.json` (public, columns documented on the page) plus an internal `stats.json` that is the ONLY source page copy may quote.
5. **Write the brain page** from `stats.json` — verbatim full query table + computed clusters + the actions derived. Commit, then sync, then read the page back (`gbrain-write-ops`).
6. **Build the page from `stats.json` only.** A number that is not in that file does not go on the page.

## Page shape (the block order that gets cited)

1. **Key Takeaways**: 10-14 ONE-LINE quotable stats, each a sentence a journalist can lift verbatim.
2. The honest headline answer in the opening paragraph.
3. **Question-shaped H2s**, each answering its question in the FIRST sentence, built from the real sub-queries the data contains (not invented SEO headings).
4. Data tables using a scoped `.data-table` class appended to `site/assets/site.css` (append only — never edit existing rules).
5. **Methodology**: how it was captured, the exact window, and what it is NOT (one property, not market volume, not exhaustive, typos preserved).
6. **Cite this** block: a ready-to-paste citation line plus an explicit "free to cite with attribution" statement.
7. **Dataset download**: CSV + JSON links with a one-line description of the columns.
8. Internal links to the pages that already answer the informational clusters — confirm each target file EXISTS in the worktree before linking it.

## Cluster definitions that carry the story

Reuse these exact definitions so numbers stay comparable across reports:

- **concentration** — top-query / top-5 / top-20 share of clicks AND of impressions; the two diverge (the long tail is real and mostly unconverted).
- **city intent** — any row matching a place pattern. This is the business: it carries the large majority of clicks at a far higher CTR than everything else.
- **definitional cluster** — question-shaped rows. Expect a near-zero CTR: people ask, nobody clicks, which makes it an answer-engine play rather than a traffic play.
- **modality impressions** — impressions per modality family regardless of clicks. Large impressions with no clicks = a topic the site appears for and does not win.
- **city demand vs delivery** — per-place impressions beside clicks; the interesting ones are impression-rich and click-poor (demand exists, coverage does not).
- **language markers**, **near me**, **branded** — the smallest buckets and often the most actionable.

## Honesty and brand gates

- Never describe one property's impressions as market-wide demand. Say "one property's Search Console data" on the page, in the brain page, and in any pitch.
- Publish typos and non-English queries verbatim — that is what makes it a dataset rather than marketing copy.
- No fabricated reviews, quotes, usernames, or trajectory claims (rule 7). No medical/therapeutic/outcome claims. Professional bodywork framing, never sexualised. No personal name or identity anywhere near the page (rule 1).
- Declaring dataset terms (license + attribution) is a real commitment: use standard permissive citation terms and flag the choice to Max rather than silently setting them.

## Wiring and gates

- Page path pattern `site/research/<slug>.html` -> `/research/<slug>`; the repo already proves `site/sessions.html` coexists with `site/sessions/*.html`, so a child path needs no index file.
- Wire: sitemap (check whether `site-tools/gen-sitemap.py` generates it or it is hand-maintained), a `site/llms.txt` line, and one appended card on the `research.html` hub — append only, never reword or remove existing cards.
- JSON-LD: `Dataset` (with `distribution` pointing at the CSV and JSON, `temporalCoverage`, `variableMeasured`) + `Article`/`WebPage` + `BreadcrumbList`. No `FAQPage`, no `aggregateRating`/`Review` (rule 7), and do not add a second `Organization`/`WebSite` block (rule 9h).
- Gates, all six, before any push: `validate-site.py`, `check-analytics-wiring.py`, `check-jsonld.py site`, `check-card-pricing.py`, `check-html-structure.py`, `check-links.py`.
- Build in a clean worktree off `origin/main` and let the orchestrator commit and push (rules 2 and 3, plus the DEPLOY FACTS worktree recipe).

## Pitfalls

- **Take the window from the chart axis, not the range control.** The GSC UI can render a wider axis than the selected preset; record the real first/last date and the day count, and never label a wider window as "28 days".
- **Do not quote a total the CSV cannot reproduce.** If the copy says 1,317 impressions, the shipped CSV must sum to 1,317.
- The non-English and typo rows are the most quotable part of the asset — keep them in the published dataset.
- A page that publishes numbers invites scrutiny: keep the methodology section strong enough that a sceptical reader cannot call the dataset marketing.

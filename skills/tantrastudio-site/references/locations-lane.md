# The /locations lane (Tantra Studio marketing site)

Repo `tantraStudio`, static site built into `site/`. Deploys via the `Publish Marketing Site`
workflow on push to `main`.

## Ownership map

- `site-tools/gen-locations.py` owns `site/locations.html` (the index) and
  `site/locations/<slug>.html` (city pages), all rendered from `lib/studio-data.ts`.
- `site/data/locations.json` is GENERATED — it is the registry, and `gen-sitemap.py` reads it.
- `site-tools/locations-copy.json` is the editorial deck: a `cities.<slug>` block per place plus
  a `hub` block for the index. A live city with no block aborts the run naming it (exit 2).
- Guards (`PRICE_RE`, `DATE_RE`, `PREMISES_RE`, `PHONE_RE`, leaked-city scan) run on the
  rendered page and the run writes NOTHING when one fires. Never "fix" a guard failure by
  editing the HTML it protects; fix the deck or the derivation.

## Run order is load-bearing

`gen-locations.py` -> `gen-locales.py` -> `gen-pricing.py` (only if price data changed) ->
`gen-courses.py` -> `gen-sitemap.py --write`.

- `gen-locales.py` gives every untranslated route a switcher, so it must run AFTER
  gen-locations for the new pages to get one (their fallback target is the locale home).
- `gen-courses.py` is the LAST page writer and resets a locale page's Courses dropdown to the
  English deck. Skipping it leaves ~56 pages drifting and looks like a translation bug.
- gen-courses does not own the locations pages (they carry no Courses dropdown).

## New route checklist

1. Route into `gen-sitemap.py`'s CORE, or derive it from a registry (as the location pages do).
2. Every page that renders the site footer must link `/locations`:
   `python3 site-tools/check-footer-locations.py` gates it, because that column is copy-pasted
   per page and into generators' shells.
3. Baseline for `sd-check`: `python3 .github/scripts/sd-check.py --config
   .github/scripts/sd-gate.toml --update-baseline --route <route>`. The coverage manifest IS
   `site/sitemap.xml`.
4. Any new footer/nav string needs a key in every `site-tools/locales/<lang>.json` (de/es/fr/ru)
   or the locale check reports MISSING.
5. Sweep: `bash docs/gsc/run-site-gates.sh` (20 gates, all must be green before a PR).

## Permanence rule for the index

The index renders when NO place is live, so its leaked-city scan runs over the rendered regions
only — the site footer is boilerplate and names the home city. Token guards still run on the
whole page with the footer-year allowance. The same footer exemption applies to city pages.

## Jams

The index never lists jam cities or dates: it sends the reader to the agent ("Ask the agent
where the next ones are"), which is how the studio actually answers. `/jams` owns what a jam is
and which cities have had one; `gen-jams.py` owns those pages.

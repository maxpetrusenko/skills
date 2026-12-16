# Search Console API access (tantrastudio.app + maxpetrusenko.com)

A real second-opinion source beats guessing from a screenshot. Use it before
diagnosing any impressions/clicks change.

## The credential

Service account `gsc-inspection@max-seo-inspection.iam.gserviceaccount.com`,
project `max-seo-inspection`. The JSON lives in Doppler as
`GSC_SERVICE_ACCOUNT_JSON` under project `api_keys`, config `dev`.

```bash
export GSC_SERVICE_ACCOUNT_JSON="$(doppler secrets get GSC_SERVICE_ACCOUNT_JSON --plain)"
```

**The `doppler` CLI resolves project/config per DIRECTORY, not globally.** The
scope table is `~/.doppler/.doppler.yaml`; `~/.doppler/.doppler.yaml` binds
`/Users/maxpetrusenko/Desktop/Projects/tantraStudio` and `/private/tmp` to
`api_keys/dev` and nothing else. From `$HOME` or any other directory the CLI
fails with `You must specify a project` and `--only-names` prints a table that
looks harmless. cd into the repo first, or pass `--project api_keys --config dev`
explicitly. A silent empty result here reads exactly like "no credential exists".

It is a **domain property** (`sc-domain:tantrastudio.app`, `sc-domain:maxpetrusenko.com`),
so query `sc-domain:` — the URL-prefix identifiers (`https://tantrastudio.app/`)
return 403 even with a valid key.

Needs `pyjwt` + `cryptography` (both present on system python3). The value is
never printed.

## The script

`docs/gsc/gsc.py` in the tantraStudio repo:

```bash
python3 docs/gsc/gsc.py sites                    # what the SA can see + permission level
python3 docs/gsc/gsc.py pull --start 2026-08-01 --end 2026-09-14
python3 docs/gsc/gsc.py inspect --urls https://tantrastudio.app/blog/yoni-healing
python3 docs/gsc/gsc.py inspect --top 15         # top pages by impressions from the last pull
```

`pull` writes `daily_/page_/query_/page_query_<start>_<end>.json` into
`docs/gsc/data/`. All the on-page copy rules from the search-demand asset lane
apply to anything built from these files.

## Run URL Inspection BEFORE diagnosing any impression drop

This is the whole point of the tool. An impressions collapse has two completely
different causes and they need opposite fixes:

- **not indexed / canonical hijacked / blocked** -> technical repair;
- **indexed and ranking lower** -> quality and consolidation work.

One `inspect` call separates them. Measured on tantrastudio.app: eleven pages
went to **zero** impressions between August and September (yoni-healing 146->0,
koh-phangan 66->0, goa 38->0, dubai 23->0) and every one returned
`PASS / Submitted and indexed`, `INDEXING_ALLOWED`, `robots: ALLOWED`,
`fetch: SUCCESSFUL`, and `googleCanonical == userCanonical`. Nothing was broken.
The site had been indexed and then ranked down. Without the inspect step the
obvious (and wrong) move is to go hunting for a technical fault that is not there.

Read `coverageState` literally: `Not found (404)` is the one state that means a
live defect. `/blog/tantra-practices-goa` returned 404 while still earning clicks
in the API's page report, which is how a dead URL hiding inside a page report
shows up.

## Average position is impression-weighted, and it moves for two reasons

The API's `position` per row is a weighted mean over the row's impressions. A
site-wide average can fall because pages slid OR because new low-ranking queries
entered the mix. Separate them: compare the SAME query across two periods (`pq_aug`
vs `pq_sep` keyed by `(page, query)`), not the site totals. On tantrastudio.app the
head term genuinely slid (pos 2.9 -> 5.1) while a whole batch of new queries arrived
at position 88-95, so the headline average overstated the drop.

## Trap: `page_*` also matches `page_query_*`

Globbing `page_*.json` in `docs/gsc/data/` picks up the page-x-query export too, and
the same URL then appears once per query — which reads as duplicate rows or as a page
repeated in a top-N list. Filter with `f.startswith("page_") and not f.startswith("page_query_")`,
and dedupe by `urlsplit(url).path`.

## Quota

`searchAnalytics` 25,000 rows/request; URL Inspection 2,000/day, 600/min per site.
A full multi-dimension pull of a site this size is seconds.

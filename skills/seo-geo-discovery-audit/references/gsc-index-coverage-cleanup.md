# Reducing a Search Console "Not indexed" population

Answers "the screenshot says Indexed N / Not indexed M — get that number down." The deliverable is
classified URLs, fixes applied only to real defects, intentional exclusions left alone, and the
lessons folded back into the safety playbook. Do not treat the bucket as a defect list.

## Step 0 — the bucket lists cannot be enumerated by API

`urlInspection.index.inspect` inspects ONE url; no endpoint returns "the 13 404s" or "the 11
discovered". So build the CANDIDATE SPACE and inspect each member: every sitemap `<loc>`, inlink
targets from the served pages, the repo's redirect manifest, any retired-URL function files, and any
non-200 seen in a crawl log. Say how many candidates you inspected.

The UI's numbers are a DATED ARTIFACT — carry the capture timestamp, note they came from a UI
export, and record the inspection quota the sweep consumed.

Sweep: `~/.hermes/scripts/gsc_coverage_sweep.py --site sc-domain:<domain> --workers 8 --out <f>.jsonl`.
The property string must be EXACT (`sc-domain:<domain>` for a domain property, `https://<domain>/`
for a URL-prefix property) — confirm it against `GET /webmasters/v3/sites` before trusting a result
set, because a wrong form returns zero rows rather than an error.

Env trap on this machine: prefix API and CLI calls with
`env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY SSL_CERT_FILE=/etc/ssl/cert.pem` or the local proxy
intercepts the TLS handshake and every call fails identically.

## Step 1 — `coverageState` is not deterministic for UNFETCHED urls

Measured: 8 of 26 unfetched URLs flipped between "Discovered - currently not indexed" and "Unknown"
within minutes with no site change at all. Consequences: re-inspect before acting on a single URL;
treat only FETCHED states as stable ("Crawled - currently not indexed", "Submitted and indexed",
"Excluded by noindex tag"); and read a Discovered/Unknown row on a URL that is in the sitemap, 200
and self-canonical as a LINKING priority (give it inlinks), never as an HTML defect.

## Step 2 — classify each URL into exactly one of a fixed vocabulary

`FIX` (deterministic technical) / `LINK` (indexing support) / `MERGE-CANONICALIZE` / `REDIRECT` /
`NOINDEX-INTENTIONALLY` / `KEEP-404` / `NO-CHANGE` (intentional exclusion).

- **A correct plan contains NO-CHANGE rows.** A plan where every row is a fix is measuring the plan,
  not the site. Confirm each exclusion by probe (status + canonical + sitemap membership + the commit
  that set it) before listing it as intentional.
- **410 lands in the UI's "Not found (404)" bucket, and a live 200 can too.** Probe the status before
  restoring anything: a 410 is a DECISION about retired content and restoring it reverses someone's
  choice; a live 200 reported as 404 is a stale record, which needs a recrawl request rather than a
  code change.
- **Never redirect an unrelated 404 to the homepage.** A 301 is correct only to a TRUE replacement,
  and the replacement does not exist until you fetched it: `curl -sIL -o /dev/null -w '%{http_code}'`
  on the exact target. An agent-supplied target 404s often enough that the rule is unverified until
  that returns 200.
- **Intent cannibalisation is not duplication.** Several URLs chasing one query is fixed with internal
  links/anchors or an explicit canonical on the weaker page — not a merge or a deletion — unless the
  pages are genuinely one intent.
- **Templated near-duplicates are measured, not eyeballed**: shared-sentence ratio over body text
  (strip script/nav/footer, sentences >60 chars, intersection over the smaller set). >0.4 between two
  pages of a family is template reuse and is what drives "Crawled - currently not indexed"; <=0.2 is
  distinct writing.
- **Never reduce the baseline by deleting indexed URLs, and never make a finding vanish by weakening
  a gate.** The gate is what makes the next cleanup cheap.

## Step 3 — batch by risk; one PR per batch; one writer per file

- Batch 1 deterministic technical: wrong canonical, wrong robots/noindex, sitemap mistakes, broken
  internal links, redirect cycles, true-replacement 301s.
- Batch 2 indexing support: internal links, breadcrumbs, sitemap inclusion, orphan-page fixes.
- Batch 3 content architecture: merges, consolidation, repositioning.
- **Batch 3 is usually a DECISION LIST, not code.** Merging, canonicalising or deleting a live page is
  the owner's call — hand it over as rows with a recommendation and the evidence.
- Split a fan-out so **no two agents edit the same file**, and have ONE central reviewer merge the
  reports. Require that reviewer to resolve each conflict by naming the probe that decided it, so a
  conflict cannot be settled by preference.
- Two items in a batch can look mechanical and still be owner decisions: a **sitewide nav relabel**
  and **visible anchor copy**. Retargeting a link is a fix; rewriting the words is a copy decision
  with a sitewide blast radius. Hold the copy changes and say why.
- Do not silently drop a planned item either: when a row would have redesigned a working tool (a
  generator that derives its own dates, a gate that is already green), name it as skipped with the
  reason rather than shipping a change nobody asked for.
- **Rebase onto `origin/main` before pushing each batch, then RE-RUN the whole gate chain.** Sibling
  lanes merge concurrently, so a branch built hours ago is behind by default; and a rebase rewrites
  commit dates — exactly what git-date-derived generated files consume, so a sitemap generator that
  stamps `<lastmod>` from `git log` fails its own `--check` after the rebase though it passed before it.
- **`gh pr checks --watch` exits 1 with "no checks reported" when the PR's runs are still queued** behind
  other lanes' jobs — a false red, not a failing check. Read the queue and watch the run id instead
  (`gh run list --branch <b> --json name,status,conclusion,databaseId`, then `gh run watch <id>`), and
  write the PR body to a file for `--body-file` rather than inlining a heredoc.

## Step 3b — the deterministic Batch-1 fix shapes, so they are recognised on sight

- **A non-HTML asset that Google crawled as a PAGE (a research CSV/JSON, a PDF, a feed) is de-indexed
  with an EXACT-PATH `X-Robots-Tag: noindex` in the host's headers file** (`site/_headers` on
  Cloudflare Pages, `_headers`/`netlify.toml` elsewhere) — **never with a `robots.txt` `Disallow`**: a
  blocked URL is never fetched, so its header is never read and the entry stays. Keep the human
  research page indexable and drop the machine file's indexability; the file must still download.
- **An error page must not state a canonical.** `/404.html` is served for every unknown URL, so a
  canonical on it claims all of them are that page — and if the canonical points at a URL the host
  redirects, it is a loop. Remove it rather than pointing it somewhere plausible.
- **A route served by a function or edge handler can answer BOTH `/x` and `/x/`.** Normalise the
  trailing slash with a 308 so the route has one canonical shape, and never list the losing form in
  the sitemap — a sitemap entry that redirects is itself a finding (§11's sweep).
- **Anything already green and working is not a batch-1 item.** If the planned fix would redesign a
  generator that already validates clean, the correct output is a skipped row with the reason.

## Step 3c — the Batch-2 link shapes, and the trap that undoes the batch

- **One woven CONTEXTUAL link per page beats a links block.** Patch a sentence where the topic already
  surfaces on that page, so the anchor is the page's own words; bolting a "related reading" block onto
  every page of a family IS the template-reuse signature the cleanup exists to remove.
- **Do not insert the SAME new paragraph into several pages of one family.** Two city/service pages that
  gain an identical sentence now share boilerplate that the shared-sentence measurement counts against
  them; reuse each page's own prose and re-measure the ratio AFTER the batch, not only before.
- **Promote a hub card by reordering, and keep the anchor text distinct.** Two cards aimed at different
  URLs but rendered with the same words compete on the same anchor — name each destination's own intent.
- **Point a link at the page that owns the intent, and label it for what it IS.** A course page is not a
  session page: an anchor reading "book a session" aimed at the course mislabels the destination, and the
  anchor is what both the crawler and the reader index.
- **In a generated locale tree, DELINK the EN pages instead of translating them.** Filter the card list per
  language (regex over the catalog key, so a `/de/blog/...` twin is never matched by the `"/blog/..."`
  prefix test), keep the localized twin cards, drop the rest, remove the groups the filter emptied rather
  than leaving empty headings, and assert per hub: EN-card count 0, card count and div balance as expected
  (measured shape: 13 EN cards dropped per hub, 3 twins kept, 60 -> 47 cards).

## Step 4 — verify the fix in the LIVE response, and cache-bust first

Before concluding a deploy did not apply a header or a redirect:

```bash
curl -sSI -H 'Cache-Control: no-cache' "https://<host>/<path>?v=$(date +%s)" | grep -iE '^(HTTP|x-robots-tag|cf-cache-status|location)'
```

Measured: an exact-path `X-Robots-Tag: noindex` added to `site/_headers` for two research data files
was live for the JSON and appeared "missing" for the CSV — the CSV was an edge-cached object from
BEFORE the change (`cache-control: public, max-age=14400`). A `MISS` plus the new header is proof the
rule is deployed; the un-busted request proves nothing. Report the artefact and its window instead of
purging or redeploying.

- **Probe the URL that ANSWERS 200, not the form you edited.** A host that rewrites `.html` to the
  extensionless path (Cloudflare Pages: `308 /blog/x.html -> /blog/x`) returns only a redirect body to a
  plain `curl` of the `.html` form — so every link just shipped reads as MISSING and a working deploy
  looks broken. Use `curl -sSL` against the canonical/sitemap form and grep the post-redirect body, then
  prefer the 200 form as the target in any page you touch.

- **Attribute live state to YOUR commit.** Sibling lanes push to `main` concurrently, so read the run
  for your own headSha (`gh run list --json name,status,conclusion,headSha --jq '.[] |
  select(.headSha|startswith("<sha>"))'`) rather than whichever run is newest, and re-fetch
  `origin/main` before claiming production serves your tree.
- **Sweep the unchanged neighbours too.** "Nothing else broke" is part of the proof: the changed URLs'
  status + target + header + served canonical, and a handful of untouched routes at 200.

## Step 5 — the monitor closes the loop, and GSC never gates a deploy

Write a DATED baseline BEFORE the deploy: the bucket counts as reported, the per-URL states, and the
probe timestamp. Then compare at 3 / 7 / 14 / 28 days against a window of the SAME length — an
absolute count is not comparable to itself over different windows, and the bucket total can stay flat
while its composition moves (a URL newly indexed beside a URL newly excluded). Compare each URL to its
OWN previous state.

Recrawl levers stay what `references/recrawl-submission-channels.md` says: a fresh sitemap plus a
human click, because the URL Inspection API is read-only. Request a recrawl only for URLs whose live
state now CONTRADICTS the stored record.

## What each artefact can and cannot prove

| artefact | proves | does not prove |
| --- | --- | --- |
| URL Inspection row | Google's verdict at a timestamp | a current crawl of an unfetched URL; the bucket list |
| live `curl` | what the edge serves now | what the crawler accepted |
| repo file | authorial intent at a commit | what is deployed |
| GSC UI counts | a bucket total at a capture time | why any URL is in it |

## Report shape

batch -> what shipped (commit + verified URLs) -> decisions still needed by the owner -> intentional
exclusions confirmed -> follow-up comparison dates.

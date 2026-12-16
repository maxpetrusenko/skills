# Diagnosing an organic-search decline (GSC triage)

Use when someone hands you a Search Console graph that is trending down, with or without a
causal guess attached ("we removed a 301?"). The screenshot is not the evidence; the export
behind it is. Work the steps in order and the answer is almost always settled by step 2 or 3.

## Reply shape

The guess gets answered first, explicitly, with the evidence that settles it. Then the real
driver. Then what you CLEARED, named so it is not chased. Then the fix order, highest value
first. Anything else reads as an essay that never said no.

## Step 0 — get the data before the story

The export is query-level only. Typical shape: a tab-separated file with **no header row** whose
columns are `query`, `clicks`, `impressions`, plus a `stats.json` carrying the same window and
the cluster breakdowns a previous pass computed.

```bash
F=data-raw/gsc-queries-<start>_<end>.tsv
wc -l "$F"                              # row count, to reconcile against the export footer
awk -F'\t' '{c+=$2} END{print c}' "$F"  # clicks total
```

Re-derive every headline total from the TSV before quoting it. Then state the export's real
limit in the reply: **no Pages dimension and no average position**, so the artifact supports
COVERAGE verdicts ("N impressions exist for this intent and no live URL states it verbatim")
and never RANKING verdicts ("page X is at position Y"). Claiming a ranking verdict from this
export is the single most common way to be confidently wrong about a decline.

## Step 1 — click concentration

If one cluster carries most of the clicks, the site's trend IS that cluster, and the mechanism
is not site-wide. Measured on a graph that read like a whole-site collapse:

| slice | value |
|---|---|
| one city cluster | 136 / 167 clicks = **81.4%** |
| the single head query | 62 / 167 = **37.1%** |
| top 5 queries | **70.1%** |
| queries with 0 clicks | 178 / 212, holding **47.5%** of all impressions |

Two conclusions follow immediately: the decline is one page, one city, a couple of queries; and
47.5% of the impressions convert at zero, which is an answer/copy problem, not a decline.

A single-cluster site that rises and then decays is the **new-domain pattern** — first real
indexation gives a burst, Google re-evaluates, the trial position does not hold. It is not a
site break. Prove it by proving the site was unchanged across the window:

```bash
git log --since=<d1> --until=<d2> --oneline -- site/ app/ src/
```

An empty log across the drop means there is no on-site mechanism to blame. Say that rather than
inventing one.

## Step 2 — what did the removed redirects actually point at?

```bash
git show <removal-commit> -- next.config.ts      # or site/_redirects
```

List every deleted rule as `source -> destination`. Then ask the only question that matters:
did any of them point at the property whose traffic fell?

Redirects that were internal to *another* property cannot have moved equity into your site, so
they cannot explain its drop — state it in one line and move on. Typical internal set:

```
/tantra-massage-ubud       -> /spirituality            internal
/blog/spiritual-practices* -> /spirituality            internal
/couples-tantra            -> /couples-tantra-massage  internal
/tech/presence-atelier     -> /tech/spirituality-mindfold  internal
```

Then verify the INBOUND direction. A host-canonicalisation rule is usually the only 301 that
actually points into your site, and it is the one worth re-testing:

```bash
curl -sS -o /dev/null -w '%{http_code} -> %{redirect_url}\n' https://<old-host>.pages.dev/<deep/path>
# expect: 301 -> https://<canonical-host>/<deep/path>, then 200
```

## Step 3 — timing

Put the removal date and the decline's start date side by side. If the decline is already
visible before the removal, the removal cannot be the cause, and no mechanism argument is
needed. Do this before writing a paragraph about equity.

## Step 4 — the ranked URL's live status (the step people skip)

The ranker is often a DIFFERENT property than the one whose traffic fell. curl the old URL and
read status codes AND `X-Robots-Tag`:

```bash
curl -sSI https://<old-host>/<old-slug> | head -12
```

A page that still holds a top-3 position while answering `410` with
`x-robots-tag: noindex, nofollow` is the finding. That is the one state that pays the brand cost
publicly and collects nothing: a 410 passes no equity where a 1:1 301 would, so the position is
spent and nothing arrives in its place. Never report "we removed the redirect" as the whole
answer while a 410 is holding the SERP slot.

Confirm it is still ranking, because a curl status plus a Search Console number does not prove
the SERP. Brave, via the local key script:

```bash
export BRAVE_API_KEY=$(~/.hermes/scripts/brave-key)
q=$(python3 -c 'import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))' "$QUERY")
curl -sS -H "X-Subscription-Token: $BRAVE_API_KEY" \
  "https://api.search.brave.com/res/v1/web/search?q=$q&count=10" \
  | python3 -c 'import json,sys;[print(i,r["url"]) for i,r in enumerate(json.load(sys.stdin).get("web",{}).get("results",[]),1)]'
```

Brave has no `site:` support in this stack — a `site:` query returns zero results even for an
indexed domain, which is not evidence of de-indexing. Use plain queries and look for the host in
the top 10. DDG's html endpoint and Google are hard-blocked from Max's IP; do not burn turns on
them.

## Step 5 — reconcile and sweep the discovery surface

Run `scripts/sitemap-live-reconcile.sh` (this skill). It reports staleness first, because that is
the trap that manufactures fake findings:

- A **clean `git status` does NOT mean the checkout is current.** A tree sat 192 commits behind
  `origin/main`, which made `site/sitemap.xml` look like it had lost 31 live URLs when
  `origin/main` and live were byte-identical at 137. Always read the file from
  `git show origin/main:<path>`, and check `git log --oneline HEAD..origin/main | wc -l` before
  reporting any file-content defect.
- Page-creation dates come from `git log origin/main --diff-filter=A -- <path>`. Against the
  working tree that returns nothing for a page that obviously exists, which reads as
  "never created" and sends you at the wrong cause.
- Sweep every live sitemap URL for non-200. One expected non-200 is `/blog` answering **308**
  (the trailing-slash rule) — do not "fix" it.
- **GSC's "N not indexed" is usually lag, not a collapse.** The Pages report lags 3-7 days and
  describes a URL count the site has since outgrown: `80 indexed + 4 not indexed` read against a
  sitemap that had grown ~109 -> 137 in the same period. Size the sitemap as it was during the
  window before diagnosing de-indexing.

## Step 6 — flag the second-order risk

Count the URLs chasing one city/intent before calling a cluster healthy. A batch of new
area x modality pages landing in one commit, on top of `-reddit`, city-hub, localized and session
pages already live, all competing for the one page GSC itself flags as down 97% impressions, is
cannibalisation: Google picks one, and the clicks migrate without the site gaining. Make the
canonical explicit, or say plainly that you expect the migration.

## What to CLEAR explicitly

Naming what you ruled out is half the answer, because it stops the next session re-chasing it:

- the removed redirects (internal to another property; no path into this site)
- the one inbound 301 (re-tested, still 301 -> 200)
- the sitemap (every URL 200, live == `origin/main`)
- the deploy (run conclusions green; a red sibling browser job is not a deploy failure)
- the "not indexed" count (lag against a grown sitemap)

## Anti-patterns

- Quoting the export's totals without re-deriving them from the TSV.
- Reading a ranking verdict out of a query-level export.
- Reporting a file-content defect from a stale working tree.
- Answering "yes, the redirect did it" because a redirect was removed, without checking where it
  pointed or when.
- Handing back a site-wide fix list for a single-cluster problem.

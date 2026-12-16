# Location-cluster SEO audit (one property, one ask)

Use when Max asks whether to build a locations/cities page, or for "better ways to improve SEO" on a
property that already publishes city content. Read-only: GSC export + repo + curl. Deliverable: ranked
moves with the numbers quoted, a do-not-build list, one gating decision.

## 0. Where the evidence lives

- The GSC export is usually already in the repo: `docs/gsc/data/{daily,page,page_query,query}_<start>_<end>.json`,
  pulled by `docs/gsc/gsc.py` (`python3 docs/gsc/gsc.py pull`; import the module for an ad-hoc slice with
  dims `["page","query"]`). Rows are `{keys:[...], clicks, impressions, ctr, position}`. The QUERY export
  has no page dimension, so it supports coverage verdicts only; `page_query` is what assigns a query family
  to a URL.
- The site tree is plain HTML (`site/**/*.html`), so every probe below is grep + a 20-line python block. No
  build needed, and a read-only audit never needs a worktree.

## 1. Concentration and cluster split (always first)

```python
import json, re
rows = lambda n: json.load(open(n))["rows"]
q = rows("docs/gsc/data/query_<start>_<end>.json")
print("clicks", sum(r["clicks"] for r in q), "impr", sum(r["impressions"] for r in q))
PLACE = re.compile(r"\b(<city>|<island>|<other markets>|near me)\b", re.I)
loc = [r for r in q if PLACE.search(r["keys"][0])]
print("location intent", len(loc), "of", len(q), "clicks", sum(r["clicks"] for r in loc),
      "impr", sum(r["impressions"] for r in loc))
for r in sorted(loc, key=lambda r: -r["impressions"])[:18]:
    print(f'{r["keys"][0][:46]:46s} c={r["clicks"]:>3} i={r["impressions"]:>4} '
          f'ctr={r["ctr"]:.0%} pos={r["position"]:.1f}')
```

Read it as: click share per cluster, then per query clicks/impressions/CTR/position. A single cluster at
>60-75% of clicks means the whole site is that cluster's trend and the plan starts there. Then split the
remaining impressions into three buckets, because each has a different fix:

- **striking distance** — position 8-20, impressions real, CTR ~0: answer block + title/meta.
- **content gap** — position 45-70 with impressions, page exists: it does not answer the query.
- **page 2 dead zone** — position 15-25 on non-operating markets: do not chase until the home market is
  saturated.

## 2. Geo surface inventory (before proposing any new URL)

```
ls site/ | grep -iE "location|city|where|jams"        # an existing hub hides under a non-obvious name
ls <hub>/ *.html 2>/dev/null                          # hub + its city children
ls site/blog/*.html | sed 's#site/blog/##;s#\.html##' | grep -iE "<cities>"
ls site/<locale>/*<city>* | tr '\n' ' '               # localized siblings
```

Report the count per surface in the reply. A recommendation that adds a hub without listing these is
guessing, and the list is usually what turns "build a locations page" into "repair the one you have".

## 3. Is the existing hub alive? three probes

```
grep -o "<loc>[^<]*<hub>[^<]*</loc>" site/sitemap.xml
```

```python
import re, glob, collections
targets = ["/<hub>", "/<hub>/<city>", "/blog/<city-service>"]
c = collections.Counter()
for p in glob.glob("site/**/*.html", recursive=True):
    hrefs = set(re.findall(r'href="(/[^"#?]*)"', open(p, encoding="utf-8").read()))
    for t in targets:
        if t in hrefs and p != "site" + t + ".html":
            c[t] += 1
print(c)
```

```python
import json
rows = json.load(open("docs/gsc/data/page_<start>_<end>.json"))["rows"]
print([r for r in rows if "<hub>" in r["keys"][0]])
```

In every nav + in the sitemap + hundreds of inlinks + **zero page rows** = dead hub. The mechanism is
query mismatch (it answers "where do you hold events", the query is "<service> in <city>") plus its city
children carrying no dates, venue, geo or event schema. Inlink asymmetry is the second tell: hub children
at ~4 inlinks each while the blog posts they should feed sit at 6-29, and the posts link to the hub but
never to their own city child.

## 4. Locale cluster parity (the hole that hides)

```
for u in /blog/<en-target> /de/<slug> /es/<slug> /fr/<slug> /ru/<slug>; do
  echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' https://<host>$u)"
done
curl -s https://<host>/blog/<en-target> | grep -o '<link rel="alternate"[^>]*>'
```

Finding shape: the locale service pages return 200, the EN counterpart 404s, and the cluster's `en` +
`x-default` slots point at a blog post. Reciprocal alternates make it look intentional; it still means the
language that carries most of the traffic gets an essay while the other four get a commercial page. Fix =
build the EN page in the cluster, re-point `en`/`x-default` to it, keep the blog post's own canonical and
link the post into the service page. Then re-run the site's hreflang + link gates, because that cluster is
gated.

## 5. Clone test — consolidate or deepen

```python
# body text only: strip <script>/<style>/<nav>/<header>/<footer>, then tags; keep sentences >60 chars
# for every pair: ratio = len(A & B) / min(len(A), len(B))
# > 0.4 = template reuse (consolidate)   <= 0.2 = distinct writing (deepen)
```

Run it before writing any "these city pages are near-duplicates" finding, and also print word counts per
page — a 600-word page and a 1,900-word page in the same cluster are not the same problem.

## 6. Place-entity schema inventory

```python
# per page: every @type from every <script type="application/ld+json"> block
# comment-aware extraction (strip <!-- ... --> first); nested nodes may omit @context
```

Only `WebPage`/`FAQPage`/`BreadcrumbList` on a city or event page = nothing for a search engine to serve
as a place. Needs `Service`/`Event`/`Organization` + `areaServed`/`geo`; a pricing page that has the geo
but no `Offer` is the other half of the same gap. Do this before recommending layout or copy changes.

## 7. Decision table

| Evidence | Move |
| --- | --- |
| One city >60% of clicks, position 3-6 | Deepen that city's money path (service page, pricing, booking links); close the parity gap first if its EN page is missing |
| Region/island term with impressions at position 13-70 | Its own page or a widened scope — a city page structurally cannot rank for it |
| Impressions at position 11-20, CTR ~0% | Answer block + title/meta (cheapest work available) |
| Impressions at position 45-70, page exists | Content gap: rewrite to answer in the first 60 words |
| Hub with sitemap + inlinks + zero page rows | Repair (local proof, Event/Service schema, links from matching posts) or retire/fold it — never a second hub |
| City pages at single-digit impressions | Stop adding; consolidate into one honest region guide |
| Local-service business with no map/GBP/NAP on money pages | Off-site local signals outrank more copy |
| Locale siblings localized but the money path in one language only | Localize the money path, not the blog |

## 8. Reply shape

Numbers quoted from the export, ranked by impact × effort, a short do-not-do list (second hub, city ×
service grids, translating city posts), and ONE gating question at the end — "start with A+B, or A alone?"
A generic SEO checklist here reads as refusal to do the work.

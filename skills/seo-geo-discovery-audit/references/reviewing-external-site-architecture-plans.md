# Reviewing an external site-architecture plan

Companion to §12. Use when Max pastes another AI's prescribed information architecture for one of his
properties and asks for a review ("review plan", "verify by websearch").

## 1. Query ownership is the first measurement, not the last

GSC page+query is the only instrument that says which URL a query family belongs to. A SERP snapshot
shows a neighbourhood; it does not show whether YOUR page is in it, at what position, or how many
clicks it takes.

```bash
cd <site repo>                                   # Doppler scope is per-directory, so cd first
export GSC_SERVICE_ACCOUNT_JSON="$(doppler secrets get GSC_SERVICE_ACCOUNT_JSON --plain)"
python3 docs/gsc/gsc.py pull                     # daily / page / query / page+query JSON exports
python3 docs/gsc/gsc.py inspect --top 15         # URL Inspection on the top pages by impressions
```

Ad-hoc slice without writing repo files:

```python
import sys, collections
sys.path.insert(0, "docs/gsc")
import gsc
tok = gsc.access_token(gsc.creds())
rows = gsc.search_analytics(tok, "sc-domain:<property>", "<start>", "<end>", ["page", "query"])
# impressions/clicks per page; then every row whose page OR query contains the head term
```

Output to produce: total clicks/impressions for the window, impressions+clicks per page, clicks per
query, and the URL list for the ONE query family the plan wants to restructure. That last list is what
decides whether the plan is a cleanup or a gamble.

## 2. Ownership-map shape (the shape is durable; re-measure the numbers)

At last measurement on the tantra property, over 90 days:

| Query family | Owning URL | Role it should keep |
|---|---|---|
| head city+service term, plus its `tantric` / non-English variants | `/` (position ~4.2, ~65% of all site clicks) | brand + practice + THE money page |
| same family, informational phrasing | the city guide article | how-to-choose |
| same family, stray | FAQ, sessions hub, one session detail, referral | strip city targeting — these are not landing pages |
| localized | `/fr/<slug>` already live | extend before adding a new city |
| definitional, impressions with ~0 clicks | `what is ...` / modality articles | the real headroom |
| other cities | city guides + jam/event pages | see §3 |

Six URLs appearing for one family is a real finding — the fix is giving each URL ONE job and removing
city targeting from the ones that are not landing pages, not adding a seventh URL.

## 3. Do-not-build list

- A `/<city>/<modality>/` commercial page while `/` already ranks ~4.2 for the exact head term.
  Adjacent to a winner it is cannibalisation risk with no upside; the cheap win is one prominent
  internal link from the hero with anchor text matching the head term.
- A `locations/` grid for markets with no practitioner and no measured demand.
- Several near-identical city+modality URLs for the same city.
- Any city page whose copy survives find-and-replace of the city name — that is the test, and it is
the doorway/scaled-content test Google states itself.
- Moving a head term off the URL that owns it to "let a dedicated page own the money keyword".

## 4. Extend these instead (enumerate before designing)

Fetch the LIVE sitemap (a local `site/sitemap.xml` lags) and list the non-article routes. On this
property that inventory revealed city/event pages, a coverage page listing every city the network
serves, city rates inside the pricing page, an area calendar, a localized city page, and ~70 city
guides — none of which appeared in the external plan. A new city asset that cannot name a local
practitioner, a local rate and a local event reads as a funnel page, because it is one.

## 5. Schema contract when the plan proposes a type swap

- A `LocalBusiness` subtype (e.g. `ProfessionalService`) with NO `address` on a site whose service
  area is described as global is the weakest markup on the page. Google's Organization guide:
  "address … is a required property if you are using the LocalBusiness type or one of its subtypes",
  and "we recommend using the most specific schema.org subtype of Organization that matches your
  organization". Its Organization-markup blog post: "If your site is only an online business, we
  recommend using the OnlineBusiness subtype of Organization."
- The honest shape is usually a two-lane graph: a top-level `Organization` whose `areaServed` is a
  LIST of real cities (not `{"@type":"Country","name":"Global"}`), place-based types only where a
  place genuinely exists, and per-actor entities that respect any anonymity invariant (`ProfilePage`
  whose `mainEntity` is an `Organization`, never a named `Person`).
- A `Place.address` given as a plain string needs a `PostalAddress` object.
- Any JSON-LD shape change is an ERROR-band finding in a baseline-diffing structured-data gate and
  fails the deploy — re-capture SCOPED (`--update-baseline --route <route>`), never whole-tree, or
  unrelated routes' `first_seen` churn and the diff stops being honest about what changed.

## 6. Reply shape

1. Verdict in one line (symptom right / cure wrong, or which half is right).
2. Measured ground truth with the numbers.
3. What the plan gets right — with the policy quotes it got right, verified rather than assumed.
4. What it gets wrong, riskiest first, each priced.
5. What it missed entirely.
6. Revised priority list (entity truth -> schema truth -> leave the winner alone + internal link ->
   consolidate the overlapping cluster -> city assets only where real -> the zero-click headroom).
7. The one gating decision, stated as a question with both branches.

Write it to a file (Desktop), give the path, and do NOT touch the site unless he says ship.

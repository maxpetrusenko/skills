# JSON-LD / structured-data CI gate (parse validity + the semantic/truth contract)

Two gates, in order of severity. Gate one is syntax; gate two is the class GSC
actually grades and can penalize. Do not ship one without the other.

## Gate one — parse validity (the "Unparsable structured data" bug class)

Google Search Console email: "New Unparsable structured data issues detected for
SITE — Parsing error: Missing '}' or object member name". Root cause observed on
tantrastudio.app: a **trailing comma after the last property** in a WebSite JSON-LD
block (`"url": "...",` followed by `}`). Invalid JSON makes Google's parser drop the
WHOLE block — rich results (sitelinks, reviews, FAQ, breadcrumbs) silently die. The
GSC email names the error but NOT the URL; you must find the page(s) yourself
(homepage can be clean while 5 other pages are broken).

```bash
python3 /Users/maxpetrusenko/Desktop/Projects/manager/scripts/check-jsonld.py <site-dir>
```

Canonical scanner: `manager/scripts/check-jsonld.py`. Deterministic probe — extract
`<script type="application/ld+json">` blocks, `json.loads` each, exit 1 on any parse
error. Hardened:

- Accepts explicit `.html` FILE paths as well as directories (a mis-wired CI step
  passing a file path used to silently scan nothing and pass).
- **Exits 1 when zero html files are found** — a wrong path can never silently
  green-light the pipeline.

Fix + deploy: fix the JSON (syntax only, never content) → re-scan the whole tree →
run the repo's own validator (`site-tools/validate-site.py` for tantraStudio) → commit
ONLY the fixed HTML files → push → verify the LIVE domain after the edge cache settles
→ tell the owner the manual Google step (Search Console → the issue → "Validate fix",
or URL Inspection → Request Indexing). Re-crawl takes days; snippets lag.

CI wiring — a pre-deploy step that fails on non-zero:

```yaml
- name: Validate JSON-LD
  run: python3 site-tools/check-jsonld.py site   # or scripts/check-jsonld.py .
```

- **tantraStudio** → `.github/workflows/publish-site.yml` (before Doppler/deploy),
  script at `site-tools/check-jsonld.py`, run on `site`.
- **maxpetrusenko.com** (covers maxpetrusenko.com AND atelier.maxpetrusenko.com — the
  `atelier/` folder is in that repo) → `.github/workflows/cloudflare-pages-fallback-deploy.yml`,
  script at `scripts/check-jsonld.py`, run on `.`. **That workflow is
  `workflow_dispatch`-only — this copy does NOT run on push.**
- Both repos also run a byte-identical `.github/scripts/web-seo-check.py` via their own
  `seo-indexing-gate.yml`; its JSON-LD check parses blocks and warns on duplicate
  `FAQPage`. Verified sha256: `web-seo-check.py` = `0fd654e6…`, `check-jsonld.py` =
  `26dd11c2…`. **No drift guard exists** — if you edit one copy, edit both, or add a
  sha256 drift-check job in the same change.

## Gate two — the semantic + truthfulness contract

Parse validity says nothing about any of these. Measured on live production HTML
(112 files, 146 blocks on tantrastudio.app; 58 of 76 routes on maxpetrusenko.com):
missing required properties, duplicate entity types, off-host/relative URLs, multiple
`AggregateRating` for one entity, marked-up content that is not visible, placeholder
values, unreachable images.

Three bands, because a schema gate that cries wolf gets disabled:

- `error` — fails the job: parse failure; missing REQUIRED property for a supported
  type; relative or off-canonical-host URL in the graph; placeholder/fabricated value;
  second `AggregateRating` for one entity; `datePublished` > `dateModified`.
- `warn` — reported, never blocks: missing RECOMMENDED property; duplicate (but
  consistent) type blocks; self-serving review markup; stale `dateModified`.
- `info` — retired features, reported only: `FAQPage`, `HowTo`, Course carousel, `Quiz`
  (the type Google's retired Practice Problem feature actually used — see the policy-key
  rule below), sitelinks-searchbox `potentialAction`.

### Check catalog

1. **Extraction (runs before every other check)** — strip HTML comments (`<!--` … `-->`,
   non-greedy, multi-line) from the document, THEN collect `<script
   type="application/ld+json">` blocks. A regex that skips this step matches script tags
   that sit inside a comment, because the comment markers are outside the tag, so a scaffold
   left in the page (reviewer name "First name + last initial", body "Replace with the
   actual review text.", date `2026-MM-DD`) reads as live markup — and `json.loads`
   succeeding proves nothing, since a consumer never parses it. Verified on tantrastudio.app
   `/reviews` and `/trust`: commented out in the repo and live, where the comment-aware
   validator found 2 blocks and 0 placeholder findings while a hand-rolled regex audit
   reported live fake-review markup and a manual-action risk. Keep a fixture pair: a page
   whose only JSON-LD is commented out extracts 0 blocks; the same page uncommented extracts
   them.
2. **Plumbing** — every block parses; payload is object/array of objects; no HTML
   entity or `<!-- -->` noise inside the payload; **`@context` present at graph root**.
   Never check `@context` per node: nested nodes legitimately omit it, and a per-node
   check produced 467 phantom "missing @context" hits across 112 files. A page fails
   only if NO node in it carries `@context`.
2. **Graph integrity** — unique `@id` per page; every `@id` reference resolves inside
   the page or to an absolute URL on the canonical host; no conflicting duplicate
   types — identity is `@id` when present, else the `(type, name, url)` triple, and a
   nested node that is a strict property-subset of a standalone one is ordinary
   `publisher`/`provider` nesting, not a finding (a naive duplicate count produced 66
   phantom `Organization` doubles across 112 files, all publisher stubs); fix real
   duplicates with `@id` referencing, never by deleting the nested node; one
   `AggregateRating` per entity; one `FAQPage` per page; absolute HTTPS URLs
   only in `url`/`@id`/`item`/`image`/`logo`/`sameAs`. Host-bind **identity properties
   only** — `url`, non-fragment `@id`, `item`, `mainEntityOfPage` must be on the property's
   **canonical host** (`www.maxpetrusenko.com`, the apex 301s; `tantrastudio.app`) — and
   exempt `sameAs`, whose whole purpose is pointing off-host. For `image`/`logo` require
   absolute HTTPS plus same-host or an entry in a declared per-repo allowlist (CDNs are
   legitimate). Host-binding every URL-bearing property is how a gate dies: that one rule
   produced 59 of 60 error-band findings on one site and roughly 850 of 865 on another,
   almost all of them legitimate CDN or social URLs. A fragment `@id` (`#website`) must not
   also be subject to the absolute-URL rule, or the two rules become mutually unsatisfiable.
   Mixed www/apex in schema is the sibling of GSC "Alternate page with proper canonical
   tag". For tantrastudio.app also enforce the zero-trace invariant: the string
   `maxpetrusenko` must not appear in any block.
3. **Type contract** (required = `error`, recommended = `warn`).

| Type | Required | Recommended |
|------|----------|-------------|
| `Article` / `BlogPosting` | `headline`, `image`, `datePublished`, `author.name` | `dateModified`, `publisher`, `mainEntityOfPage`, `description` |
| `BreadcrumbList` / `ListItem` | `itemListElement[]`, `position`, `name` (+`item` on all but last) | contiguous positions from 1 |
| `Organization` | `name`, `url` | `logo` (crawlable RASTER, ≥112×112), `sameAs`, `contactPoint`, `address` |
| `Person` | `name` | `url`, `image`, `jobTitle`, `sameAs`, `worksFor` |
| `WebSite` | `name`, `url` | `inLanguage`, `publisher` |
| `WebPage` / `AboutPage` / `CollectionPage` | `name`, `url` | `description`, `isPartOf`, `inLanguage` |
| `ProfilePage` | `mainEntity` | — |
| `Service` / `ProfessionalService` | `name` | `provider`, `serviceType`, `areaServed`, `audience`, `offers` |
| `Offer` / `OfferCatalog` | `price`+`priceCurrency` (or `priceSpecification`), `itemOffered` | `availability`, `url`, `priceValidUntil` |
| `Review` | `itemReviewed`, `reviewRating.ratingValue`, `author.name` | `reviewBody`, `datePublished` |
| `AggregateRating` | `ratingValue`, `ratingCount`\|`reviewCount` | `bestRating`, `worstRating`; consistency with marked-up reviews |
| `FAQPage` / `Question` / `Answer` | `mainEntity[]`, `name`, `acceptedAnswer.text` | `info` band (feature retired) |
| `LocalBusiness` | `name`, `address`, `url`\|`telephone` | `geo`, `openingHoursSpecification` |
| `Place` / `PostalAddress` | `address` (`addressLocality`, `addressCountry`) | `addressRegion`, `streetAddress` |
| `ContactPoint` | `contactType`, `telephone`\|`email` | `areaServed`, `availableLanguage` |
| `ImageObject` | `url`\|`contentUrl` | `width`, `height` |
| `Course` / `CourseInstance` | `name`, `description`, `provider` / `courseMode` | `info` band (carousel retired) |
| `Event` | `name`, `startDate`, `location` | `endDate`, `offers`, `image` |
| `VideoObject` | `name`, `thumbnailUrl`, `uploadDate` | `description`, `duration` |
| `ItemList` | `itemListElement[]` | `numberOfItems` matching length |

4. **Content truth (the band that prevents manual actions).** Placeholder scan over
   every string value: `TODO`, `TBD`, `PLACEHOLDER`, `lorem`, `Replace with`,
   `First name`, `Your Name`, `YYYY-MM-DD`, `20XX-MM-DD`, `2026-MM-DD`, `example.com`,
   `localhost`, `XXX`. Visible-content match (**`warn`, never `error`**): every marked-up
   FAQ Q/A, review body/author, service name and price should appear in the page's visible
   text (Google: don't mark up content that is not visible to readers). Strip tags before
   normalizing and compare by token overlap with a threshold, not exact substring — text
   split across elements, `"150"` vs `$150/hr`, and client-rendered copy all produce false
   positives, and the check cannot see CSS-hidden content, which is the violation Google
   actually cares about. Report it as an approximation of the guideline. Rating
   consistency:
   `ratingValue` within `worstRating`..`bestRating`; counts are positive integers and
   ≥ the number of marked-up reviews. Self-serving review flag (`warn`):
   `Review`/`AggregateRating` whose `itemReviewed` is the page's own business entity —
   ineligible for review snippets, and the usual answer to "why don't my stars show".
   Image reachability (live mode): plain unauthenticated GET returns 2xx, the path is not
   disallowed in the host's `robots.txt`, and `Organization.logo` is not SVG. Proxied paths
   such as `/_next/image?...` are crawlable — an earlier "ban proxied image URLs" rule was
   wrong; status code plus robots are what actually matter (parse robots.txt, never just
   assume it). Dates: ISO 8601, no placeholder, `datePublished` ≤
   `dateModified`, nothing in the future beyond a day.
5. **Regression baseline** — normalized JSON-LD per route (sorted keys, build-time
   fields nulled) committed as fixtures; the job fails on a diff unless a reviewed
   `--update-baseline` run. This is the only check that catches a template refactor
   silently dropping a type or changing a price, because both the before and after
   states are individually valid.
6. **Live mode** — same contract against production URLs: serial, ~0.3 s delay, 503
   retry, `--max` cap, background job for a 1,000+ URL sitemap (Cloudflare rate-limits
   parallel crawls). Always curl the deployed URL for a finding before reporting it —
   source-tree scans under-report what is live — but fetch it through the same
   comment-aware extraction, because the reverse error is reporting a commented-out
   template as a live violation. **Check that live mode exists before describing it:** the
   dir-mode validator can ship with `--delay`, `--max` and a `--url` flag that parses
   arguments and never fetches, so any plan sentence claiming the live-band rules are
   exercised is false until something actually does the HTTP GET.

### 2026 policy (shapes the bands, do not re-litigate)

- **FAQ rich results retired for ALL sites 2026-05-07.** GSC's FAQ report + Rich
  Results Test support removed June 2026; Search Console API support ends August 2026.
  FAQPage stays valid and is still ingested; Google's line is "unused structured data
  doesn't cause problems for Search". So: `info` band, never a blocker, never build
  alerting on FAQ appearance data, never argue for FAQ schema as a rich-result play.
- Retired 2025-06-12: Course Info carousel, Claim Review, Estimated Salary, Learning
  Video, Special Announcement, Vehicle Listing — **six, not seven. Book Actions was in
  that batch and was REINSTATED**: Google removed the deprecation banner because a Search
  feature still consumes the markup, and `Book` is absent from the September 2025 Search
  Console removal list that names the other six. Treat `Book` as an active type, so its
  required properties are `error`-band like any other type's. Earlier: `HowTo` (2023-09),
  sitelinks searchbox (`SearchAction` / `WebSite.potentialAction`; announced 2024-10-21,
  removed globally 2024-11-21, leftover markup explicitly harmless), and `Dataset`
  (markup consumed by Dataset Search only, never Google Search — `info`, never a finding).
  The six left GSC reporting on 2025-09-09 (announced 09-08); API support ran through
  2025-12; BigQuery appearance fields returned NULL from 2025-10-01. Course's single-result
  card is still live even though the carousel died.
- No "AI schema" exists. Google's 2026 generative-AI guidance: structured data is not
  required for AI Overviews/AI Mode, and there is no special markup to add.
- Google's quality guidelines (CSD policies) are what a gate can defend: don't mark up
  invisible content, don't mark up fake reviews, images must be crawlable, required
  properties must be complete, the main type must reflect the page's main content.

### Programmatic GSC verification hook

`POST https://searchconsole.googleapis.com/v1/urlInspection/index:inspect` with
`{"inspectionUrl", "siteUrl"}` (siteUrl = `https://www.example.com/` for a URL-prefix
property or `sc-domain:example.com`). Response carries `richResultsResult` with detected
items and issues — the only supported programmatic substitute for the Rich Results Test,
which has no public API (`validator.schema.org` has no documented API either). Needs
OAuth scope `webmasters` / `webmasters.readonly` and a service account added to the
property; quota is 2,000/day **and 600/minute** PER SITE (plus 10,000,000/day and
15,000/minute per project) — never quote 600/day, that is the per-minute figure; only the
INDEXED version of a URL can be
inspected, not a pre-deploy URL. Design any such step to be inert (skipped, not failed)
when the credential is absent.

### Policy keys must be real schema.org types (the failure that hides itself)

A policy table keyed on a Google FEATURE name can never fire, and passes silently while
the markup it was meant to catch goes unmatched. Verified against the canonical
vocabulary (`https://schema.org/version/latest/schemaorg-current-https.jsonld`, V30.0,
975 `rdfs:Class` types) and schema.org HTTP: `EstimatedSalary`, `PracticeProblem`,
`LearningVideo` and `VehicleListing` all return 404 and are absent from the vocabulary.
The real markup behind those features:

| Feature | Policy key that actually matches |
|---------|----------------------------------|
| Estimated salary | `MonetaryAmountDistribution`, `Occupation` |
| Practice problem | `Quiz` + `hasPart`/`Question` (Google's own doc title is "Practice Problem (Quiz)") |
| Learning video | `VideoObject` + `learningResourceType` / `educationalAlignment` / `teaches` / `assesses` |
| Vehicle listing | `Vehicle` / `Car` |

Two consequences. Policy entries need a predicate (`types` + `all_props` + `any_props`),
not a bare type list. And predicates need a precedence rule, because the learning-video
predicate contains `VideoObject`, which is also an active type with its own required
properties: an entry with property constraints wins over a type-only entry.

Verification that costs seconds:

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://schema.org/<Type>   # 404 = not a type
curl -s https://schema.org/version/latest/schemaorg-current-https.jsonld | python3 -c \
  'import json,sys; g=json.load(sys.stdin)["@graph"]; print(len({n["@id"].split(":")[-1] for n in g if n.get("@type")=="rdfs:Class"}))'
```

### Policy as data — and the data needs its own tests

Retirement dates, type lists and quotas drift fast; a "final" deprecation list went stale
inside five months. Keep them in a versioned policy file rather than in code, and pick a
format the gate can read with the standard library (`tomllib`, stdlib ≥3.11) so the
stdlib-only, no-install property survives — that is why this lane uses TOML and not YAML.
Every entry carries `source_url` + `last_verified` and a state from `active | reinstated |
retired_from_reporting | feature_removed | out_of_scope | quota`. Append-only: supersede
an entry, never delete it, and give reinstatement a first-class state so a type coming
back is a one-line data edit.

Two jobs ride along, both non-blocking: a weekly staleness check that fails when any
`last_verified` exceeds ~90 days (a forcing function — it does not scrape Google, so it
cannot become its own outage), and a URL-liveness check that HEADs every `source_url`,
because a `last_verified` pointing at a 404 reads as checked and is worse than no
citation.

The trap this creates: once policy is data, THE DATA is load-bearing. Make the policy file
a fixture target — every type key resolves against a pinned vocabulary snapshot, every
entry's own predicate is proven to fire against a synthetic node and to stay silent when
the constrained property is absent, and every date-bearing entry carries a citation. That
test is what catches a dead entry; nothing else will.

### Verifying someone else's policy claim

When a review — human or model — asserts a policy fact, re-verify it against the source
before applying it, and leave the citation in the file so the next reader can check it. A
review pass in this lane asserted that the per-project URL Inspection quota was
unverifiable; it is stated verbatim in Google's limits page, and applying the unverified
"correction" would have replaced a sourced number with a guess. An unverified change to a
policy fact is the same defect as an unverified finding on a page.

### Artifact fidelity — assert it, never assume it

A gate that reads the wrong artifact reports green on pages it never measured — but measure
before you wire, and do not trust a number you did not just produce. The first measurement
in this lane (62 HTML files carrying JSON-LD under `static/`, **61 more** under
`functions/**/*prerender-fallback.html` not in `static/`, 113 `.rsc.func` payloads of which
61 embed the same JSON-LD escaped, conclusion "a `--dir .vercel/output/static` gate misses
roughly half the routes") came from a **stale build output left in the tree** and did not
reproduce. A clean build of the same site at the commit being gated gave 203
`static/**/*.html` files (131 route keys) and 131 `functions/**/*prerender-fallback.html`
files (129 keys) with **zero fallback-only keys** — `static/` missed nothing. Measure from a
clean build at the gated commit, twice, and compare the surfaces instead of assuming which
one is complete:

- Read `static/**/*.html` **plus** `functions/**/*prerender-fallback.html`, excluding
  `*.rsc*`, `_not-found*` and `404.html` from coverage (still validate them if present).
  Keep both regardless of which is a subset, because a template bump can change that.
- Route-key derivation: strip `static/`; strip `functions/` plus the trailing `.func`; map
  `X.prerender-fallback.html` → `/X`; map `index.html` → `/`; drop `.html`; decode URI
  escapes; dedupe by route key with the static surface winning. Static can re-emit
  duplicate keys (`<route>.html` plus `<route>/index.html`) — 69 duplicates on that build —
  and every undeduped key doubles the regression diff with false entries.
- A **dynamic route is in neither surface** (`functions/index.func` exists,
  `static/index.html` does not). Schema on a server-rendered route is invisible to dir mode:
  verify it at source level (generator contract test) and carry it in the coverage manifest
  as an acknowledged per-run warning, so the diff does not flap.
- Compare surfaces in CI (`--surface-parity` over sampled routes) and fail on a block-count
  or `@type`-multiset divergence; key the result to the pinned adapter version, because the
  output layout is internal API and a major bump can move it.
- Assert coverage in BOTH directions: a baseline route with no extracted blocks is an
  error, never a pass, and a manifest route with no baseline entry is an error. Without
  the second direction a page added in the same PR bypasses the coverage assertion and the
  baseline diff at once.

### Exit codes and the invocation are part of the contract

Bands are declared per mode. An `error` in dir mode fails the pre-deploy job; an `error` in
live mode fails the live job, which is itself non-blocking for the deploy — write it
`E(live)` so nobody wires a live-only rule into a deploy-blocking step.

| Exit | Meaning |
|------|---------|
| 0 | no error-band findings (warns may exist and are reported) |
| 1 | at least one error-band finding |
| 2 | the gate itself broke (unreadable policy, missing vocab snapshot, bad args, unsupported Python) |

`--strict` promotes warns to exit 1; `--report-only` never exits 1 on findings but still
exits 2 on internal failure. Any non-zero exit fails a GitHub step, so a warn band that
leaks a non-zero exit blocks every deploy — never wrap a gate step in `|| true` and never
special-case exit 2. First CI run on an existing site is `--report-only`; burn the
pre-existing debt down, then promote one band at a time.

Put the invocation in a hashed config file (`sd-gate.toml`: mode, surface, policy,
baseline, coverage manifest, `report_only`, per-rule band overrides) instead of in
workflow YAML. Two repos can otherwise run an identical validator at two different
strictness levels and no hash check notices. Band promotion then becomes a reviewable diff
in a file the drift job covers.

### Baseline shape: digest as error, copy as warn

A full normalized JSON snapshot per route across ~58 emitters produces diffs nobody reads,
and the first copy tweak that generates a 400-line diff ends with someone adding
`--update-baseline` to CI. Split it: a **shape digest** (types present, entity `@id`s,
required-property presence, price and rating values) fails the job; a **content snapshot**
(descriptions, headlines, review text) only warns. Null volatile fields through an
allowlist file rather than hardcoding two names, and declare array-order semantics per
property — `itemListElement` order is meaningful, `sameAs` order is not. Version the
report JSON (`report_schema_version`) from the first release, because the alerting
consumer parses it and a silent format change breaks the monitor.

## Pushing to a repo with unrelated dirty WIP

maxpetrusenko.com's working tree had a feature branch + dirty files that blocked
`git checkout main`. Do NOT touch the WIP:

```bash
git fetch origin main          # local main may be STALE — fetch first
git worktree add /tmp/<name> origin/main   # NOTE: detached HEAD!
cp <file> /tmp/<name>/<path>
cd /tmp/<name> && git add <file> && git commit -m "..."
git push origin HEAD:main      # NOT "git push origin main" (no local branch ref → confusing rejection)
cd <repo> && git worktree remove /tmp/<name> --force
```

Detached-HEAD gotcha: `git push origin main` fails with a non-fast-forward hint that
looks like a remote conflict; it's just that the worktree has no local `main` branch.
`git push origin HEAD:main` is the fix. If a feature branch also picked up a copy of the
commit, it's identical content — harmless when it merges.

## Audit checklist (any site)

- Every `*.html` parses every ld+json block (gate one OK).
- Gate two runs over the *built output* (or the live URL), not just source, and starts
  at `warn` for pre-existing debt, `error` for the classes that are never acceptable.
- Extraction is comment-aware, with the commented/uncommented fixture pair passing.
- The gate asserts its surface exists and reports a non-zero route count; a
  `[ -d <build-output> ] || echo skipped` guard is green forever on a site whose artifact
  is never built (a gitignored output plus no adapter script in package.json means the
  workflow has never run a check).
- Surfaces measured from a clean build at the gated commit, twice — no count taken from a
  stale output left in the tree.
- No post-build check in the pre-build verification script: before the build it reports
  zero routes checked and exits green.
- The deploy workflow has the check BEFORE the deploy step; a wrong path fails.
- Baseline fixtures committed; an unexplained diff fails the job.
- Live domain re-verified after deploy; Google revalidation is a manual step (Validate
  fix / Request Indexing).
- Any placeholder found live is treated as a production incident, not cosmetics — but only
  after comment-aware extraction confirms it is live. Reporting a commented-out template as
  live fabricates an incident and spends the owner's trust on nothing.
- One rule returning mostly legitimate findings across independent sites is a rule defect,
  not two site defects; fix the rule (with a fixture) before fixing any site.

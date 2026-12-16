---
name: seo-geo-discovery-audit
description: Use when auditing public web discovery surfaces for SEO/GEO.
version: 0.3.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [seo, geo, discovery-assets, llms, sitemap, robots, aeo, web-audit]
    related_skills: [agentic-tool-watch, public-web-property-ops, gstack-qa-only]
---

# SEO/GEO Discovery Audit

## Overview

Class-level umbrella for the recurring read-only audit of Max's public web properties' AI-search (GEO/AEO) discovery surface: `/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`, homepage metadata (title/description/canonical/OG/Twitter/JSON-LD), and the source files that generate them. The daily OpenSEO scan runs this loop; the class-level lessons live here so future sessions do not rediscover them.

## When to Use

- Daily OpenSEO project-value scan cron (run procedure lives in `agentic-tool-watch` `references/openseo-daily-project-value-scan.md`).
- Any audit of a multidomain Next.js/Vite/static site's discovery assets.
- Verifying whether a previously-recommended metadata fix landed.

## Operating Posture

- Read-only: HTTP GETs to public URLs, read-only repo inspection. Never mutate production repos, deploy, commit, push, or use browser cookies.
- Probe every public host of a multidomain app, not just the canonical one.
- Check for `DATAFORSEO_API_KEY` (env, Doppler `api_keys/dev`, mini) before claiming OpenSEO status; if absent, say `blocked-no-key` and run the free static audit.

## Core Class-Level Lessons

### 1. Host-blind discovery routes vs host-aware homepages (multidomain Next.js)

The most common class-3 variant on Max's portfolio: homepages self-canonicalize per host, but `robots.ts`/`sitemap.ts` are hardcoded to the product host. Probes: byte-identical robots/sitemap across hosts, `<loc>` entries rooted at one host, `Sitemap:` line pointing at the product host.

**Before recommending per-host route handlers or middleware rewrites, grep the repo for an existing host-aware canonical helper** — `getCanonicalUrl(path, host)`, `getCanonicalOrigin(host)`, `await headers()` usage in `page.tsx`/`layout.tsx`. Field-tested 2026-08-07 on social-poster: `src/lib/site-domains.ts` already had the helper and `page.tsx` already used it; only `robots.ts`/`sitemap.ts` used the hardcoded `getProductCanonicalUrl()` variant. The fix was a mechanical ~10-line swap, not an architectural change. Always name the fix type (mechanical vs architectural) — it changes the effort estimate and adoption likelihood.

**The host-aware fix is not done until every crawler-facing surface is enumerated, and there are usually TWO defects, not one.** Host resolution in `robots.ts`/`sitemap.ts` is the first. The second hides behind it: a multi-brand sitemap also emits BRAND-FIXED routes — pages that exist for one brand only — so a sibling host advertises a page it does not serve. Filter on the request host, not only on the route list. Measured on social-poster: the robots fix shipped, the post-deploy canary caught a cross-brand `<loc>` still in the sitemap, and the deploy ROLLED BACK — budget two deploy cycles for this class, and read the rollback as the canary working rather than as an obstacle to route around.

**A canary that crawls ONE host of a multi-brand deployment proves only that host.** That single-host scope is how cross-brand leakage ships in the first place. Extend the post-deploy crawl to every brand the deployment serves and assert per host: the `Sitemap:` line names that host's own sitemap, zero `<loc>` entries belong to a foreign host, and the brand's own fixed routes appear in its own sitemap.

**Verify the fix on the live hosts, not on the run's exit code** — re-read the run's conclusion AND re-probe each host's `robots.txt` + `sitemap.xml` live. A green workflow proves a job executed; only the probes prove each brand is isolated. When a repo has no PR-triggered CI at all, `gh pr checks` reports "no checks reported" — that is a missing gate, not a passing one, so add the PR trigger before claiming any PR is verified.

### 2. Zero-uptake cadence

When the same discovery-route fix is recommended twice and live state is unchanged weeks later (last commit touching the app predates both recommendations), shift from "report the finding" to "verify whether the fix landed, then escalate to daytime-ask." The fix is not landing via the cron loop alone. Field-tested: social-poster 07-01 → 08-07 (37 days), tantraStudio 06-15 → 06-28.

### 3. Probe discipline

- Always GET discovery paths with `curl -sL -A '<UA>' -w "code=%{http_code} size=%{size_download} ctype=%{content_type}\n"` — never HEAD alone on Vercel + Next.js App Router (HEAD 404s on middleware-served paths).
- Discriminate 404 buckets by size + `<title>`: chrome-stamp leak (2KB–50KB, production title) = class 3 fix; Vercel static 404 (2–10KB, own title) = safe; plain/small 404 = safe.
- **Never pipe a document into `python3 - <<'PY'` — the heredoc REPLACES stdin, so the pipe is silently dropped** and the parser reads nothing (an empty result that looks like "zero findings"). Write the fetched body, or a JSONL of it, to a file first and read it by path inside the heredoc, or pass the path as argv.
- Sitemap `<loc>` host distribution: `grep -oE '<loc>https?://[^/]+' <sitemap> | sed 's/<loc>//' | sort | uniq -c`.
- Compare live sitemap inventory to local source/`out/` before recommending code edits (deploy drift looks identical to stale metadata).
- Check `age:` / `cache-status:` headers for Netlify Durable stale-deploy (class 7) before any file-edit recommendation.
- **A `200` is not discoverable. Read the PAGE-level `<meta name="robots">` on every commercial/sales URL, not only `robots.txt`.** A host-level file can read perfectly while a single sales page carries a `noindex, nofollow` — status 200, live to a visitor, invisible to every crawler, and it stays that way for months because all the usual checks (robots.txt, discovery-file status codes, JSON-LD validity, sitemap 200) pass. `grep -o '<meta name="robots"[^>]*>'` on the fetched HTML, and grep the sitemap for the exact path (a `0` hit is the finding, not a formatting detail).
- **Before reporting a noindex as a defect, check whether it is a DECISION.** Run `git log origin/main --oneline -S'noindex' -- <page>` and `-p --follow` on the same path: a page-level noindex plus a dropped sitemap entry plus a removed `Course`/`Offer` block is the signature of a deliberate visibility choice, and the commit body usually says so ("a visibility choice, not a policy fix"). An un-indexed page is a finding to RAISE with its commit and its author's stated reason, never a bug to silently reverse — the owner may have de-indexed a page on purpose while still selling it, in which case the correct fix is the other discovery path (make the human channels hand out the direct URL), not re-crawling the page. Report status + page-level robots meta + sitemap membership + the commit that set it, as ONE verdict.
- **Two closed discovery paths on one offer is ONE finding.** A product page that no crawler may index, whose own human answer channels never send the link, converts at zero from both directions. Report the pair together and fix them in one pass — fixing only the page (or only the agent) leaves the offer equally unsellable while looking shipped.

### 4. Brand-new domain: zero index is EXPECTED until GSC verify — don't chase technical fixes

Freshly launched domains (e.g. tantrastudio.app born 2026-08-06, deployed 08-07) will show ZERO indexed pages across all probes — DDG `site:<domain>` returns "No results found", Brave plain-domain query returns only other brands' domains. When the discovery surface is already healthy (robots Allow, sitemap 200 with all `<loc>` on the right host, valid JSON-LD, llms.txt present) and index count is zero, the root cause is almost always the missing GSC workflow, not a technical defect:

- Check the project plan for an unchecked "GSC: add property, verify via DNS TXT" step before recommending site edits.
- Expected timelines (Max's own research, `docs/research-tantra-seo-indexing.md`): ~3–4 weeks passive; 2–5 days after GSC verify + sitemap submit + URL Inspection requests (≤10/day).
- **Once pages show "Discovered - currently not indexed" post-verify, the fastest crawl-priority accelerant is an equity bridge from an already-indexed related page — a CTA link, NOT a short-lived redirect.** Redirect-then-remove stops the equity flow (Google: keep redirects ≥12 months; short-lived = no full transfer) and non-1:1 redirects risk soft-404 → 0 equity. Field-tested 2026-08-13: tantrastudio.app got a hero CTA from maxpetrusenko.com/spirituality (ranks #2 "tantra massage ubud") instead of a 308; full research + sources in `references/redirect-equity-bridge-2026-08-13.md` (also mirrored under `tantrastudio-site` / `tantrastudio-project`). **Outcome, verified later: the bridge was CUT.** The CTA was deleted the day after it shipped, and the whole source section was then 410'd with `X-Robots-Tag: noindex, nofollow` — while `www.maxpetrusenko.com/tantra-massage-ubud` still ranked #2-#3 for both money queries. A ranked URL answering 410 is the worst available state: the brand cost is paid publicly and none of the equity is collected, because a 410 (unlike a 1:1 301) passes nothing. Reversibility was the entire reason Option B was chosen; deleting the link and then 410'ing the source page is Option C with extra steps. When a bridge like this is torn down, the teardown is itself a finding to raise — see §11.
- Index probes on this machine: DDG html endpoint via scrapling (`site:` queries return clean "No results found" without CAPTCHA); Brave API plain query (site: operator returns 0 even for indexed domains — use a plain domain query to see if the brand surfaces); Google SERP is hard-blocked from Max's IP. Bing via scrapling returns a JS shell (296B) — not useful for index checks.

### 5. llms.txt staleness is a real finding

When site copy changes (prices, page inventory, positioning), `llms.txt` goes stale silently — it is hand-maintained, not generated. Field-tested 2026-08-07: tantrastudio.app llms.txt still said "No prices listed" and missed the 4 new `sessions/*.html` pages after the site added prices and detail pages. Add "llms.txt copy matches current site" to the audit checklist, and after site content edits grep llms.txt for contradicted claims (e.g. `grep -i "no prices\|not available" llms.txt`).

Staleness has a second shape that needs its own check: the file describing the marketing ACTIVITY
instead of the product — advertising an article count (e.g. "92 SEO/GEO/AEO articles") on a site that
sells one tool — which is the framing an AI crawler then repeats back. Rewrite it to the product's own
coverage and page inventory. Field-checked 2026-09-17 on unfollow-x.com.

### 6. After the GSC gap is closed: deploy an indexing watchdog, don't poll

Once the domain is verified in GSC and sitemap submitted, stop manually re-probing for index appearance. Deploy a zero-token no-agent cron on the always-on mini that probes Brave + DDG for the domain and stays silent until pages appear, then pings the live phone channel (WhatsApp on the mini — check gateway.log, not the main-Mac Telegram assumption). Full script + cron recipe: `references/indexing-watchdog-mini-2026-08-07.md`.

### 7. Structured data: parse validity is gate one, the semantic/truthfulness contract is gate two

Google's "Unparsable structured data" emails mean a JSON syntax error (usually a
trailing comma) dropped a WHOLE schema block. The scanner
(`manager/scripts/check-jsonld.py`) catches that class before deploy — every static
site repo gets a pre-deploy step that fails on any invalid block or a zero-file scan
(misconfigured path must fail too). Do not stop there: parse validity does NOT cover
what GSC actually grades and penalizes. The live classes are semantic and truthful —
missing required properties for a supported type, relative or off-canonical-host URLs
in the graph, a second `AggregateRating` for one entity, marked-up content that is not
visible on the page, placeholder/fake review text, unreachable images, placeholder
dates. Validate against a three-band contract (`error` blocks, `warn` reports, `info`
for retired features) plus a committed per-route baseline that fails on unexplained
diffs.

Policy that must shape any structured-data work in 2026+: **FAQ rich results are
retired for all sites as of 2026-05-07** — the GSC FAQ report and Rich Results Test
support went in June 2026 and Search Console API support ends August 2026. So FAQPage
findings are `info` forever, never build alerting on FAQ appearance data, and never
motivate FAQ schema changes as a rich-result play (Google: unused structured data does
not cause Search problems). Same for the 2025-06-12 retirements (Course Info carousel, Claim Review, Estimated
Salary, Learning Video, Special Announcement, Vehicle Listing — six, and **Book Actions
is NOT one of them: Google pulled the deprecation banner because a Search feature still
consumes that markup, so `Book` is an ACTIVE type whose required properties are
`error`-band**) and `HowTo`. **Never key policy on a Google feature name.** Four of the
names in that batch — `EstimatedSalary`, `PracticeProblem`, `LearningVideo`,
`VehicleListing` — are not schema.org types at all (404, and absent from the canonical
vocabulary), so a matcher keyed on them can never fire and passes silently while the
markup it was meant to catch goes unmatched. Use the real types
(`MonetaryAmountDistribution`, `Quiz` + `hasPart`/`Question`, `VideoObject` + learning
properties, `Vehicle`/`Car`) and match with a predicate of type + properties, not a bare
type list. There is no "AI schema" — Google states structured data is
not required for AI Overviews/AI Mode.

**Reviews of the site's OWN business or product are not markable — declining is the correct answer.**
`Review`/`AggregateRating` markup for first-party testimonials is self-serving under Google's
review-snippet policy, so "the reviews page carries no review markup" is frequently CORRECT rather than a
missing opportunity — and an audit (especially a fanned-out one) will report it as an easy win. Say why and
decline it: the honest fix for those pages is prose that ranks, not markup that lies. Keep `AggregateRating`
for genuine third-party ratings of something the site does not itself sell.

Audit technique that costs you a false finding every time: **never check `@context` per
node.** Nested nodes legitimately omit it, so a per-node check flagged 467 phantom "no
context" nodes across 112 files. A page fails only when NO node in its graph carries
`@context`.

**Extract JSON-LD with comment-aware parsing, never a raw-text regex.** This is the
false-positive class that produces a fake incident: a regex over raw HTML matches script
tags that sit inside an HTML comment, because the comment markers are outside the tag —
so a scaffold someone left in the page, with placeholder values like a reviewer name of
"First name + last initial" and a body of "Replace with the actual review text.", reads as
live markup. It is not: search engines do not parse script tags inside comments, and
`json.loads` on the extracted text succeeding proves nothing about whether a consumer ever
sees it. Verified 2026-09-12 on tantrastudio.app `/reviews` and `/trust`: the block is
commented out in the repo and live, and the validator (comment-aware) extracted two blocks
with zero placeholder findings while a hand-rolled regex audit claimed live fake-review
markup and a manual-action risk. Strip `<!--` … `-->` (non-greedy, multi-line) before
extraction and keep a fixture pair: a page whose only JSON-LD is commented out must
extract zero blocks, and the same page uncommented must extract them. When a validator for
the format already exists, run it and let it arbitrate your audit; a hand-rolled scan is an
instrument too, and it fails in whichever direction its parser does not model the consumer
(comments, entity escaping, client-side injection).

**Repeat offenders, verified 2026-09-13.** Two independent workstream subagents both reported
the commented-out `aggregateRating` 4.9/14 and the `"Replace with the actual review text."`
placeholder on tantrastudio.app `/trust` and `/reviews` as LIVE breaches, while the served DOM
carried 3 and 2 JSON-LD blocks with neither string present. Put the comment-aware rule in the
subagent brief up front whenever you fan out a JSON-LD audit, and re-run the extraction
yourself before repeating any schema finding in a parent deliverable.

**Never report a finding from the source tree alone** — fetch the deployed URL for the same
marker first, and fetch it through the same comment-aware extraction, since source and prod
diverge constantly in both directions.

**Name the TARGET of every discovery finding — production, a branch deploy preview and a built
export are three different surfaces, and a claim plus its contradiction are usually both true.**
When a subagent reports "no BreadcrumbList anywhere / `Article` nowhere / the reviews page has no
schema" while your own check found those blocks present, re-measure BOTH before resolving it: the
typical answer is that the research measured the live production host and the parent measured the
release branch's preview, which is a live-vs-branch gap and a finding in its own right, not an
error by either side. Same instrument family as the stale-checkout trap: a measurement is only
comparable to another measurement of the SAME surface (same host, same build).

**Audit the DYNAMIC renderers for schema, not only the static pages.** A serverless function that
assembles its own `<head>` string bypasses the framework's metadata helper, so a site can carry
`BlogPosting` on all ~110 static posts while every page the function serves ships with zero
structured data — invisible to a `static/**/*.html` scan and to a sitemap-based checklist. Enumerate
the functions that return `Content-Type: text/html`, `grep` them for `application/ld+json`, and fix by
passing the graph into the shared shell (`pageShell({..., jsonLd})`) so the renderer keeps one head
path. Verify on the DEPLOYED function URL, since these are not part of the static build.

Rules that decide whether the gate is real rather than decorative.

**Assert the extraction surface exists, and measure it from a clean build at the commit
you are gating.** A `[ -d <build-output> ] || echo "skipped"` guard is green forever on a
site whose artifact is never built — verified on a repo whose generated output is
gitignored and whose package.json has no adapter script, so its SEO workflow had never run
a single check. Zero routes checked is an error or a loud report line, never a pass. Then
measure: counts taken from a stale build output left in the tree (a different branch's
artifact) do not reproduce and send you at the wrong directory. Compare surfaces before
choosing one instead of assuming which is complete — on one Next.js
`@cloudflare/next-on-pages` tree a clean build gave `static/**/*.html` 203 files (131
route keys) and `functions/**/*prerender-fallback.html` 131 files (129 keys) with **zero
fallback-only keys**, so `static/` alone missed nothing, while an earlier measurement from
a stale output claimed it missed half. The generalizable hazards are: `static/` can re-emit
duplicate route keys (`<route>.html` plus `<route>/index.html`), which doubles every
regression diff with false entries; `.rsc` payloads duplicate the same JSON-LD escaped, so
a grep-everything extractor double counts; and a dynamic route is in **neither** file
surface (`functions/index.func` exists, `static/index.html` does not), so a page carrying
schema is invisible to dir mode and must be verified at source level and carried in the
coverage manifest as an acknowledged per-run warning.

**Host-bind identity properties only.** `url`, non-fragment `@id`, `item` and
`mainEntityOfPage` must sit on the canonical host; `sameAs` is exempt from host-binding
because pointing off-host is its purpose; `image`/`logo` need absolute HTTPS plus same-host
or a declared per-repo allowlist. Getting this wrong is how a gate gets disabled: a rule
that fired on legitimate CDN images and social profiles produced 59 of 60 error-band
findings on one site and roughly 850 of 865 on another. When one rule returns mostly
legitimate findings across independent sites, the rule is wrong, not the sites. Corollary:
a fragment `@id` must not also be subject to the absolute-URL rule, or the two rules become
mutually unsatisfiable.

**Never put a post-build gate in the pre-build verification script.** Before the build
there is no surface, so it reports zero routes checked and exits green while validating
nothing; give it a post-build step, and keep only source-level contract tests in the
pre-build one.

**Write the exit-code contract down** (0 = no error-band findings, 1 = error band, 2 = the
gate itself broke) and keep the invocation in a hashed config file rather than in workflow
YAML, or two repos silently run the same validator at different strictness and no hash check
notices. Keep band promotion (report-only to error) out of the lane that does the burn-down:
it is an integration decision recorded in that config file, one class at a time.

### 8. robots.txt rules that create their own findings

- **Never `Disallow` a page you are trying to de-index.** A `Disallow` stops the crawler fetching the
  page, so it never reads the `noindex` and the URL stays listed. De-index with `noindex` (meta tag
  or `X-Robots-Tag`), remove the URL from the sitemap, and leave the page crawlable.
- **A rule added to the `*` group does not reach named crawler groups.** Each `User-agent: X` block is
  its own group and ignores the `*` rules, so re-emit the rule inside every named group (the
  AI-crawler blocks especially) or the restriction quietly applies to nobody that matters.
- **A broad `Disallow` on the build-output path blocks the assets the pages need.** One live
  `Disallow: /_next/` blocked 54 asset URLs the pages referenced — JS chunks, stylesheets, webfonts
  and the image-optimizer URLs behind `srcset`/`og:image`, including the homepage hero — while the
  endpoint itself returned 200. The crawler cannot fetch what the markup points at. Audit it: for
  every path referenced in `src`/`srcset`/`og:image`, confirm robots does not disallow it, and allow
  the asset prefixes explicitly (`/_next/image`, `/_next/static/`) while still disallowing the real
  private routes.
- **Keep exactly one robots file.** A stale `public/robots.txt` sitting next to a generated
  `app/robots.ts` is ignored, reads like the real thing, and becomes the file the next editor edits.
  Delete it and prove the served output is unchanged.
- **Delete `Disallow` lines for paths that no longer exist** (a removed top-level `/static/`): dead
  config that hides the real rules.
- Verify the generated file, not the source: reproduce the framework's serializer and diff it
  byte-for-byte against what the route serves. A repo file that already matches live is a different
  finding from a repo file that was never deployed — say which one you have.
- **Patterns are PREFIX matches unless anchored, so an `Allow` meant for one URL unblocks every
  sibling starting with it.** `Allow: /x/page` also matches `/x/page-template`, which silently
  drags a private page back into the crawl and still reports as "the handout is allowed". Anchor
  exact URLs with `$` (`Allow: /x/page$`), keep the directory rule as the catch-all, and after
  every edit assert both directions on a sibling that must stay blocked.
- **Allow BOTH url forms when the host rewrites `.html` to the extensionless url.** Cloudflare Pages
  answers `308 /x/page.html -> /x/page`, so an `Allow` on the `.html` form leaves the crawler blocked
  one hop later at the redirect target — the identical Search Console report, one hop on. Probe the
  redirect target's own robots status, never the link's alone, and allow each form explicitly
  (both anchored).
- **A publicly-linked path inside a `Disallow`ed directory IS the "Blocked by robots.txt" email.**
  Every crawl finds a link it may not follow and files a new reason, so the mail regenerates forever
  while a status-code check on `robots.txt` reads fine. Privacy decides the fix, and there are two
  coherent ones: a page holding no personal data that humans must keep reaching becomes crawlable +
  `noindex` (exact-URL `Allow`, keep the `noindex` meta), while an invite-only page keeps the
  `Disallow` and loses its PUBLIC links (into the gated app, or the email carries the url). Never
  answer it with the URL-removal tool — it is temporary and per-URL and does not stop rediscovery.
- **A 404 on the bare prefix does not make a `Disallow` rule obsolete** — a directory has no index
  while files inside it serve fine. Call a rule dead only when nothing links under the prefix AND no
  file answers there.
- **`rel="nofollow"` anchors are not followed**, so check the `rel` before naming a link as the
  discovery path that produced the report.
- **A freshness/structured-data gate is structurally blind to this whole class** — own it as a check,
  not as an audit: `/srv/seo-gate/bin/robots-link-consistency.py` on the builder (daily via
  `seo-robots-consistency.timer`, same Telegram channel as the gate) asserts per host that no sitemap
  URL is robots-blocked, none is non-200 or off-host, no indexable page followably links into a
  blocked path (including via a redirect target), no link 404s, and no rule is obsolete. It exits 1 on
  findings and dedupes its alert so a known red does not spam. Run it before AND after any robots or
  linking change.

### 9. A Search Console export is a demand signal, not a ranking report

The query table carries no average-position column and no Pages dimension, so a
query-level export supports COVERAGE verdicts ("N impressions exist for this intent
and no live URL states it verbatim") and never ranking verdicts. The high-value move
is the verbatim-coverage test: strip `<script>` plus nav/footer from every page, then
ask whether the exact query string appears in BODY copy — the shared header, footer
and card boilerplate match plenty of phrases and manufacture false COVERED verdicts.
Cluster shape then decides the work: impressions with an existing page but no
verbatim match is an on-page ANSWER BLOCK, impressions with no URL at all is a new
page, and a 1-5-impression straggler folds into the nearest page. Most "content gaps"
in a GSC export are answer gaps, not page gaps. Full procedure, decision table,
translation rules, the wiring checklist for each new route, and link-target vetting
for the dataset: `references/gsc-query-export-to-content-decisions.md`.

### 10. A third-party SEO/growth thread is a claim to evaluate, not a playbook to apply

When Max pastes an SEO/growth thread and asks whether it works for his properties, the
deliverable is a verdict on HIS sites. Read the source in full first, and establish whether a method
exists at all before evaluating it.

Getting the source text: when an X post's own text is just a `t.co` link,
the post is an **X Article** and the long-form body comes from
`bird read <numeric-status-id> --plain` — the tweet payload carries only the cover and
preview line, `bird thread` returns the conversation instead, and the `x.com/i/article/<id>`
form is rejected (`strconv.ParseInt ... invalid syntax`). Save the body to a file and hand
downstream subagents the PATH rather than a pasted copy. If bird exits with
`EPERM: process.cwd failed ... uv_cwd`, that is the launcher and not the tool: the `bird`
shim `cd`s into its repo under `~/Desktop`, so an unreadable Desktop tree kills node before
bird starts — run a second copy straight from `~/.agent-fleet/steipete-bird` with
`/opt/homebrew/bin/node dist/cli.js <args>` instead of concluding bird is unavailable.

Many of these posts are
results-flexes where the attached video is just a dashboard with an arrow drawn on it, and the
"how" is a funnel to a paid product.

Judge the headline metric against its companions. A high CTR at a mediocre average position is
not skill: it means the impressions are largely branded/navigational. Always reconstruct
`clicks / impressions`, compare CTR to the expected curve for the stated position, and restate
the absolute (a spectacular CTR on a small base is a small number of visits). The load-bearing
false claim in almost every one of these threads is that clicks above higher-ranked results push
you up the SERP — CTR is not a ranking factor, and Google has said so repeatedly.

Then apply the **stage test**: CTR/title tactics need an existing impression base and pages
already at positions ~3-7. On a freshly launched domain that step has an empty result set and
the tactic changes nothing — say so instead of producing a plan that cannot execute. Do the
checks that are worth doing regardless (title truncation via `scripts/title-length-audit.py`),
and keep every bracket TRUE and checkable: reject claims the property cannot back, and never
put a marketing bracket on a safety/consent page. Full procedure, the CTR-by-position
table, the branded-impression tell, and per-property-type fit:
`references/evaluating-third-party-seo-claims.md`.

### 12. An external ARCHITECTURE plan for one property is a set of claims to price, not a redesign to schedule

Sibling of §10 with a different artifact: another AI has browsed ONE property and prescribed a new
information architecture — reposition the homepage, add a `/<city>/<service>/` commercial page, build
a `locations/` grid, swap the schema type. The symptom it names is usually real; the cure usually
rests on an unverified premise about how the business operates, and its headline move usually touches
the one URL that already earns the traffic. Review it in this order.

- **Establish query ownership with GSC page+query before agreeing or refusing anything.** It is the
  only instrument that says which URL a query family belongs to; a SERP snapshot and the plan's own
  browsing cannot. `python3 docs/gsc/gsc.py pull` (or import the module for an ad-hoc 90-day slice
  with dims `["page","query"]`), then aggregate impressions/clicks per page and pull every row whose
  page OR query carries the head term. Measured shape on one property: the head query family = 290
  impressions / 67 clicks spread over SIX URLs while `/` alone held 176 imps / 53 clicks at position
  4.2 and carried ~65% of ALL site clicks — so "move the head terms off the homepage" was a gamble on
  a hypothesis, not a cleanup. **Quote the numbers back in the reply.**
- **Verify the plan's business-model premise against the site's own operational surfaces, not its
  framing.** "You are an online-only business with no local practice" was contradicted by four live
  pages: a jam/event hub stating the studio runs its own jams in four cities, a pricing page
  publishing city rates, a team page for the in-house local practice, and an about page that already
  carried the precise two-lane sentence (local sessions arranged directly; everything else introduced
  through the network). Locate the equivalent surfaces (events/jam/calendar, city rates, team or
  practitioner pages, an about/limits page) and read them BEFORE accepting a repositioning.
- **Price the riskiest recommendation in clicks.** Name the URL the plan moves, its impressions,
  clicks and average position, and what a slip costs at the measured CTR (position 4.2 -> ~10 on 176
  impressions at ~30% CTR costs more than the rest of the plan gains). A plan that never measured has
  no answer to that arithmetic.
- **A location strategy EXTENDS the live geo surfaces; it never starts from a clone grid.** Enumerate
  what already exists first (city/event pages, a coverage page, city rates in the pricing page, an
  area calendar, localized siblings like `/fr/<slug>`, city blog guides). A commercial city page for a
  market where the operator cannot name a local practitioner and GSC shows near-zero impressions is
  the pattern Google names as doorway abuse — "pages targeted at specific regions or cities that
  funnel users to one page" — plus scaled content abuse. The do-not-build list and the wiring targets:
  `references/reviewing-external-site-architecture-plans.md`.
- **List what the plan MISSED, not only what it got wrong.** These plans read ~4 pages plus the blog
  index; the operational surfaces above never appear in them, and that omission is itself a finding
  worth stating.
- **A review ask is not a ship ask.** The deliverable is per-claim verdicts (right / wrong / missed,
  each carrying its file:line or live URL as evidence), the risk in clicks, and a revised priority
  list — then stop and offer the ship. Close by naming the ONE decision that gates the rest instead of
  asking a list of questions, and write the review to its own file (Desktop) rather than editing pages.
- **Check live status codes before reporting a cross-brand or cross-host leak.** A third-party index
  can still return brand-adjacent URLs on another host long after the work landed; `curl -sS -o
  /dev/null -L -w '%{http_code}'` per route settles it (410 + the old host no longer resolving = index
  lag, not a live link).

Full protocol, the ownership-map shape, the schema contract and the worked example:
`references/reviewing-external-site-architecture-plans.md`.

Full contract, per-type required-property table, deprecation table, check catalog, and
the GSC verification hook: `references/jsonld-structured-data-ci-gate.md`.

### 11. Diagnosing an organic-search decline — the export answers it, and the removed redirect usually did NOT cause it

Trigger: a GSC screenshot with a falling line plus a causal guess attached ("we removed a 301?").
Treat the guess as a hypothesis to test, then name the real driver. Reply order: **the guess
answered first with the evidence that settles it, then the real driver, then what you CLEARED so
it is not chased, then the fix order** — a site-wide fix list on a single-cluster problem wastes
the next ship.

- **Compute CLICK CONCENTRATION before theorising.** If one cluster carries most of the clicks,
the site's trend IS that cluster and the mechanism is not site-wide. Measured shape behind a
graph that reads like a whole-site collapse: one city 136/167 clicks (81.4%), the single head
query 62 (37.1%), top 5 = 70.1%, and 178 of 212 queries at 0 clicks holding 47.5% of all
impressions. Pull the numbers out of the export, do not eyeball the line.
- **A single-cluster site that rises then decays is the new-domain pattern, not a break.** First
real indexation gives a burst, Google re-evaluates, the trial position does not hold. Prove it is
external by proving the site was UNCHANGED across the decline window —
`git log --since=<d1> --until=<d2> -- site/ app/ src/`. A static site with an empty log across
the drop has no on-site mechanism to blame; say that instead of inventing one.
- **Read what the removed redirects actually POINTED AT.** `git show <commit> -- next.config.ts`
(or the `_redirects` file) and list every deleted rule as `source -> destination`. Redirects that
were internal to *another* property (e.g. `/old-slug` -> `/section`, `/blog/x*` -> `/section`)
can never have moved equity into your site, so they cannot explain its drop. Say that plainly and
move on. Then verify the inbound direction: `curl -o /dev/null -w '%{http_code} %{redirect_url}'`
on a deep path of every host-based 301 rule and confirm it chains 301 -> 200.
- **Timing settles most of these before any mechanism argument.** If the decline is already
visible before the removal date, the removal cannot be the cause. Put both dates on the table
first.
- **CHECK THE OLD RANKED URL'S LIVE STATUS — the ranker is often a different property.** curl the
old URL and read its status codes AND `X-Robots-Tag`. A page that still holds a top-3 position
while answering `410` + `noindex` is the finding: it is the one state that pays the brand cost and
collects nothing. Never report "we removed the redirect" as the whole answer while a 410 is
holding the position, and never assume the new page is the ranker.
- **Check live rankings for the money query AND the old URL.** `export BRAVE_API_KEY=$(~/.hermes/scripts/brave-key)`
then `curl -H "X-Subscription-Token: $BRAVE_API_KEY" "https://api.search.brave.com/res/v1/web/search?q=<urlencoded>&count=10"`,
and parse `web.results[].url` in Python. Brave has no `site:` support here (a `site:` query returns
0 even for an indexed domain, which is NOT evidence of de-indexing) — use plain queries and look
for the host in the top 10. DDG's html endpoint and Google are hard-blocked from Max's IP.
- **A stale checkout fakes a defect — a clean `git status` does not mean current.** A working tree
sat **192 commits behind `origin/main`**, which made a sitemap look like it had lost 31 live URLs
when `origin/main` and live were byte-identical. Before reporting ANY file-content defect, run
`git log --oneline HEAD..origin/main | wc -l` and read the file from `git show origin/main:<path>`.
Page-creation dates come from `git log origin/main --diff-filter=A -- <path>` — against the working
tree that silently returns nothing for a page that obviously exists, which reads as "never created".
- **Sweep the live sitemap for non-200s AND reconcile it against `origin/main`:**
`scripts/sitemap-live-reconcile.sh` does both in one call. **A redirect on a URL the sitemap LISTS is a
finding, not a known-benign value.** A 308 is harmless to a visitor, but Google reports a sitemap entry
that redirects as `Page with redirect` and does not index the listed URL — measured on one property, 13
such findings (12 locale URLs 301-ing to their target, plus `/blog` 308-ing to `/blog/`). Fix the ENTRY:
list the URL that answers 200 and make the page's own canonical agree with it. A script's "expected
non-200" line is an instrument note about the RESPONSE, never a licence to leave the entry.
- **GSC's "N not indexed" is usually lag, not a collapse.** The Pages report lags 3-7 days and
describes a URL count the site has since outgrown — `80 indexed + 4 not indexed` read against a
sitemap that had just grown ~109 -> 137. Size the sitemap as it was during the window before
diagnosing de-indexing.
- **Flag cannibalisation as a second-order risk.** Count the URLs chasing one city/intent before
calling a cluster healthy: a batch of new area x modality pages created in one commit, on top of
`-reddit`, city-hub, localized and session pages already live, all against the one page GSC itself
flags as down 97% impressions. Google picks one; make the canonical explicit or expect the clicks
to migrate without the site gaining.

Full six-step run order, the evidence table, and what each artifact can and cannot prove:
`references/gsc-organic-decline-triage.md`.

### 13. "Can we have a locations page?" — audit the geo surfaces that ALREADY exist before agreeing

Trigger: Max asks for a locations/cities page, or for "better ways to improve SEO" on one property. The
deliverable is not a checklist: ranked moves in impact order, each carrying the numbers that justify it, a
do-not-build list, and ONE gating decision at the end. He picks the slice.

- **Concentration first.** Aggregate the GSC export by cluster before recommending anything site-wide
  (same instrument as §9/§11). One city carrying ~75% of clicks means the site IS that city's query set
  and the work is depth there — a locations hub cannot move a number a single cluster owns.
- **Inventory the geo surfaces that exist before proposing a URL**: event/jam hub + its city children,
  coverage or calendar pages, city rates already published in the pricing page, localized siblings
  (`/de/<slug>`), city blog guides. A hub usually already exists; the finding is that it is DEAD, not
  missing.
- **Prove the existing hub alive or dead with three probes.** Grep the hub URL in the sitemap, count
  inlinks site-wide, then look for the hub's own row in the GSC page export. A hub sitting in every nav,
  in the sitemap, behind ~180 inlinks, with ZERO page rows is dead, and the mechanism is query mismatch:
  it answers "where do you hold events" while the money query is "<service> in <city>", and its city
  children carry no dates, venue, geo or `Event`/`Service` schema. Say that instead of proposing a second
  hub — two thin hubs compete with each other.
- **Check every localized cluster for an EN parity hole — but identify what each alternate IS before calling it one.** Shape that ships and hides: `/de|es|fr|ru/<city-service>`
  all return 200 while the EN counterpart 404s and the cluster's `en` + `x-default` slots point at a
  different page type — so every other language gets a service page and English gets an essay on the page
  that already earns the most impressions. Verify with `curl -o /dev/null -w '%{http_code}'` per cluster URL plus the
  reciprocal `<link rel="alternate">` lines, never from anyone's recollection. **Then establish the page TYPE of every alternate before proposing a re-point**, because a
  cluster must hold EQUIVALENTS: if those locale URLs are translated ARTICLES (slug = the article's own
  translation, `<h1>` and canonical matching the EN article, `BlogPosting`/article markers in the file)
  then `en` + `x-default` pointing at that article is CORRECT — there is no hole, and re-pointing them at
  a new service page would create a genuine hreflang error, which search engines drop along with the
  whole cluster. The hole exists only when the alternates are a DIFFERENT page type from the slot
  holding the traffic; say which one you measured, with the file you read it from.
- **The remedy for a locale hub that card-links the EN pages is delinking, not translating.** A generated
  `/<lang>/blog` whose cards point at the English city pages hands every locale hub's equity to the EN URLs
  and contradicts the cluster's own alternates. Point each card at the localized twin and DROP the card where
  no twin exists; in a generator, filter the card list per language (regex over the catalog key, so a
  `/de/blog/...` twin is never matched by the `"/blog/..."` prefix test) and keep the section wrappers div-balanced.
  Measured on one property: 13 EN cards dropped per hub, 3 localized twins kept, 60 -> 47 cards, zero EN city
  links left per hub — and the groups emptied by the filter removed rather than left as empty headings.
- **Before calling city posts scaled content, measure the reuse.** Pairwise shared-sentence ratio over body
  text (strip script/nav/footer, sentences >60 chars, intersection over the smaller set): >0.4 between two
  city pages is template reuse, ≤0.2 is distinct writing. That verdict decides CONSOLIDATE vs DEEPEN and is
  the difference between a fair finding and an insulting one.
- **Dump the location pages' JSON-LD `@type`s.** A city or event page carrying only
  `WebPage`/`FAQPage`/`BreadcrumbList` has nothing for a search engine to serve as a PLACE: it needs
  `Service`/`Event`/`Organization` with `areaServed`/`geo`, and a pricing page needs `Offer` with the
  on-site ranges, before any layout change is worth doing.

Ordering rules that decide the ranking:

- Position 11-20 with ~0% CTR is the cheapest work on the board (title/meta + an answer block in the first
  60 words). Position 45-70 with real impressions is a CONTENT gap — the page exists and does not answer —
  never a metadata fix.
- The island/region term is usually a bigger hole than the city term and is missed structurally: a city
  page cannot rank for `<service> <island>`, that needs its own page or a widened scope.
- Off-site local signals (business profile, NAP, reviews, map embed) land more often than more copy for a
  local-service business and cost no crawl budget — they belong in the list, not in a later phase.
- Stop the city footprint growing once per-city impressions are single digit; a batch of near-duplicate
  city pages is the doorway/scaled-content shape Google names, and `llm-visibility-seo-pages` bans the
  build in its own words. **The remedy for place content that ALREADY ranks is neither more pages nor
  deletion — it is wiring what exists into a hierarchy.** Give each place article one link to the page
  that owns the commercial intent for that place and let that page link back; Google's own doorway
  definition is "substantially similar pages that are closer to search results than a clearly defined,
  browseable hierarchy", so the hierarchy is the structural defence and it costs one link per article.
  Where an article has no related-links block, adding one is an editorial decision to make consciously,
  not a link to jam in — leave it and say so.

Probe recipes and the evidence→move decision table: `references/location-cluster-seo-audit.md`.

### 14. "How is our ranking?" — pull the GSC API first, SERP probe second, and never answer from impressions alone

Trigger: Max asks how a property is ranking, or asks whether a playbook/email system generalises across his
sites (the rollout answer needs the traffic numbers). Two instruments, in this order — full recipe:
`references/gsc-api-ranking-snapshot.md`.

- **Search Console API via the fleet service account is instrument one**, and it is already credentialed
  (`GSC_SERVICE_ACCOUNT_JSON` in Doppler). Sign a JWT with scope
  `https://www.googleapis.com/auth/webmasters.readonly`, exchange it at `oauth2.googleapis.com/token`, then
  `GET /webmasters/v3/sites` followed by `searchAnalytics/query` with `dimensions: ["query","page"]`.
  **Passing the API's base URL as the scope returns `invalid_scope`** — the accepted values are the `auth/`
  scopes.
- **The sites list is the access check and it must run first.** A property absent from a 200 response means
  the service account has no access, NOT that the domain has no data. Never report "no GSC data" without
  naming what the account can see. Fleet account `gsc-inspection@max-seo-inspection.iam.gserviceaccount.com`,
  measured 2026-09-17: reads tantrastudio.app, maxpetrusenko.com and geo-analyzer.com; **unfollow-x.com is
  absent** even though its apex carries a `google-site-verification=` TXT, so the property exists under another
  Google account and one user-add under that property's Settings -> Users and permissions closes the gap.
  Searching for a stored OAuth token is a dead end: GEO-Analyzer holds `GSC_CLIENT_ID`/`GSC_CLIENT_SECRET` in
  its env but no refresh token is stored anywhere, and Search Console has no public user-management API, but ownership does NOT require the UI: the
  **Site Verification API** issues a DNS TXT token (`siteVerification/v1/token`, `INET_DOMAIN`,
  `DNS_TXT`), publishing that record and calling `webResource.insert` makes the service account an
  **owner** of the domain, and `sites.add` with `sc-domain:<domain>` bridges it to the Console
  property — measured end to end on several properties with zero UI interaction (full sequence and
  the key-scope caveat: `structured-data-ci-gate` rule 24). Take that path first and fall back to
  asking for a user-add only when it is closed, saying which of the two you tried.
- **A `google-site-verification=` TXT on the apex proves a property exists** under whichever Google account
  created it, even when the service account cannot read it. That state is one human step from being
  measurable (Search Console -> Settings -> Users and permissions -> add the account's `client_email`); ask
  for it instead of answering the ranking question from SERP probes alone. **Verifying the service account
  yourself by DNS TXT does NOT close this gap** — the Site Verification API returns HTTP 200 (ownership
  granted), and `searchAnalytics` still answers `403 User does not have sufficient permission for site
  'sc-domain:<domain>'`, because verification does not create a Search Console property for a service
  account and `sites.add` is UNRELIABLE across accounts (measured both ways: 200 on some properties, and on
  one property a 200 `webResource.insert` followed by a permanent `403` on `searchAnalytics`). Never
  report a verification 200 alone as "GSC connected" — the verdict that counts is
  `/webmasters/v3/sites` listing the property AND a `searchAnalytics` query returning rows. When the
  account still 403s after a grant, re-run `/sites` and compare BOTH property forms (`sc-domain:<domain>`
  and `https://<domain>/`) before asking for anything: grants land asynchronously, so "added but not
  visible" is usually a property-FORM mismatch or a grant that landed on a different Google account,
  not a missing add. **When the user says they
  added the account and it still 403s, do not simply ask again — re-run the diagnosis and name the
  mismatched target.** Query BOTH property forms (`sc-domain:<domain>` and `https://<domain>/`) and
  `/webmasters/v3/sites` in one pass, then report which forms are still absent and the exact string to
  check (the service account's `client_email` under THAT property's Settings -> Users and permissions).
  Measured: after an explicit "added the user", `/sites` still listed only the other three properties —
  the add landed on a different property (or a different Google account) than the one the queries target,
  so the useful reply is the account/property pair to verify, never a repeat of the same request.
  Recipe and proof:
  `references/gsc-api-ranking-snapshot.md`.
- **Report clicks, impressions, CTR and average position per property, plus the money query's own row.**
  Recompute CTR from the two integers rather than trusting a displayed percentage, and treat high CTR at a
  mediocre average position as a branded/navigational impression base rather than a ranking win.
- **Instrument two is the Brave SERP probe** where GSC access is missing: pace the queries (back-to-back
  batches return 429, which is not "not ranked"), `site:` is unsupported here so its absence proves nothing,
  and probe the head term AND the how-to/long-tail tier separately.
- **For an extension or browser product the store listing is itself a SERP occupant.** Resolve the extension
  id to `chromewebstore.google.com/detail/<id>` and check whether the listing, not the domain, holds the head
  slot — own-listing occupancy is part of the ranking picture and changes what the site's own pages target.
- **Pair the ranking answer with the discovery gap.** Count live sitemap `<loc>` entries against the content
  source's own inventory (post array, CMS export, file list) and report both counts: a blog of ~110 posts
  whose sitemap carries 12 URLs has no crawl path for the rest, and no copy work fixes that.
- **Follow the crawl path one level further: internal links.** Count the homepage's own links into the
  content hub (`curl -s <home> | grep -o 'href="/blog/[^"]*"' | wc -l`). A site can publish 110 posts whose
  sitemap lists every one and still give them ZERO sitewide inlinks from the page that earns the traffic,
  leaving the blog reachable only through its own index. The fix is a sitewide block derived from the post
  source (`BLOG_POSTS_SORTED.filter(...).slice(0, 6)` in the footer), never hand-listed slugs — derived
  links cannot drift from the sitemap's own source, and the footer puts every page behind the hub. Verify
  on the deploy preview by re-counting the same grep (0 -> 6 is the proof, not the commit).
- **A standing tracker beats a one-off probe.** `~/.hermes/scripts/nx_rank_tracker.py` (Brave API, ~18 queries
  over unfollow-x.com, tantrastudio.app, geo-analyzer.com, maxpetrusenko.com) appends every run to
  `~/.hermes/data/rank-history.jsonl` and prints the table; no_agent cron `weekly-rank-tracker`
  (`48842be91d3c`, Mondays 08:00 local) delivers it to Telegram. **Brave is a proxy index, not Google:**
  measured 2026-09-17, tantrastudio.app is #3.5 in GSC for its money query and absent from Brave's top 20,
  while unfollow-x.com ranks in Brave but has no GSC property. Quote GSC for Google positions, Brave only
  for trend and for properties GSC cannot see — and never mix the two in one column of a table.

### 15. Crawler-facing gates: grade the corpus that is SERVED, and make the sitemap say only what answers 200

Three failure modes measured on one property's crawler gate, every one of which reports green:

- **The dir scan graded files that are never served.** Every `/team/*` URL was rendered at runtime by a
  Pages Function over the app, while `site/team/*.html` sat on disk carrying perfect canonicals — so the
  dir-mode gate reported zero errors while **23 live pages declared no canonical at all**. When a surface
  is generated (function, edge, SSR), a file scan is not evidence about it. Enumerate the roster from
  PRODUCTION — the hub's own links, then each profile's sessions — and assert per URL: HTTP 200, a
  self-referencing canonical, and presence in the sitemap. Grade static pages from files, runtime-served
  pages from the wire.
- **The gate must FAIL when it cannot read the surface.** A live check that returns 0 on a fetch error
  passes by not running. Give it a distinct exit for "I could not measure" (3) separate from "findings"
  (1), and treat an unreadable surface as a failure rather than a clean run.
- **Keep ONE map of the declared runtime routes.** When the sitemap generator, the validator and the live
  gate each carry their own list they drift, and the drift is itself a finding class. Put the map in an
  importable module all three consume (`site-tools/<surface>_sessions.py`), have the gate compare the map
  against the live surface, and report `map-stale` when production serves routes the map lacks — that
  comparison is what keeps the map honest instead of merely authoritative.
- **Probe the URLs a page NAMES, not only the page's own status.** A canonical, an hreflang alternate and a
  sitemap entry are all instructions to index a DIFFERENT url, and a gate that checks a page's own status
  takes them on faith. Measured on one property: `site/blog/index.html` canonicalised to `/blog`, which the
  host 308s to `/blog/` — the page and Google disagreed about the page's own address (Google had already
  chosen `/blog/` as its canonical) — while that page plus four locale blog indexes declared `hreflang en`
  and `x-default` as `/blog`: ten hrefs across five files, every gate green throughout.
  `web-seo-check.py` check 14 (live mode only — dereferencing needs the network) now probes every same-host
  canonical and hreflang target that is not a self-reference and reports `canonical-target-redirect` /
  `hreflang-target-redirect` (3xx), `*-target-missing` (404/410) and `*-target-unverified` as INFO, so an
  unreachable target is never silently clean. Sweep the WHOLE cluster in one pass: rewriting the canonical
  while leaving that page's hreflang on the old form leaves it asserting two different self-urls with every
  check green.

### 16. A sitemap's `lastmod` is the recrawl signal you own — a hand-edited literal tells Google nothing changed

**Probe every host's sitemap for its DATE, not just its status code.** One loop answers the question
(`scripts/sitemap-freshness-sweep.sh` runs it over the portfolio and prints a verdict per host):

```bash
for h in <hosts>; do
  body=$(curl -skL --max-time 25 "https://$h/sitemap.xml?cb=$(date +%s)")
  printf '%-26s http=%s urls=%-5s newest=%s\n' "$h" \
    "$(curl -skL -o /dev/null -w '%{http_code}' --max-time 15 "https://$h/sitemap.xml")" \
    "$(printf '%s' "$body" | grep -o '<loc>' | wc -l | tr -d ' ')" \
    "$(printf '%s' "$body" | grep -o '<lastmod>[^<]*' | sed 's/<lastmod>//' | sort | tail -1)"
done
```

Failure shapes, every one of which reads as healthy from a status-code check alone:

- **A `TODAY` constant in the builder.** A generator writing `<lastmod>{TODAY}</lastmod>` from a literal
  somebody bumps by hand ships a real content change with ZERO freshness signal — measured on a jam
  listing: two fix commits landed and deployed, and all 32 URLs still advertised a date six days earlier.
  **Derive it, never type it** — last commit date of the directory holding the content modules, falling
  back to `HEAD` only for a genuine build-time export; otherwise **omit `<lastmod>` entirely rather than stamping today** — a today-fallback re-stamps every URL on every deploy and makes an unreadable history indistinguishable from real change, and a missing tag is merely a weaker signal (honest) where a false tag is a claim the crawler acts on — **gate the date source on the path existing at the gated commit** (`git log -- <path>` still answers for a DELETED file, so a naive derivation stamps a fresh date onto a dead URL and the sitemap advertises removed pages as updated) — and verify the rebuild changes
  ONLY the sitemap (`git status --short <out>/`) with no other consumer of the constant. Then the date
  moves exactly when content moves, which is the field's whole meaning.
- **A per-PAGE route→date map rots silently.** The map is better practice than one global constant and it
  still needs a test: compare every claimed date against `git log -1 --format=%cs -- <page source>` and fix
  the rows that are older — measured, `/`, `/blog` and `/faq` claimed January/February while their own
  sources last changed in July. Keep that comparison in CI so it cannot rot twice.
- **One identical date across every URL** is the derived-from-now shape and is fine only if it tracks real
  commits; a date that never moves across deploys is a literal wearing a plausible value. **Grade the
  DISTINCT values, never the COUNT of lastmods.** A sweep reporting `145/145 URLs carry a lastmod` reads
  healthy while 22 of those URLs share one exact timestamp because the generator stamps its own build
  clock (`lastModified: new Date()`) — a deploy-time literal, and one Google discards once it finds
  `lastmod` unreliable. `grep -o '<lastmod>[^<]*' | sort -u` and read the shape: a cluster of identical
  just-now stamps is the build clock, one date for every URL is a constant, and a date that moved while
  the content did not is its own defect. Measure the newest value against the newest commit touching that
  route's source before reporting either "fresh" or "stale".
- **Grade the SWEEP's own verdict: ordinary content lag is not a defect, and one bad config row must never
  kill the estate.** A sweep whose rule is `lag > 0 days => stale` flags every property that simply did not
  change today — measured on an 11-property estate: 9 of 12 rows returned as "needs a fix" while the one
  real problem (a 404 sitemap) drowned in the noise. Reserve the needs-a-fix bucket for BROKEN / NO LASTMOD /
  UNPARSEABLE, print ordinary lag as information with its day count, and measure the newest value against the
  newest commit touching that route's source. A sweep nobody trusts is worse than no sweep. Two sibling
  failure modes to fix in the same pass: **a missing config key on one entry must not abort the whole run**
  (a `KeyError: 'sitemap_url'` on entry #1 produced zero rows for the other ten properties — report the row as
  `no sitemap_url` and continue), and **read the tool's documented modes before patching it as broken** — a
  sweep invoked as a pseudo-site (`--site <mode>`) answers `unknown site ...` and reads like a bug, while the
  real invocation is a sibling flag (`--estate` read-only sweep vs `--auto` timer mode).
- **No `<lastmod>` at all** is a weaker signal, not a broken sitemap — still worth adding on a static site,
  where every page's change date is derivable from git.
- **A sitemap that 404s is nothing to submit**: a site can serve a 200 homepage and advertise no sitemap at
  all. Probe the discovery surface, never infer it from the homepage.

**A deploy that fixes a page is only half a submission.** Which channels actually exist (and which are
UI-only or retired) is a decision table: `references/recrawl-submission-channels.md`.

**Site-side gates and submission jobs belong on the builder VPS, never in GitHub Actions** — that is this
user's standing rule for his websites, so do not propose a workflow file for them. One script on the builder
carrying the validator + the freshness assertion + the submitter, driven by a systemd template unit and a
timer (fingerprint the sitemap to detect that a deploy moved the site) plus, where the platform supports it,
an authenticated HTTP hook the host calls when a deploy finishes. Two rules keep such a gate honest:
**every trigger path gets its own proof** — curl the hook with no token, a wrong token and an unknown domain
and show the actual 403/404 codes instead of describing the guards — and **an alert channel is not wired until
you have watched it fire twice**: once BEFORE the credential exists (expect `NOT DELIVERED` and a nonzero
exit, so the gap is visible in `systemctl --failed`) and once after, where the log must show the transport's
own success (`telegram -> HTTP 200`, `alert delivered`). An alert path proven by reading its code is a path
that stays silent when it matters. Verify a submission
LANDED rather than assuming it: an IndexNow ping is silently rejected unless `<key>.txt` is served at
`keyLocation` with content identical to its own filename, and a `curl -s` with no `-w` prints nothing
whether it was accepted or refused.

### 17. "Reduce the non-indexed count" triages a BUCKET — it is not a defect list

Trigger: a Search Console screenshot with Indexed N / Not indexed M plus "get that number down".

- **The bucket lists cannot be enumerated by API.** `urlInspection.index.inspect` takes ONE url, so
  build the candidate space (sitemap `<loc>`s + inlink targets + the redirect manifest + retired-URL
  functions) and inspect every candidate with `~/.hermes/scripts/gsc_coverage_sweep.py --site
  sc-domain:<domain> --workers 8 --out <f>.jsonl`. Confirm the property string against
  `GET /webmasters/v3/sites` first, and carry the UI capture timestamp — the counts are a dated
  artefact, not a live fact.
- **`coverageState` is non-deterministic for UNFETCHED urls** (measured: 8 of 26 flipped between
  "Discovered" and "Unknown" within minutes with no site change). Re-inspect before acting on one
  URL, treat only fetched states as stable, and read a "Discovered" row on a live, self-canonical
  sitemap URL as a LINKING signal rather than an HTML defect.
- **410 lands in the UI's "Not found (404)" bucket, and a live 200 can land there too.** Probe the
  status before restoring: a 410 is a decision about retired content, and a live 200 reported as 404
  is a stale record that needs a recrawl request, not a code change.
- **Never redirect an unrelated 404 to the homepage, and fetch the replacement before writing the
  rule** — the target answers 200 (`curl -sIL -o /dev/null -w '%{http_code}'`) or the redirect is
  unverified.
- **A correct plan contains NO-CHANGE rows.** Classify each URL into a fixed vocabulary (fix / link /
  merge-canonicalize / redirect / noindex-intentionally / keep-404 / no-change) and confirm each
  intentional exclusion by probe plus the commit that set it. Templated near-duplicates are measured
  (shared-sentence ratio >0.4 = template reuse), never eyeballed.
- **Batch by risk, one PR per batch, one writer per file, and never make a finding disappear by
  weakening a gate**: deterministic technical fixes -> linking/orphans -> content architecture. Batch 3
  is usually a DECISION LIST (merging or deleting a live page is the owner's call), and a sitewide nav
  relabel is copy, not a link fix — hold it as a decision instead of rewriting the site's words.
- **Verify a header/redirect fix in the live response with a cache-buster before calling the deploy
  broken** — an exact-path `X-Robots-Tag` read as absent because the edge served its pre-change object
  (max-age 14400); `?v=$(date +%s)` plus `cf-cache-status: MISS` and the new header is the proof.
  Attribute live state to your own commit's run (sibling lanes push concurrently) and sweep the
  unchanged neighbours, since "nothing else broke" is part of the proof.
- **A dated baseline closes the loop, and GSC never gates a deploy.** Compare at 3/7/14/28 days against
  a window of the same length; the bucket total can stay flat while its composition moves. Recrawl
  levers remain a fresh sitemap plus a human click.
- **Verify a landed fix on the URL that ANSWERS 200, never on the form you edited.** A host that rewrites
  `.html` to the extensionless path (Cloudflare Pages: `308 /blog/x.html -> /blog/x`) returns only the
  redirect body to a plain `curl` of the `.html` form, so every link just shipped reads as MISSING and a
  working deploy looks broken. Re-probe with `curl -sSL` against the canonical/sitemap form and grep the
  post-redirect body; prefer linking the 200 form in any page you touch.
- **`gh pr checks --watch` exits 1 with "no checks reported" while the PR's runs are still QUEUED** behind
  other lanes' jobs — a false red, not a failing check. Read the queue, then watch the run id:
  `gh run list --branch <b> --json name,status,conclusion,databaseId` then `gh run watch <id>`; treat
  queued/pending as wait.
- **Rebase onto `origin/main` before pushing a batch, then RE-RUN the gate chain.** Sibling lanes merge
  concurrently, so a branch built hours ago is behind by default; and a rebase rewrites commit dates —
  exactly what git-date-derived generated files consume (a sitemap generator stamping `<lastmod>` from
  `git log` fails its own `--check` after a rebase against dates it passed before it). Do not carry the
  pre-rebase green forward.
- **Land each batch as its own PR, and verify live after that merge commit's deploy** — not merely after
  the merge. Attribute the live state to your commit's run (a sibling PR is often the newer tip), and
  sweep the unchanged neighbours so "nothing else broke" is part of the proof.

Full procedure, the vocabulary, the verification recipe, the artefact table and the report shape:
`references/gsc-index-coverage-cleanup.md`.

## A Saved Audit Is a Dated Artifact, Not a Work Order

Audit findings are agent-reported and they decay. The estate's audit-03 (saved 2026-09-13) listed defects that were all already fixed live by 2026-09-22: `tantrastudio.app/faq` was written up as "H1 only, 474 words before the first H2, 10 `<details>`" and measures 1 H1 / 12 H2 / 0 details / 160 words; MIC `/glossary`'s duplicate id is gone. A fix card written straight from the snapshot sent a worker to repair pages that were already correct, and it burned two 60-iteration budgets before blocking itself.

Rule: re-measure the live URL at dispatch time and put the measurement in the card - a finding is a hypothesis, the live bytes are the fact. When a worker reports "the source does not contain the defect the card describes", suspect the snapshot AND the checkout before the fix: a shared working directory behind `origin/main` produces exactly that false mismatch (a stale `site/faq.html` against a corrected live page).

## References

- `references/gsc-index-coverage-cleanup.md` — "reduce the non-indexed count": candidate-space enumeration (the API cannot list a bucket), `coverageState` non-determinism, the classification vocabulary incl. NO-CHANGE rows, the 410-in-the-404-bucket and stale-record tests, batch order and one-writer-per-file fan-out, cache-busted live verification, and the dated baseline / comparison windows.
- `references/recrawl-submission-channels.md` — what can and cannot be submitted to which search engine (API vs UI-only, what IndexNow does and does not reach), the IndexNow key-file contract, and how to prove a ping was accepted.
- `references/post-deploy-gate-triggers.md` — how a gate learns a deploy finished on each host (outbound `deploy_succeeded` webhook vs a Cloudflare Pages inbound-only hook vs a Coolify post-deployment command), the shared-secret hook endpoint and its guards, what a deploy SHIPS when the app is pinned to a prebuilt image, and the deploy→gate→submit→crawler evidence chain (including why a URL-Inspection FAIL with an old `lastCrawlTime` is a stale snapshot, not a failed fix).
- `scripts/sitemap-freshness-sweep.sh` — read-only: per host, sitemap HTTP status, `<loc>` count, newest `lastmod`, and a verdict (sitemap-404 / no-lastmod / single-date / stale).
- `references/gsc-organic-decline-triage.md` — answering "why is search trending down? / did we remove a 301?": the click-concentration test, the removed-redirect destination test, the ranked-URL-serving-410 finding, the stale-checkout trap, the sitemap sweep, and the reply order.
- `scripts/sitemap-live-reconcile.sh` — read-only: reports how far the working tree is behind `origin/main`, diffs the live sitemap URL set against `origin/main`'s both ways, and status-sweeps every live sitemap URL for non-200s. Run it before claiming a sitemap defect or a crawl-trust problem.
- `references/jsonld-structured-data-ci-gate.md` — both gates (parse + the semantic/truthfulness contract), the per-type required-property table, the check catalog with bands, the 2026 deprecation/FAQ policy, the GSC URL Inspection hook, and the dirty-tree push pattern.
- `scripts/audit-jsonld.py` — read-only probe over any site dir / built output / saved HTML: per-file findings for parse errors, missing required props, relative URLs, duplicate types, multiple AggregateRating, placeholder values/dates, retired types, and a `--forbidden <brand>` isolation check. Run it before writing a schema finding by hand.
- `references/gsc-query-export-to-content-decisions.md` — turning a Search Console query export into shipped content: the verbatim-coverage test (with the script/nav-stripping script), the answer-block-vs-new-page decision table, export-limit honesty rules, the new-route wiring checklist, and link-target vetting (dofollow, reciprocal-badge rejection) for a published dataset.
- `scripts/title-length-audit.py` — read-only probe over a site dir / built output: per page, the `<title>`, its char count, an estimated rendered pixel width against the ~580px desktop cut, and meta-description length against the ~160-char budget. Run it before claiming a title-truncation finding, and fix what it flags regardless of any CTR theory.
- `references/reviewing-external-site-architecture-plans.md` — reviewing another AI's prescribed IA (homepage repositioning, city/location grids, schema type swap): the GSC page+query ownership instrument, the premise-vs-operational-surfaces check, the do-not-build list, the Organization-vs-LocalBusiness contract, and the reply shape.
- `references/evaluating-third-party-seo-claims.md` — how to answer "does this SEO/growth tactic work for our context?": reading the source in full, detecting a results-flex with no method, the CTR-vs-average-position arithmetic that exposes a branded impression base, the claims that are false regardless of source, the stage test that decides applicability, and per-property-type fit.
- `references/location-cluster-seo-audit.md` — answering "should we build a locations page / how do we get more search traffic?": the concentration read, the geo-surface inventory, the three hub probes, the EN-parity curl check on localized clusters, the clone detector, the place-entity schema dump, and the evidence→move decision table.
- `references/gsc-api-ranking-snapshot.md` — answering "how is our ranking?": the service-account JWT flow and the scope/site-URL traps, the sites-list access check, the DNS-TXT site-verification path and the 403 that proves verification is not access, the report shape (per-property totals + the money query's own row), the Brave probe pacing rules, the store-listing-as-SERP-occupant check, and the sitemap-vs-content-inventory coverage pair.
- `references/multidomain-host-blind-discovery-routes-2026-08-07.md` — full evidence + probe recipe from the social-poster 37-day follow-up.
- `references/pages-dev-duplicate-hosts.md` — which mechanism can actually neutralise a `*.pages.dev` duplicate host (and which three provably cannot), the probe recipe, and the per-host risk grade that separates a real duplicate from a canonicalised mirror.
- `references/new-domain-zero-index-2026-08-07.md` — tantrastudio.app evidence: probes, GSC gap, timeline.
- `agentic-tool-watch` (user-owned, contains the fuller per-date OpenSEO reference bank): `references/openseo-*` files.

## Report Shape

`Daily OpenSEO scan — YYYY-MM-DD` / `Project:` / `OpenSEO status:` / `Best fix:` (exact file path or URL evidence) / `Other notes:` (max 2 bullets) / `Next:` (one concrete action). Write state to `~/.hermes/state/openseo-daily/state.json` + `reports/YYYY-MM-DD.md`; refresh `next_candidates` per run.

## Verification Checklist

- [ ] Every public host probed, not just canonical.
- [ ] Repo grepped for existing host-aware helper before recommending architecture changes.
- [ ] 404 buckets discriminated (chrome-stamp vs static vs plain).
- [ ] No production mutation, deploy, commit, or push.
## SEO/GSC Safety: the crawler contract for a changed surface

- Verify canonical, robots, sitemap, HTTP status and indexability as one SET: changing one page's
  status can flip how another is treated, and `robots.txt` rules are longest-match, not ordered.
- A URL blocked in robots.txt cannot have its `noindex` read. To deindex, allow the exact path (longest
  match wins) and let it return 200 with `noindex` — blocking it leaves the stale entry in place.
- Brand scoping: a rule that blocks the app's own paths can also block the marketing site's, and a
  crawler that cannot fetch a page cannot read a directive on it.
- Declare indexability in the route contract so a surface cannot quietly claim both, and re-probe the
  live URL's status rather than trusting the repo's intent.
- **Split the two instruments: CI grades what the site SERVES, GSC grades what the crawler ACCEPTED.**
  A 200 with a valid canonical and a sitemap entry proves nothing about indexation, so crawl-side checks
  are a separate lane, and it is a MONITOR: scheduled, advisory, never a release gate. A deploy waits for
  CI; the monitor comments on it afterwards. Wiring GSC data into a deploy gate blocks shipping on
  signals that lag days and that nobody can fix in that release.
- **Alert on the CHANGE, against a rolling baseline — never on an absolute number.** A property that has
  always carried N unindexed URLs must not alert daily, or the channel is muted within a week. Compare a
  window to the same-length window before it (indexed count, sitemap discovery, crawl errors, search
  traffic) and fire on a drop beyond the threshold.
- **Give a changed URL its grace period before calling it unindexed.** A page changed or added days ago is
  legitimately "Discovered - currently not indexed"; report the URL's age with the finding, or every
  deploy manufactures an incident.
- **Never gate on an alert path nobody has watched fire.** Both halves get proven: the collector writes a
  baseline, and the alert lands in the channel — see the fired-twice rule above.

- [ ] State + report written; next_candidates refreshed.

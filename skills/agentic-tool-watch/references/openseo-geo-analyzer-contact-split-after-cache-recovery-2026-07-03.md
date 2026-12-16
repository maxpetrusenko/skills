# OpenSEO daily: GEO-Analyzer contact split after cache recovery (2026-07-03)

## Context

Daily OpenSEO-style fallback audit for `GEO-Analyzer` / `https://geo-analyzer.com/` after the earlier Netlify Durable-cache class-7 finding. DataForSEO/OpenSEO paid path was unavailable, so the run used public HTTP probes plus local repo inspection.

Mini SSH was unavailable in this run, but that is not the durable lesson. The reusable lesson is the audit class: once a stale deployment/cache problem appears to recover, re-audit the *live entity identity* and standard AI-ingestible routes instead of stopping at "sitemap now works".

## Evidence pattern

Live probes showed:

- `https://geo-analyzer.com/` — `200`, healthy title/canonical/OG, 6 JSON-LD blocks, but live `Organization.contactPoint.email` was `valerie@weblydev.com`.
- `https://geo-analyzer.com/llms.txt` — `200`, ~20 KB rich file, `## Contact` used `leramuradyan@gmail.com`.
- `https://geo-analyzer.com/llms-full.txt` — `404`, ~20 KB Next.js chrome-stamped 404, still carrying the live layout JSON-LD contact email (`valerie@weblydev.com`).
- `https://geo-analyzer.com/sitemap.xml` — `200`, 135 `<loc>` entries; top `<lastmod>` bucket had 22 URLs pinned to `2026-04-22T18:10:04.816Z`.
- `www.geo-analyzer.com` redirected to the apex, so apex was the canonical host.

Local repo inspection showed a likely source/deploy mismatch:

- `lib/schema-data.ts` in the local checkout defined `Organization.contactPoint.email` as `leramuradyan@gmail.com`.
- `app/llms.txt/route.ts` also used `leramuradyan@gmail.com`.
- `app/llms-full.txt/route.ts` was missing.
- `app/sitemap.ts` used `new Date()` for static/category/topic/author pages.

This implies the previous class-7 cache/deploy issue partially recovered (sitemap + llms.txt were now rich/live), but the deployed build still had at least one stale entity field and no standard `/llms-full.txt` route.

## Reusable diagnostic

For any follow-up after class-7 stale Netlify/Vercel/Cloudflare deploy/cache recovery:

1. Probe the homepage, `robots.txt`, `sitemap.xml`, `llms.txt`, `llms-full.txt`, and one or two high-value routes with GET, not just HEAD.
2. Extract emails separately from:
   - visible body / footer / contact pages
   - JSON-LD blocks (`Organization.contactPoint.email`, `ContactPoint`, `Person`, etc.)
   - `llms.txt` / `llms-full.txt`
3. If those disagree, classify the best fix as **entity-contact split after deploy/cache recovery**, not as a pure sitemap/cache problem.
4. If `/llms-full.txt` 404s with a Next.js chrome-stamped body, call that out even when `/llms.txt` is rich. Standard LLM-ingestion paths should not resolve to a branded 404 with stale JSON-LD.
5. Compare live evidence to local files, but do not assume the local branch is the deployed source when they disagree. Phrase the fix as "deploy/patch the schema source" or "update whichever branch/project owns production".

## Fix recipe shape

If the intended canonical support email is the one in `llms.txt` / footer/contact:

- Patch the production schema source (`lib/schema-data.ts` or equivalent) so `Organization.contactPoint.email` matches.
- Add `app/llms-full.txt/route.ts` that exposes the full canonical AI guidance bundle.
- Redeploy and verify live JSON-LD + `llms.txt` + `llms-full.txt` agree.

If the intended canonical support email is the one in live JSON-LD:

- Update `app/llms.txt/route.ts`, footer/contact pages, email templates, PDF footer text, and any docs to match.
- Still add a real `/llms-full.txt` route.

Secondary cleanup: replace `new Date()` sitemap timestamps for static/category/topic/author pages with stable per-route or per-content dates where available. Treat this as lower priority than the contact split because conflicting entity identity pollutes AI citations directly.

## Report wording

Best-fix wording that worked:

> Unify the public contact identity before the next deploy. Live pages emit JSON-LD `Organization.contactPoint.email=<A>`, while `/llms.txt` and visible support/contact surfaces use `<B>`; `/llms-full.txt` is still a chrome-stamped 404 carrying the stale JSON-LD. AI crawlers should not see two support identities for the same product.

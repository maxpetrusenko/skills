# Indexing audit: full-sitemap crawl (proven 2026-08-11)

After a URL/branding change, audit the whole sitemap for indexability:
every URL should return 200, carry a self-referencing canonical, and have no
`noindex`. This checks the LIVE site — do it after the deploy lands.

## Method

1. Fetch sitemap: `curl -s https://www.maxpetrusenko.com/sitemap.xml`
   (currently ~1085 URLs). Extract `<loc>` entries.
2. Per-URL check: HTTP status 200, `canonical` link present,
   `noindex` absent (check both `<meta name="robots">` and the Next.js RSC
   payload `"robots":"noindex..."` — RSC escapes are easy to miss).
3. Classify failures: 404 = real problem; 503 = Cloudflare rate limiting.

## CRITICAL pitfall: Cloudflare rate-limits parallel crawls

A 10–12 thread parallel crawl of 1085 URLs trips Cloudflare → mass 503s
(116–562 URLs flagged, all noise). Do NOT trust a parallel crawl's failure
list.

- Serial crawl with 0.15–0.5s delay + 3 retries on 503 is reliable but slow
  (~1.5s/URL → 562 URLs ≈ 15+ min). Run it as a background job.
- With retries on 503, real problems were just ONE 404: `/blog/tag/ci/cd`
  (tag page in sitemap that doesn't render — pre-existing, unrelated to the
  branding work; worth fixing since Google flags sitemap 404s).

## What "clean" looks like

- New/renamed page: 200, title correct, canonical self-referencing,
  `robots: index, follow`, zero noindex.
- Old URL: 308 (permanent) → new URL; `curl -sL` lands on new page whose
  canonical points at the new slug. Search engines consolidate old-URL
  signals onto the target of a permanent redirect.
- Sitemap contains only the new slug; robots.txt clean of stale refs.
- Brave API sanity check: `api.search.brave.com/res/v1/web/search?q=...`
  with the rotating key from `~/.hermes/scripts/brave-key` confirms the
  domain is indexed (home/spirituality/proof/about appear). Google SERP is
  hard-blocked from Max's IP — use Brave as the external index signal.

## Files touched by the 2026-08-11 slug rename (reference)

- `nextjs/lib/cms/projects.ts` — id + slug rename
- `nextjs/next.config.ts` — 308 redirects (with and without trailing slash)
- `nextjs/scripts/ui-scan.mjs` — route list
- `nextjs/next.config.redirects.test.mjs` — redirect assertion

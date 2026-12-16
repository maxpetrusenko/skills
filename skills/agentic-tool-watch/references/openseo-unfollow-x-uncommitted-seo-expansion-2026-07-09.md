# OpenSEO daily scan: unfollow-x uncommitted SEO expansion drift — 2026-07-09

## Context

Daily OpenSEO fallback audit for `mass-unfollow-website` / `https://unfollow-x.com/` after earlier findings showed live sitemap/routes lagging behind local SEO/GEO expansion.

Mini SSH was unavailable (`maxiclaw.local` DNS failure), so the audit ran as a local fallback against the local repo and public site. DataForSEO/OpenSEO paid path remained blocked by missing `DATAFORSEO_API_KEY` / no paid allow flag.

## Key finding

This is still deploy/branch drift, but the sharper 2026-07-09 discriminator is **uncommitted/local SEO expansion**, not stale CDN cache.

Live evidence:

- `https://unfollow-x.com/sitemap.xml` returned `200`, `1,738 B`, only `10` `<loc>` entries.
- `https://unfollow-x.com/llms.txt` returned `200`, `1,192 B` / `32` lines; it did not include the local topical-coverage block.
- `https://unfollow-x.com/llms-full.txt` returned `404`, `14,079 B`, chrome-stamped Next.js 404.
- Local-sitemap-advertised routes still returned 404:
  - `/pricing`
  - `/blog/top-extensions`
  - `/free-twitter-unfollow-tool`
- Known older blog route still returned 200:
  - `/blog/how-to-mass-unfollow-twitter-safely`

Repo evidence:

- `src/app/sitemap.ts` had 18 static route entries plus `BLOG_POSTS_SORTED.map(...)`.
- `src/lib/blog-posts.ts` had 92 quoted `slug:` entries.
- `public/llms.txt` was `2,319 B` / `47` lines and explicitly mentioned “92 SEO/GEO/AEO articles”.
- `git status --short` showed the expansion was not clean/landed: modified `public/llms.txt`, `src/app/sitemap.ts`, `src/lib/site.ts`; new `src/lib/blog-posts.ts`, dynamic `src/app/blog/[slug]/`, `/pricing`, `/free-twitter-unfollow-tool`, `/x-unfollow-limits`, `/best-twitter-unfollow-tools`, and other SEO routes.
- Netlify headers were fresh for home/sitemap/llms (`cache-status: "Netlify Edge"; hit`, `age: 3–4`), ruling out Netlify Durable stale-cache class 7.

## Durable classification

`netlify_deploy_or_branch_drift_uncommitted_seo_geo_expansion_live_sitemap_10_vs_local_110_expected_routes`

This is not a new AEO class. It is the `unfollow-x` deploy/branch-drift class narrowed to a specific cause: the local expansion exists but is not committed/deployed.

## Future audit recipe

When a site has a prior deploy-drift finding:

1. Probe live `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`, and 2–3 key routes advertised by local sitemap/llms.
2. Check response headers for CDN freshness. If `Netlify Edge` age is low, do **not** call it stale cache.
3. Compare live sitemap URL count to local route inventory:
   - static routes in `src/app/sitemap.ts`
   - dynamic blog/content slug count in source files
   - local `public/llms.txt` claims
4. Run `git status --short` read-only. If route/source files are modified or untracked, classify as uncommitted/local expansion drift, not just generic deploy drift.
5. Best fix is not another metadata edit. It is: review the local patch, commit intentionally, build, deploy, and verify live route count / 404s.

## Recommended wording

> Deploy/branch drift persists, now narrowed to uncommitted/local SEO expansion: live sitemap has 10 URLs and key local routes 404, while the local repo has 18 static sitemap routes, 92 blog slugs, and a richer llms.txt waiting in local changes. Netlify headers are fresh, so this is not stale cache.

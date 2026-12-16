# OpenSEO follow-up: unfollow-x deploy/branch drift still live (2026-07-02)

## Context

Daily OpenSEO project-value scan re-audited `mass-unfollow-website` / `https://unfollow-x.com/` as a 7-day follow-up to the 2026-06-25 deploy/branch-drift finding.

The Mac mini worker was unreachable (`ssh maxsmacmini@maxiclaw.local`: hostname did not resolve), so the run used the local clone at:

`/Users/maxpetrusenko/Desktop/Projects/mass-unfollow-extension/mass-unfollow-website/`

OpenSEO/DataForSEO paid path was blocked because no `DATAFORSEO_API_KEY` was visible locally or via visible Doppler `api_keys/dev` names. Free static audit ran.

## Evidence

Live public site:

- `https://unfollow-x.com/` returned 200 and had healthy homepage metadata:
  - title present
  - description present
  - canonical `https://unfollow-x.com`
  - `og:url` `https://unfollow-x.com`
  - one H1
  - 2 JSON-LD blocks
  - no placeholder-email leak
- `https://unfollow-x.com/sitemap.xml` returned 200 but had only **10** `<loc>` entries.
- Live sitemap was missing routes that exist locally:
  - `/pricing`
  - `/blog/top-extensions`
  - `/free-twitter-unfollow-tool`
- These live routes returned 404 HTML (`~14,079B` Next.js 404):
  - `https://unfollow-x.com/pricing`
  - `https://unfollow-x.com/blog/top-extensions`
  - `https://unfollow-x.com/free-twitter-unfollow-tool`
  - `https://unfollow-x.com/llms-full.txt`
- Live `https://unfollow-x.com/llms.txt` returned 200 but was an older, shorter file (`1,192B`) with only four canonical pages.

Local repo/export:

- `src/app/sitemap.ts` maps `STATIC_ROUTES + BLOG_POSTS_SORTED`.
- `out/sitemap.xml` has **124** `<loc>` entries and includes `/pricing`, `/blog/top-extensions`, and `/free-twitter-unfollow-tool`.
- `src/lib/blog-posts.ts` has **92** generated blog seeds.
- `public/llms.txt` is **2,319B / 47 lines** and mentions the 92 SEO/GEO/AEO articles.
- `netlify.toml` uses:
  - `base = "mass-unfollow-website"`
  - `command = "npm run build"`
  - `publish = "out"`

Response-header discriminator:

- `age: 0-2`
- `cache-status: "Netlify Edge"; hit/miss`

This rules out the class-7 Netlify Durable-cache failure. The deployed artifact itself is stale/wrong, not pinned by a long-lived durable cache.

## Diagnosis

Same broad failure class as 2026-06-25: **deploy/branch drift after local SEO/GEO expansion**.

More precise 2026-07-02 subtype:

`netlify_deploy_or_branch_drift_live_sitemap_10_vs_local_export_124_routes_and_missing_llms_full`

The highest-value fix is not another metadata edit. The repo already contains the larger static export. Fix the deployment path first: connected Netlify site, branch, base directory, build command, publish directory, or old deploy selection.

## Future-run checklist

When re-auditing a Next.js static export on Netlify where local routes exist but live routes 404:

1. Compare live `/sitemap.xml` `<loc>` count to local `out/sitemap.xml` `<loc>` count.
2. Probe a few local-only URLs live (`/pricing`, hub routes, high-value SEO pages).
3. Check `public/llms.txt` size/sections locally vs live `/llms.txt`.
4. Run the class-7 header discriminator:
   - If `age` is huge and `cache-status` is `Netlify Durable`, recommend redeploy/cache invalidation first.
   - If `age` is fresh and `cache-status` is `Netlify Edge`, recommend deploy/branch/base/site wiring first.
5. Do not recommend code changes until the current local/export artifact is actually deployed or the deploy target is identified as intentionally separate.

## Verification target after fix

- Live `/sitemap.xml` has `>= 110` URLs.
- `/pricing` returns 200.
- `/blog/top-extensions` returns 200.
- `/free-twitter-unfollow-tool` returns 200.
- `/llms-full.txt` returns 200, or the report explicitly says it is intentionally omitted.
- Live `/llms.txt` reflects the expanded 92-article coverage, not the older 4-page summary.

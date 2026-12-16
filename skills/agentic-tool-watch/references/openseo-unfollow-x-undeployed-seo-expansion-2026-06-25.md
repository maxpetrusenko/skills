# OpenSEO daily scan: live sitemap behind local SEO/GEO expansion (2026-06-25)

## Project

- Repo: `/Users/maxpetrusenko/Desktop/Projects/mass-unfollow-extension/mass-unfollow-website/`
- Live URL: `https://unfollow-x.com/`
- Remote: `https://github.com/appDevelopment-tech/x-unfollow-assistant.git`
- Stack: Next.js 15 / React 19, static Netlify deployment (`publish = "out"`)

## Finding

The live site looked technically healthy at the homepage layer, but the crawl inventory was badly behind the local SEO/GEO source work:

- Live `/sitemap.xml`: `200`, `1,738 B`, only `10 <loc>` entries.
- Local `src/app/sitemap.ts` imports `BLOG_POSTS_SORTED` and maps blog posts into sitemap routes.
- Local slug count: `92` blog posts; local static routes: `18`; expected sitemap after current source = `110` URLs.
- Local `public/llms.txt` advertises `92 SEO/GEO/AEO articles` and lists new canonical pages.
- Live `/pricing`, `/blog/top-extensions`, `/free-twitter-unfollow-tool`, and `/blog/top-chrome-extensions-for-twitter-unfollow-2026` all returned the normal 404 page.
- Netlify cache was fresh (`age=1–2`, `cache-status="Netlify Edge"`), so this was not class-7 stale durable cache. It was deploy/branch drift or uncommitted expansion not yet shipped.

## Diagnostic recipe

When a repo has a generated sitemap or LLM discovery file and many uncommitted SEO/content route changes, compare three inventories:

1. **Live sitemap inventory**
   - Fetch `/sitemap.xml` with GET and count `<loc>` entries.
   - Sample any high-value routes advertised by local files or `llms.txt`.
2. **Local source inventory**
   - Count route definitions in `src/app/sitemap.ts` or the site generator.
   - Count content slugs from source modules such as `BLOG_POSTS_SORTED`, MDX files, or content collections.
3. **Discovery-file claims**
   - Read `public/llms.txt`, `public/ai.txt`, and any generated `llms-full.txt` source.
   - If they claim more pages than the live sitemap exposes, classify as a deploy/branch drift finding.

Use response headers to rule out stale-hosting-cache first:

- Healthy Netlify deploy drift: `cache-status: "Netlify Edge"`, `age` near zero.
- Class-7 durable cache: `cache-status: Netlify Durable`, huge `age`, old `x-nextjs-date` / headers.

## Fix recommendation

This class is not primarily a metadata edit. The best fix is operational:

1. Review uncommitted SEO/content expansion.
2. Run the local build (`npm run build` for this repo) and inspect export output.
3. Commit/deploy if green, or revert/update `llms.txt` if the expansion is not ready.
4. Re-probe live `/sitemap.xml` and the newly advertised routes.

Report wording to reuse:

> Land/deploy the existing SEO/GEO expansion, or explicitly revert it if it is not ready. Do not let public `llms.txt` promise N pages while the live sitemap exposes only M.

## Why this matters

AI/search crawlers trust sitemap and LLM discovery files as inventory hints. If `llms.txt` advertises 92 topical articles but the live sitemap exposes 10 URLs and the advertised pages 404, the site looks inconsistent or hallucinated to retrieval systems. This is a high-value fix even when the homepage metadata itself is healthy.

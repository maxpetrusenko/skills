# OpenSEO daily project-value scan pattern

Use this when a prior agentic-tool-watch run has proven OpenSEO (`every-app/open-seo`) works in sandbox and Max asks to start using it for projects.

## Evidence from prior trial

- Repo: `every-app/open-seo`
- Trial shape: sandbox clone/install, `pnpm install --ignore-scripts --frozen-lockfile`, typecheck/tests, local dev smoke.
- Proof captured: 40/40 test files passed, 225/225 tests passed, local dev server returned HTTP 200 with `<title>OpenSEO</title>`.
- Practical caveat: real SEO data requires `DATAFORSEO_API_KEY`; Backlinks also requires DataForSEO Backlinks access.

## Adoption loop

For project use, do not jump straight from a green sandbox to production repo edits. Schedule a narrow recurring value scan:

1. Run from the orchestrator, but inspect/code-project state on the mini worker via SSH (`maxsmacmini@maxiclaw.local`) when following Max's current lane split.
2. Keep the job read-only by default: discover web projects, infer public URLs, fetch public pages/assets, inspect repo metadata, and report one concrete fix.
3. Write state/reports under `~/.hermes/state/openseo-daily/` so the same project is not re-audited every day unless there are no alternatives.
4. Gate paid API calls:
   - Check for `DATAFORSEO_API_KEY` locally and on mini, including Doppler if available.
   - If missing, say `OpenSEO API blocked: no DATAFORSEO_API_KEY found` and fall back to free static SEO/GEO audit.
   - If present, still require `OPENSEO_DAILY_ALLOW_PAID=1` or `OPENSEO_DAILY_MAX_COST_CENTS` before paid DataForSEO/OpenSEO calls.
5. Free fallback audit should inspect homepage, `robots.txt`, `sitemap.xml`, `llms.txt` if present, title/meta description/canonical/OG/Twitter tags/H1/schema, and repo file paths where metadata is defined.
   - Treat inferred public URLs as candidate claims, not truth. Filter out README/social/vendor evidence URLs before selecting a domain: X/Twitter, GitHub/raw GitHub, shields/badges, Discord, docs/vendor pages, cloud/admin consoles, placeholder comma-joined URLs, and image assets. Prefer real deployment domains (`*.vercel.app`, `*.netlify.app`, `*.up.railway.app`, `*.pages.dev`) or declared project domains.
   - Verify the selected live URL with homepage plus one obvious app route/health route when available (`/login`, `/api/health`, etc.). If the claimed deployment returns 404 across homepage and obvious app routes, the best fix is the stale deployment/live URL wiring, not metadata polish; see `references/openseo-stale-deployment-url-fallback-2026-05-22.md`.
   - For docs frameworks with a base path (Docusaurus `baseUrl`, VitePress `base`, Next route prefixes), probe both origin-root and base-path locations for machine-readable assets: `/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/llms-full.txt` and e.g. `/docs/robots.txt`, `/docs/sitemap.xml`, `/docs/llms.txt`, `/docs/llms-full.txt`.
   - Cross-check public docs/README claims against live GET status. A high-value GEO fix is often a broken agent-facing link or false claim that root `llms.txt` resolves when only the base-path copy is published.
   - For static catalogs/directories with small sitemaps, fetch all sitemap URLs and aggregate template-level issues such as short meta descriptions, missing canonical tags, missing H1s, or absent JSON-LD. Prefer a generator/template fix over individual generated-page edits. See `references/openseo-hermes-atlas-meta-description-fallback-2026-05-19.md` for a proven example.
   - For larger sitemaps, sample representative detail/article/hub URLs rather than stopping at the homepage. A homepage can be clean while a shared route/header component creates duplicate H1s or bad canonicals across many indexed pages. If duplicate H1s come from a decorative route hero or section label, recommend demoting the template element instead of hand-editing page content; see `references/openseo-maxpetrusenko-multiple-h1-2026-06-05.md`.
   - If `/llms.txt` exists but is tiny relative to a large sitemap and `/llms-full.txt` 404s, treat a richer `llms-full.txt` as a secondary GEO follow-up, not the top fix when a blocking semantic/indexation issue is present.
   - **Multi-domain projects:** when a project serves multiple public marketing domains (e.g. `clawposter.app`, `smmclaw.app`, `smmagent.app`) plus a private app domain (e.g. `social.maxpetrusenko.com`), check **every** public domain for `llms.txt`, `robots.txt`, and `sitemap.xml`. Do not assume one domain's response covers the others. Also cross-check: (a) sitemap URLs should not mix the private app domain with product canonical URLs — a `social.maxpetrusenko.com/docs` entry in a `clawposter.app` sitemap is a canonical inconsistency and a dead link if the route doesn't exist; (b) `metadataBase` (in `layout.tsx`), `robots.ts` sitemap reference, and `sitemap.ts` canonical URLs should use the same domain or have an intentional documented reason for the split. If the repo has a `site-domains.ts` or similar multi-brand config, inspect it to understand the canonical strategy before recommending fixes.
   - **Multi-domain `metadataBase` / `applicationName` hardcoded at module load:** when a multi-brand repo's `src/app/layout.tsx` sets `metadataBase`, `applicationName`, `title.default`, `openGraph.{url,siteName}`, or `twitter.title` from a static import (e.g. `SMM_AGENT_ORIGIN`) instead of inside an `async generateMetadata()` that `await headers()`, every page on every domain ships the same hardcoded brand in the `<head>` while the visible body uses a host-aware brand. This is the worst GEO failure shape: humans see one brand, AI crawlers see another, and citations point at a different product URL than the user clicked. Diagnostic: tabulate `<title>`, `<meta name="description">`, `og:url`, `og:site_name`, and `<link rel="canonical">` for the private app domain AND each public marketing domain; if `og:url` points at a different domain than the one being served, that's a hard AEO failure. Probe recipe and full evidence in `references/openseo-social-poster-multidomain-metadata-hijack-2026-06-11.md`. Default fix: convert the static `metadata` export to `async generateMetadata()` that `await headers()` and switches on the multi-domain table; expect ~30 minutes per repo.
   - **Sitemap `lastmod` midnight-UTC round-trip:** `new Date(`${post.publishedAt}T00:00:00.000Z`)` on a static `BLOG_POSTS` array (or `.toISOString().slice(0,10)` upstream of it) drops sub-day precision and emits the same `T00:00:00.000Z` stamp for every post. Symptom: distinct-`<lastmod>` count is ≤ the number of distinct publish dates but the top timestamp covers >15% of URLs, and the live `lastmod` is weeks or months behind `git log -1 --format='%ci'`. Distinct from the 2026-06-10 "single global build timestamp" finding: that was one timestamp for the whole sitemap (build-clock), this is one timestamp per publish date but all collapsed to midnight UTC (per-page round-trip). Probe: `curl -sL -A 'Mozilla/5.0' "$URL/sitemap.xml" | grep -oE '<lastmod>[^<]+</lastmod>' | sort | uniq -c | sort -rn | head`. Fix: drop the `T00:00:00.000Z` suffix and use the original `post.publishedAt` if it's already a `Date`.
   - **Inferred live URL hijacked by an unrelated product:** if the candidate live URL (the one inferred from package.json, README, deployment configs, or Vercel project.json) returns HTTP 200 but the `<title>` and visible body describe a *different* product than the local repo, the host has been reassigned (Vercel project reused, DNS repointed, or a different team claimed the subdomain). Distinct from the 2026-05-22 "stale deployment URL" pattern (which is 404 across the board). Triage: do not recommend metadata tweaks, do not pick this URL as the audit target, surface the suspected competing product name in the report's "Other notes", and rotate the project. Picking up a hijacked URL and applying the wrong project's fixes lands 100% of recommendations on the wrong product.
6. Report compactly: project, OpenSEO status, best fix with evidence/path, max two notes, one next action.

## Cron shape used

- Job name: `daily-openseo-project-value-scan`
- Schedule: `17 9 * * *` to avoid common top-of-hour collisions.
- Delivery: origin Telegram report, because Max explicitly asked to report here.
- Toolsets: terminal, file, web, skills, session_search.

## Pitfall

Do not claim OpenSEO metrics when the DataForSEO key/budget gate is absent. The useful move is still to keep the adoption loop alive with free static audits and exact project fixes.
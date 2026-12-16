# web-seo-check.py — full SEO/indexing CI gate (built 2026-08-20)

Extends the JSON-LD-only gate (check-jsonld.py, lesson 7) to the full GSC
indexing-error class. Canonical copy: `manager/scripts/web-seo-check.py`.
Vendored into each site repo at `.github/scripts/web-seo-check.py` — syncing =
copy the canonical file into every repo and push (repos have no shared dep).

## The tool

Stdlib-only Python (urllib + re + xml.etree), runs on any Python 3.9+.

Two modes:
- `--dir <build>` — scan built static output pre-deploy. No network, no
  Cloudflare rate-limit risk. Maps each .html file to a URL via `--url`.
- `--url <base>` — serial crawl of robots.txt + sitemap.xml + every sitemap
  URL post-deploy. 0.3s delay + 3 retries on 5xx. **Parallel crawls trip
  Cloudflare → mass 503s (proven 2026-08-11 on 1085-URL sitemap). Never run
  parallel.**

Exit codes: 0 = pass, 1 = errors (block deploy), 2 = warnings (report only,
promote with `--warn-as-error`).

Checks (13 classes):
1. canonical present (kills "Duplicate without user-selected canonical")
2. canonical self-referencing + same host (kills "Alternate page with proper
   canonical tag"); ignores trailing slash + `.html` suffix (static hosts
   serve both `/page` and `/page.html`)
3. no `noindex` on sitemap URLs (catches both `<meta robots>` AND the Next.js
   RSC payload `"robots":"noindex..."` escaped variants)
4. robots.txt: exists, doesn't `Disallow: /`, references `Sitemap:`
5. sitemap.xml: exists, parses, every URL resolves (live: HTTP 200;
   dir: file exists)
6. title + description present, sane lengths, no duplicate titles
7. soft-404 (200 + "page not found" title)
8. JSON-LD parses + no duplicate FAQPage (GSC "Duplicate field FAQPage")
9. favicon: PNG/ICO ≥48px present — probes REAL image dimensions (PNG IHDR
   bytes 16-24, ICO header entries), not just declared `sizes=`. A 1024px PNG
   without `sizes=` is fine; SVG-only is an error (Google SERP default icon)
10. og:image absolute https
11. mobile viewport: `width=device-width` present (Google treats missing as
    desktop-only + may demote)
12. hreflang alternates consistent (dup/relative targets)
13. host-mix: sitemap URLs on www vs apex / non-canonical host

## Wiring per repo (all pushed 2026-08-20)

| Site | Repo | Mode | Notes |
|---|---|---|---|
| maxpetrusenko.com | maxpetrusenko.com (nextjs/) | new `seo-indexing-gate.yml` | dir check on `nextjs/.vercel/output/static` WITH `--skip-sitemap-files` (Next.js worker build doesn't mirror routes as flat files → 1031 false-positive errors otherwise); + atelier subdomain dir check |
| tantrastudio.app | tantraStudio | new `seo-indexing-gate.yml` | dir check on `site/`, no skip flag (real static files) |
| southfloridaqigong.com | Oleksandr Popov/southfloridaqigong | new `seo-indexing-gate.yml` | dir check on `dist/` after `vite build` |
| smmagent.app | social-poster | **step inside existing** `fast-coolify-deploy.yml` canary | repo deploys on ANY push to main — a new workflow file would trigger a pointless rebuild. Live check post-deploy, errors fail canary → auto-rollback |
| geo-analyzer | GEO-Analyzer | new `seo-indexing-gate.yml` | Next.js: `--skip-sitemap-files` on `.vercel/output/static`, falls back to `out/` |
| agent-persona / wiki | no push gate wired | live check via workflow_dispatch | deploy repos not found |

## Pitfalls learned

- **Next.js builds**: `.vercel/output/static` does NOT contain a flat .html per
  route (worker functions serve most routes). `sitemap-file-missing` floods
  1000+ false errors. Fix: `--skip-sitemap-files` for worker builds; the live
  check (workflow_dispatch) verifies sitemap URLs for real.
- **favicon false positives**: qigong's `favicon.ico` (no sizes attr) and
  atelier's absolute-URL 1024px PNG looked like SVG-only errors until the tool
  probed real dimensions. In dir mode, absolute cross-domain hrefs can't be
  probed without network → presence accepted, live mode verifies size.
- **Vite prerender on Linux CI**: qigong `vite.config.ts` hardcoded
  `/Applications/Google Chrome.app/...` → build failed on ubuntu runners.
  Fix: platform-aware `executablePath: process.env.CHROME_PATH || (darwin ?
  mac path : "/usr/bin/google-chrome")` + CI step installing
  google-chrome-stable and exporting CHROME_PATH.
- **worktree cherry-pick to dirty repos**: maxpetrusenko.com main was dirty
  (untracked files block checkout). `git worktree add /tmp/X origin/main`
  creates a **detached HEAD** — plain `git push` says "Everything up-to-date"
  and pushes NOTHING. Must `git push origin HEAD:main`. Then
  `git worktree remove /tmp/X --force`.
- **sitemap.ts audience-filtering bug (social-poster)**: sitemap emitted every
  blog URL + category on `getProductCanonicalUrl` (clawposter.app) even when
  the post had `audiences: ["smmagent"]` → those URLs 404 on clawposter while
  being listed in its sitemap. Fix: map each post to the host(s) it renders on
  (`audiences` set → those hosts; unset → product host), and only emit a
  category URL for hosts that have ≥1 post in it. Verified with tsx: smmagent
  post → smmagent.app, clawposter post → clawposter.app. Deploy regenerates
  sitemap; the earlier 4 dead-URL 404s were a stale pre-deploy sitemap.
- **dual-host canonical split (smmagent.app vs clawposter.app)**: both serve
  the same app, each self-canonical — Google sees duplicate sites. This is a
  deliberate `APP_DOMAIN_TRANSITION_MODE = "dual-host"` + both brands in
  footer. Not a CI fix; a brand decision (pick canonical, 301 the other).
  Flag to Max, don't unilaterally kill a domain.
- **geo /result "noindex in sitemap"**: was pages.dev STALE preview (26 URLs,
  4 months old, contained removed /result). Custom domain (the GSC property)
  was clean (144 URLs). Always check the custom domain, not the pages.dev
  alias, and compare live sitemap inventory to source before editing code.

## What CI CANNOT prevent (be honest with Max)

- "Discovered / Crawled - currently not indexed" — crawl priority + backlinks
  + authority (the tantra 13/26 problem). Not technical.
- Index lag — Google recrawls on its schedule.
- Intentional redirects — GSC flags them regardless.
- Manual actions (spam policies, unnatural links).
- Core Web Vitals — tool has CWV heuristics planned but real measurement
  needs Lighthouse CI.
- Rankings/SERP position.

## Live scan baseline 2026-08-20 (first run of the gate)

- www.maxpetrusenko.com: 0 errors / 38 warnings (title/desc length,
  1 og-image-missing on /ai-consulting-reddit)
- tantrastudio.app: 0 errors / 44 warnings (desc >165 chars on 35 pages)
- southfloridaqigong.com: 0 errors / 17 warnings (hreflang-dup, canonical
  .html-suffix false positives, title length)
- smmagent.app: 4 errors (dead clawposter blog URLs — since fixed by sitemap
  patch) + 17 og-image-missing on blog pages
- agent-persona.org: 0 errors / 2 warnings (no favicon, no og:image)
- wiki.maxpetrusenko.com: 0 errors / 2 warnings (robots no Sitemap ref,
  sitemap.xml empty)

## Follow-ups offered to Max (2026-08-20)

1. og:image on smmagent blog layout (17 blank social previews)
2. og:image on /ai-consulting-reddit
3. agent-persona favicon + og:image
4. smmagent/clawposter canonical decision
5. CWV heuristics (LCP image, render-blocking, width/height attrs) in tool
6. structured-data required-field completeness checks

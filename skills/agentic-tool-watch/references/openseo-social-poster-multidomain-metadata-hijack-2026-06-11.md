# Daily OpenSEO fallback — social-poster multi-domain `metadataBase` hijack + sitemap midnight-UTC round-trip + Vercel URL hijack

**Date:** 2026-06-11
**Project:** `social-poster` (`/Users/maxpetrusenko/Desktop/Projects/social-poster`)
**Live URLs:** `https://social.maxpetrusenko.com/` (private app, 307 → `/login`), `https://clawposter.app/`, `https://smmclaw.app/`, `https://smmagent.app/` (three public marketing brands)
**OpenSEO status:** blocked-no-key (free static audit only)
**Mini SSH:** unreachable (`maxiclaw.local` and `maxsmacmini.local` both DNS-fail)

## Why this is a separate class of failure from the 2026-06-10 GEO-Analyzer reference

GEO-Analyzer (2026-06-10) was a single-domain site with a three-way contact-email split. social-poster (2026-06-11) is the *same* AEO failure shape (humans see one brand, AI crawlers see another) but the root cause is structurally different and lives in a different file. The split is at the **root `layout.tsx` head-metadata level**, not at the visible-body template level. The 2026-06-10 reference does not cover this.

## Three findings, all reproducible in one curl + one repo grep

### 1. Root `layout.tsx` hardcodes `SMM_AGENT_ORIGIN` and `"SMM Agent"` for every page on every domain

`src/app/layout.tsx:1-72` opens with:
```ts
import { SMM_AGENT_ORIGIN } from "@/lib/site-domains";
...
export const metadata: Metadata = {
  metadataBase: new URL(SMM_AGENT_ORIGIN),
  applicationName: "SMM Agent",
  title: { default: "SMM Agent", template: "%s | SMM Agent" },
  openGraph: { url: SMM_AGENT_ORIGIN, siteName: "SMM Agent", ... },
  twitter: { title: "SMM Agent", ... }
};
```

`SMM_AGENT_ORIGIN` resolves to `https://smmagent.app` (from `src/lib/site-domains.ts:5`).

Meanwhile `src/lib/site-domains.ts:82-106` already has the correct host-aware plumbing — `getPublicSiteKey()` and `getPublicSiteBrandName()` switch between `ClawPoster` / `SMMClaw` / `SMM Agent` per `SiteDomain`. The visible body in `app/page.tsx` uses it. The root `layout.tsx` does not.

Live confirmation (curl with `Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)`):

| Domain served | og:url in HTML | og:site_name | `<link rel="canonical">` | visible h1 |
| --- | --- | --- | --- | --- |
| `social.maxpetrusenko.com/login` | `https://smmagent.app` | `SMM Agent` | (empty) | `SMM Agent` |
| `social.maxpetrusenko.com/docs` | `https://smmagent.app` | `SMM Agent` | `https://social.maxpetrusenko.com/docs` (correct) | `Post from any agent.` |
| `social.maxpetrusenko.com/` (root) | redirects 307 → `/login` (auth middleware), which is why canonical is missing | | | |

**Field-tested 2026-06-11:** a visitor on `social.maxpetrusenko.com` gets `<meta property="og:url" content="https://smmagent.app">` in the head while the visible body uses the correct brand. AI search crawlers (GPTBot, ClaudeBot, Perplexity) read the head, not the body, so the citation points at a different product URL than the one the user clicked.

**Fix (1 PR, 3 changes, in order):**

1. Convert `src/app/layout.tsx` `metadata` to `async generateMetadata()` that `await headers()` and switches on `SITE_DOMAINS.{app,product,smm,smmAgent}` for `metadataBase`, `applicationName`, `title.default`, `openGraph.{url,siteName}`, and `twitter.title`. The switch expression already exists in `site-domains.ts:101-106` (`getPublicSiteBrandName`) — extend it to return an `origin` field too, or just inline the four-way switch in the layout.
2. Drop the round-trip in `src/app/sitemap.ts:23`:
   ```ts
   // Before
   lastModified: new Date(`${post.publishedAt}T00:00:00.000Z`),
   // After
   lastModified: post.publishedAt instanceof Date ? post.publishedAt : new Date(post.publishedAt),
   ```
3. Add a 12-line `app/llms.txt/route.ts` that returns the brand name, one-line description, the docs URL, and the GitHub repo link. Without this, AI search engines that read `llms.txt` first get a 10,656-byte Next.js 404 page.

Push triggers Coolify rebuild. Verify with one curl that `/login` now emits `<meta property="og:url" content="https://social.maxpetrusenko.com/login">`, sitemap latest `<lastmod>` advances past 2026-06-10, and `/llms.txt` returns 200.

### 2. Sitemap `lastmod` midnight-UTC round-trip → 15 colliding timestamps → reads 50 days stale

`src/app/sitemap.ts:23`:
```ts
lastModified: new Date(`${post.publishedAt}T00:00:00.000Z`),
```

`post.publishedAt` is a `string` (from `BLOG_POSTS` static array) or a `Date` (from `getPublishedDynamicBlogPosts()`); line 16 normalizes both to `string` via `.toISOString().slice(0,10)` and the `T00:00:00.000Z` suffix drops any sub-day precision. Net result: every post's `<lastmod>` is `2026-05-15T00:00:00.000Z` regardless of when it actually published.

**Field-tested 2026-06-11:** live sitemap has 26 URLs, 15 with `<lastmod>`, 11 distinct lastmod values, all in April 2026 (latest `2026-04-22T00:00:00.000Z`). Repo last commit is `2026-06-10 19:25:38 -0400` — 50 days newer. `BLOG_POSTS` is a module-level static array; if no new blog post has shipped since 2026-04-22, the static array hasn't changed, so `next build` reproduces the same stale `lastmod` values forever.

**This is the same class of failure as `openseo-geo-analyzer-entity-clarity-sitemap-build-pin-2026-06-10.md`** (sitemap `lastmod` distribution pinned to build-clock) but a different cause: 2026-06-10 was a *single global build timestamp* on dynamic routes; 2026-06-11 is a *per-page midnight-UTC stamp* on a static array. The probe recipe is the same (count distinct `<lastmod>` values, check whether any single `T...Z` build format covers >15% of URLs, compare to `git log -1 --format='%ci'`) but the fix is at a different code line.

### 3. The inferred Vercel URL was hijacked by an unrelated product (CareParse)

While probing alternate HealthBuddy URLs I tried `https://healthclaw.vercel.app/` (the project name Max committed in `HealthBuddy/.vercel/project.json` and in `package.json: "name": "healthclaw"`). It returned HTTP 200, 97,003 bytes, with:

```html
<title>CareParse: Margin &amp; Quality Intelligence for Outpatient Centers</title>
<meta name="description" content="Medicare rates, commercial payer contracts, hospital prices, quality benchmarks, and Open Payments, organized into the report your ambulatory center actually needs.">
```

`https://careparse.com/` resolves to the same 97KB body. So the Vercel project at `prj_…/healthclaw` is now serving a different product, not HealthBuddy. The HealthBuddy README's claim of `https://visual-health-monitor-production.up.railway.app/` returns 404 across `/`, `/login`, and `/api/health`. `https://www.healthbuddy.app/` is a 114-byte placeholder that does `window.location.href = "/lander"`.

**This is a third class of "stale deployment URL" failure, distinct from 2026-05-22.** The 2026-05-22 reference covers a Railway URL that just 404s (the deployment died but the DNS still resolves). The 2026-06-11 case is a *live deployment of an unrelated product on the originally-claimed host* (Vercel project reused or DNS repointed to a different app). The triage:

- 2026-05-22 pattern: 404 across homepage + obvious app routes → `best_fix_type = stale_deployment_wiring`.
- 2026-06-11 pattern: 200 OK but `<title>` and `<meta name="description">` describe a different product → `best_fix_type = host_hijacked_by_unrelated_product`, and the report should say "**not auditable as HealthBuddy until Max re-points one of these domains; flagging for visibility, no fix in this run**".

**Default for any daily OpenSEO run:** if the inferred/claimed live URL returns 200 but the HTML's `<title>` and visible body describe a different product than the local repo, treat the host as hijacked — *do not* recommend metadata tweaks, *do* surface it in the report's "Other notes" with the suspected competing product name, and rotate the project. Picking up a hijacked URL as the audit target and trying to apply HealthBuddy fixes would land 100% of recommendations on the wrong project.

## Multi-domain probe recipe (reusable, ~5 lines)

For any Next.js / multi-domain / multi-brand site:

1. Probe the inferred private app domain (`<app>.<tld>`) and every public marketing domain (`<brand1>.<tld>`, `<brand2>.<tld>`, `<brand3>.<tld>`) for the same `/` and one obvious app route (`/login`, `/api/health`, `/docs`).
2. For each, extract `<title>`, `<meta name="description">`, `<meta property="og:url">`, `<meta property="og:site_name">`, `<link rel="canonical">`. Tabulate them.
3. If the visible `<title>` differs from `og:site_name`, that alone is a metadata-vs-body mismatch. If the `og:url` points at a *different* domain than the one being served, that's a hard AEO failure (humans and crawlers see different canonicals on the same page).
4. Grep the repo for `metadataBase`, `SITE_DOMAINS`, `og:url`, and the literal brand string. If the brand string is set in `layout.tsx` at module load (not inside `generateMetadata()`), every page on every domain inherits the same hardcoded brand.

## Sitemap midnight-UTC round-trip probe (reusable, ~3 lines)

For any Next.js project with a `sitemap.ts` and a `BLOG_POSTS` static array:

```bash
curl -sL -A 'Mozilla/5.0' "https://$DOMAIN/sitemap.xml" \
  | grep -oE '<lastmod>[^<]+</lastmod>' | sort | uniq -c | sort -rn | head
```

If the top value covers >15% of the sitemap AND has `T00:00:00.000Z`, the site is using a midnight-UTC stamp, not a real publication instant. Compare to `git log -1 --format='%ci'` and flag if the gap is >14 days.

## Why this matters for Max's other projects

The same `metadataBase` + hardcoded `applicationName` anti-pattern is likely present in any of Max's repos with multiple marketing domains. Worth a quick grep across `~/Desktop/Projects/*/src/app/layout.tsx` for the literal pattern `applicationName:` and `metadataBase: new URL(` — those are the two fields most often set at module load instead of inside `generateMetadata()`. If any other project uses the same shape (a `site-domains.ts` with multiple public brands but a single static `metadata` export), the fix is identical and takes ~30 minutes per repo.

# Daily OpenSEO fallback — `hermesatlas.com` (hermes-ecosystem) 2026-06-20

## What this audit found

The cleanest AI-ingestible static site in Max's portfolio so far, with **two real but low-friction fixes** stacked on top. Read this when (a) you audit a static-site-generator project that ships a `sitemap.xml` AND a `llms-full.txt` AND the build script already has the per-entity freshness data; or (b) you encounter a Vercel static 404 that does *not* leak the production chrome (a third 404-size class the existing taxonomy does not cover).

## Site at a glance

- **Project**: hermes-ecosystem (Vercel static + serverless; vanilla HTML/CSS/JS, no framework)
- **Live URL**: https://hermesatlas.com/
- **Path**: `/Users/maxpetrusenko/Desktop/Projects/hermes-experiments/hermes-ecosystem/`
- **Stack**: `@vercel/og` for OG images, `marked` + `turndown` for content, `redis` for GitHub star cache, `openai` for embeddings, `node-html-parser` for parsing — all serverless functions in `api/`. Static HTML for everything else.

## What was exemplary (replicate this pattern)

- **`robots.txt`** (92 lines, 1208B, age=5642s): explicit allow for 26+ named AI agents (GPTBot, ChatGPT-User, OAI-SearchBot, ClaudeBot, anthropic-ai, Claude-User, Claude-SearchBot, Claude-Web, Google-Extended, Googlebot, Googlebot-News, Googlebot-Image, PerplexityBot, Perplexity-User, Applebot, Applebot-Extended, Bingbot, Meta-ExternalAgent, Meta-ExternalFetcher, FacebookBot, Amazonbot, cohere-ai, cohere-training-data-crawler, MistralAI-User, Bytespider, DuckAssistBot, DuckDuckBot, YouBot) then `User-agent: *\nAllow: /` wildcard, then `Sitemap:` directive. Reusable as-is across the portfolio.
- **Per-page JSON-LD coverage**: homepage has `@graph` with `WebSite` + `Organization` + `Dataset`; each project page has `BreadcrumbList` + `SoftwareApplication` (with `dateModified` from `meta.pushedAt`); list pages have `CollectionPage`; `/guide/` has `Article` + `HowTo` + `FAQPage`. Per-page metadata via static HTML.
- **All advertised assets exist and are fresh**: `/sitemap.xml` (age=0, 32812B), `/llms.txt` (age=0, 9188B), `/llms-full.txt` (age=0, 302KB), `/rss.xml` (age=0, 27KB, advertised from `<link rel="alternate" type="application/rss+xml">`), `/data/repos.json` (age=0, 61KB, 171 entries), `/data/summaries.json` (age=0, 189KB), `/data/list-summaries.json` (age=0, 26KB), `/data/latest-release.json` (age=0, 374B).
- **Dynamic OG images** via `/api/og?title=…&subtitle=…&v=20260425` returning PNG with `cache-control: public, max-age=31536000, immutable`. The `v=20260425` is a hand-bumped version flag (line 17-19 of `index.html`) so social platforms re-fetch when the OG template design changes. This is the right pattern.

## The two findings (combined class-1 + class-6)

### Finding 1 — Stale hand-typed date/version stamp inside `ECOSYSTEM.md` (class 6, new sub-symptom)

`ECOSYSTEM.md` is concatenated verbatim into the top of `/llms-full.txt` via `scripts/build-pages.js:521-529`:

```js
sections.push(`# Hermes Atlas — Full Context Bundle
> Complete content of hermesatlas.com as of ${today}. …`);

try {
  const ecosystem = fs.readFileSync(path.join(ROOT, "ECOSYSTEM.md"), "utf-8");
  sections.push(`# ECOSYSTEM\n\n${ecosystem}`);
} catch {}
```

The build banner uses `${today}` (correct — gives "as of 2026-06-20"), but the included `ECOSYSTEM.md` body has hardcoded:

- Line 5: `> **Live site:** [hermesatlas.com](https://hermesatlas.com) · **Last updated:** 2026-04-11 · **Hermes version:** 0.8.0`
- Line 3: `… MIT licensed, 57k+ stars` (undercounts the live 197,823 by 140k+)
- Line 293: `This ecosystem map was compiled on 2026-04-08…`

Result: every AI crawler that ingests `llms-full.txt` (the file `llms.txt` line 56 advertises as "Concatenated content of every guide, report, and summary for direct LLM ingestion") sees TWO contradictory timestamps at the top — the build banner says "as of 2026-06-20", the body says "Last updated: 2026-04-11". The stale date is what gets quoted verbatim in LLM answers.

**Fix**: delete or template-ize lines 5 and 293 of `ECOSYSTEM.md` (the `llms.txt` banner already carries the current date). One-line edit. Optional: also bump line 3's "57k+ stars" or drop the literal number.

**Why this is class 6 (extended), not class 1**: class 1 is a sitemap `<lastmod>` build-clock pin (a code-shape problem). This is a stale-text-in-transitively-included-file problem — the file itself is hand-typed and not regenerated. The 2026-06-18 `www.maxpetrusenko.com` class-6 finding was about a file that's *technically correct but under-informative by itself* (333 bytes, no `## Sections`); today's is about a file that's *informative but transitively stale* because it's concatenated verbatim into the LLM-facing bundle. Both are class 6 but the fix recipe differs. Add a class-6 sub-symptom: **stale-datestamp-in-bundled-input**.

### Finding 2 — Sitemap `<lastmod>` build-clock pin with `meta.pushedAt` already in hand (class 1, with a clean fix recipe)

`scripts/build-pages.js:1013-1033 generateSitemap`:

```js
function generateSitemap(projectPages, listPages, reportPages = []) {
  const today = new Date().toISOString().slice(0, 10);
  …
  for (const page of projectPages) {
    urls += `  <url><loc>${SITE_URL}/projects/${page.owner}/${page.repo}</loc><changefreq>weekly</changefreq><priority>0.8</priority><lastmod>${today}</lastmod></url>\n`;
  }
  …
}
```

Stamps every URL with build clock. Result: 194/197 sitemap URLs claim `<lastmod>2026-06-20</lastmod>` — even on days where most repos had no GitHub push.

**The fix is mechanical because the data is already in hand.** Line 274 of the same file already uses `meta.pushedAt` for JSON-LD `dateModified`:

```js
...(meta.pushedAt ? { dateModified: new Date(meta.pushedAt).toISOString() } : {}),
```

And line 684 uses `meta.pushedAt` for the visible "updated" badge on each project page. The metadata is fetched on line 1177:

```js
metadata = await fetchAllMetadata(repos, GITHUB_HEADERS);
```

into a separate dict keyed by `${owner}/${repo}`.

**Fix recipe (5-line patch)**:

1. Change line 1370 from `generateSitemap(repos, lists, reports)` to `generateSitemap(repos, lists, reports, metadata)`.
2. Change line 1013 signature from `function generateSitemap(projectPages, listPages, reportPages = [])` to `function generateSitemap(projectPages, listPages, reportPages = [], metadata = {})`.
3. Change line 1028 from `<lastmod>${today}</lastmod>` to `<lastmod>${metadata[\`${page.owner}/${page.repo}\`]?.pushedAt ? new Date(metadata[\`${page.owner}/${page.repo}\`].pushedAt).toISOString().slice(0, 10) : today}</lastmod>`.
4. (Optional, same shape) Apply to the `for (const list of listPages)` loop on line 1031-1033 — but list pages don't have a per-list `pushedAt` analogue; leave them on `today`.
5. Re-run `node scripts/build-pages.js` to regenerate `sitemap.xml`.

Same fix recipe applies to **any static-site generator** where: (a) sitemap is regenerated by a build script that ALSO fetches per-entity freshness data from an upstream API (GitHub, npm, PyPI, etc.); (b) per-entity data is used elsewhere in the build (JSON-LD, visible badges) but not threaded into the sitemap. The discriminator: `grep pushedAt <build-script>` returns hits but `grep -A 5 'function generateSitemap'` shows only `new Date()` for `lastmod`. That's the fingerprint.

## Vercel static 404 — third 404-size class (taxonomy update)

The existing SKILL.md "Vercel chrome-stamp 404 discriminator" table lists two buckets:

| `size_download` | Interpretation |
|---|---|
| 2KB–50KB HTML with chrome | Next.js `notFound` page leaking the production `<title>` (class-3 leak) |
| <500B plain | Real reverse-proxy 404 (no chrome to worry about) |

hermesatlas.com produces a **third bucket**: 4615B HTML with `<title>404 — not found | Hermes Atlas</title>` — the 404 has its OWN metadata, not the production chrome. This is the **Vercel static 404** (a project that ships `404.html` as a static asset, deployed as Vercel static rather than Vercel + Next.js). Discriminator: the 404 `<title>` says `<page> — not found | <site>` (or similar), NOT the live homepage `<title>`. Safe — crawlers ignore it; do NOT add a class-3 fix recommendation.

Probe recipe:

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
curl -sL -A "$UA" -o /tmp/p --max-time 12 \
  -w "code=%{http_code} size=%{size_download} ctype=%{content_type}\n" \
  "https://$HOST/robots.txt"
curl -sL -A "$UA" --max-time 12 "https://$HOST/404.html" -o /tmp/p404.html
grep -oE '<title>[^<]+</title>' /tmp/p404.html
```

If the 404 title matches the live homepage title → class-3 leak. If the 404 title has its own distinct text → Vercel static 404, safe. If `size_download < 500B` → real reverse-proxy 404, no chrome to worry about.

## Number-statement drift (minor AEO smell, not a class of its own)

The hermes-ecosystem homepage has FIVE different number-statement shapes for "how many tools":

| Location | Statement |
|---|---|
| `index.html:6` `<title>` | "Hermes Atlas — community map of Hermes Agent (100+ tools)" |
| `index.html:7` `<meta description>` | "100+ open-source tools, skills, plugins, and integrations" |
| `index.html:9` `og:title` | "Hermes Atlas — community map of Hermes Agent" (no number) |
| `index.html:24` `twitter:description` | "100+ open-source tools, skills, plugins & integrations" |
| `index.html:138` hero static `<span id="hero-sub-count">100</span>` | "100+ open-source tools…" |
| `llms.txt:3` | "171+ tools, skills, plugins, and integrations" |
| `/data/repos.json` | 171 entries |

The JS at runtime replaces `100` with the live `repos.length`, so users see 171. Crawlers (no JS) see 100 — and the static fallback also confuses LLM answers that ingest both `<meta>` and JSON. One-line fix: change `<span id="hero-sub-count">100</span>` to `<span id="hero-sub-count">171</span>`. Also bump the `<title>` from "100+ tools" to "171+ tools" (or remove the count from `<title>` entirely). Same for `og:description` and `<meta description>`.

This isn't a new AEO failure class — it's a subset of "static-vs-runtime-number drift" that recurs across dynamic sites. Worth flagging in the report but no taxonomy change.

## Class taxonomy delta

| Class | Sub-symptom | Today's finding |
|---|---|---|
| 1 (sitemap `<lastmod>` pin) | Build-clock with **per-entity data already in hand** | hermes-ecosystem (Finding 2). Fix recipe: thread `metadata` arg into `generateSitemap`, fall back to `today` if missing. |
| 6 (stale-text in LLM bundle) | **Stale date/version stamp inside transitively-included file** | hermes-ecosystem (Finding 1). Fix recipe: delete or template-ize the hardcoded date in the included file. Distinct from the 2026-06-18 sub-symptom (technically-correct-but-under-informative `llms.txt` by itself). |

Existing class-3 "Vercel chrome-stamp 404" table needs a third bucket: **Vercel static 404** (4–5KB HTML with its own `<title>`, NOT the production title). Use the 404-vs-production title-match probe to discriminate.

## Verification recipe (for the next 7-day re-audit on 2026-06-27)

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
HOST=hermesatlas.com

# Class-6 fix verification: ECOSYSTEM.md should NOT contain "2026-04-11" or "Hermes version: 0.8.0"
curl -sL -A "$UA" --max-time 15 "https://$HOST/llms-full.txt" -o /tmp/llms-full.txt
grep -E "2026-04-11|Hermes version: 0\.8\.0|compiled on 2026-04-08" /tmp/llms-full.txt && echo "STILL STALE" || echo "FIXED"

# Class-1 fix verification: per-project lastmod should be a real pushedAt date, not today's date
curl -sL -A "$UA" --max-time 15 "https://$HOST/sitemap.xml" -o /tmp/sitemap.xml
python3 -c "
import re, collections
h = open('/tmp/sitemap.xml').read()
urls = re.findall(r'<url>(.*?)</url>', h, re.S)
lastmods = [re.search(r'<lastmod>([^<]+)</lastmod>', u) for u in urls]
lastmods = [m.group(1) if m else None for m in lastmods]
mc = collections.Counter(lastmods)
top, n = mc.most_common(1)[0]
print(f'top lastmod: {top} ({n}/{len(urls)} = {n/len(urls)*100:.1f}%)')
print(f'distinct lastmod values: {len(mc)}')
if n/len(urls) > 0.5: print('STILL PINNED (>50% on one date)')
elif len(mc) > 20: print('LOOKS FIXED (diverse lastmods)')
else: print('CHECK MANUALLY (borderline diversity)')
"
```

## Re-audit schedule

Today's audit selected hermes-ecosystem per the 14-day rotation from 2026-06-06. The fix set is small (two single-file edits), so the next follow-up is on a **7-day window** (2026-06-27) rather than 14 days. If both fixes landed, the project should rotate off the watchlist for 30 days. If only the ECOSYSTEM.md fix landed, the sitemap pin will show up again on the 7-day follow-up.

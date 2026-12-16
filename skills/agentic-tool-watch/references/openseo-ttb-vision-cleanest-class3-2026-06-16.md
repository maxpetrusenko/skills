# TTB Vision — cleanest class-3 exemplar (2026-06-16)

## Project
- `~/Desktop/Projects/oss/ttb-vision/` — MandeeTopicz/ttb-vision, Next.js 16 App Router + Geist + Tailwind + shadcn/ui + OpenAI GPT-4o
- Canonical URL: `https://ttb-vision.vercel.app/` (only public host; no custom domain declared; README advertises this URL)
- Last commit: 2026-05-18
- Sibling (NOT cross-audited, deferred): `https://cola-verify.vercel.app/` (fsyeddev/ttb-label, returns 200 8,983 B with the same missing-robots problem)

## Why this is the cleanest class-3 case in the run history

The 2026-06-12 socialagent.com reference introduced class 3 (empty `<head>` + chrome-stamp 404) with the discriminator: 2 KB–50 KB HTML with chrome = Next.js `notFound`. The 2026-06-14 raspisanie reference added the Vite-SPA variant with the discriminator: 79 B plain = alias not bound. TTB Vision (2026-06-16) is the **cleanest** class-3 exemplar for three reasons:

1. **No second host to diff against.** socialagent.com required diffing the canonical against the Vercel alias to detect the empty `<head>`. TTB Vision has only one host — the empty `<head>` lives on the canonical itself.
2. **The 404 has more SEO surface than the live home.** The Next.js `notFound` page renders with the layout's full chrome, including `<title>TTB Vision</title>`, the production `<meta name="description" content="AI-Powered Alcohol Label Verification — TTB Compliance Division">`, and `<meta name="robots" content="noindex">`. So a crawler hitting `/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`, `/manifest.json`, `/api/health`, or `/nonexistent` sees the brand description, while a crawler hitting `/` sees only `<title>TTB Vision</title>` + `<meta name="description">` and zero OG / Twitter / canonical / JSON-LD / robots meta.
3. **The discriminator-free probe is conclusive in a single curl.** `curl -A "$UA" -w "%{http_code} %{size_download}\n" https://ttb-vision.vercel.app/robots.txt` returns `404 8987 text/html` for every discovery path. Same 8,987 B for `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`, `/manifest.json`, `/api/health`. No need to compare against a custom-domain or a `www.` alias.

## Probe recipe (the one that worked, for reproducibility)

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
mkdir -p /tmp/atw-ttb
for path in / /robots.txt /sitemap.xml /llms.txt /llms-full.txt /manifest.json /api/health /submit /batch /queue /nonexistent; do
  curl -sL -A "$UA" -o /tmp/atw-ttb/probe.html -w "$path code=%{http_code} size=%{size_download} ctype=%{content_type}\n" --max-time 12 "https://ttb-vision.vercel.app$path"
done
```

Then a Python probe (write to a file first; see "shell-hygiene defaults" below):

```python
import re
h = open('/tmp/atw-ttb/probe.html', encoding='utf-8', errors='replace').read()
print('title:', re.findall(r'<title[^>]*>(.*?)</title>', h, re.S))
print('desc:', re.findall(r'<meta\s+name="description"\s+content="([^"]+)"', h))
print('canonical:', re.findall(r'rel="canonical"\s+href="([^"]+)"', h))
print('og:url:', re.findall(r'og:url"\s+content="([^"]+)"', h))
print('og:title:', re.findall(r'og:title"\s+content="([^"]+)"', h))
print('twitter:card:', re.findall(r'twitter:card"\s+content="([^"]+)"', h))
print('ld+json count:', h.count('application/ld+json'))
print('robots meta:', re.findall(r'<meta\s+name="robots"\s+content="([^"]+)"', h))
print('H1:', re.findall(r'<h1[^>]*>(.*?)</h1>', h, re.S))
print('emails visible:', set(re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', h)))
```

Expected output for the live homepage: `title=['TTB Vision']`, `desc=['AI-Powered Alcohol Label Verification — TTB Compliance Division']`, every other field empty.

Expected output for the 404 chrome: same `title` + `desc` list, plus `robots meta=['noindex']`, plus a second `<title>404: This page could not be found.</title>` in the body. The fact that the production description leaks onto the 404 is the canonical class-3 signal.

## Six-file PR recipe (Max can ship as one commit)

1. `app/layout.tsx` — expand the `metadata` export from `{ title, description }` to include `metadataBase`, `applicationName`, `keywords`, `alternates.canonical`, `openGraph { type, locale, url, siteName, title, description, images }`, `twitter { card, title, description, images }`, `robots { index, follow, googleBot }`. See the 2026-06-12 reference for the full template.
2. `app/submit/page.tsx` — add `export const metadata = { title: "Submit Label Application", description: "..." }`. Public, indexable.
3. `app/batch/page.tsx` — add per-page `metadata` for "Bulk Importer". Public, indexable.
4. `app/queue/page.tsx` — add `export const metadata = { title: "Verification Queue", robots: { index: false, follow: false } }`. Gated by `vercel-kv` API key, noindex.
5. `app/queue/[id]/page.tsx` — use `generateMetadata({ params })` returning `robots: { index: false, follow: false }`. Per-submission URL, noindex, nofollow.
6. `app/robots.ts`, `app/sitemap.ts`, `app/llms.txt/route.ts` — three small route handlers. The robots file should `disallow: ["/api/", "/queue"]` and reference the sitemap. The sitemap enumerates `/`, `/submit`, `/batch` only. The `llms.txt` returns a short AEO summary (project, what it does, canonical URL, public routes, the `disallow` list, a `## Contact` block — but this is a public tool, so use `support@<your-domain>` only if Max owns the contact, otherwise omit `## Contact` and let the brand speak through the public routes only).
7. `public/og-image.png` — 1200×630, showing the TTB Vision header + a single "Vendor → Queue → Agent" arrow diagram. Drop into `public/` and reference as `/og-image.png` in `openGraph.images` and `twitter.images`.

## Class-3 sub-symptom discrimination (add to the taxonomy)

Class 3 has two observed sub-symptoms on Max's portfolio + the public web. Both ship the same diagnostic pattern (zero `og:*`, zero `twitter:*`, zero `canonical`, zero `ld+json`, all discovery paths 404 with chrome-stamp), but the fix recipe differs based on whether `robots.txt` exists at all:

| Site | `robots.txt` status | Sub-symptom | Fix recipe |
|---|---|---|---|
| tantraStudio (2026-06-15) | 200 1.2 KB Content-Signals-only file (no `User-agent:` line, no `Sitemap:` directive) | Malformed | Overwrite the Content-Signals file with a real `app/robots.ts` returning `MetadataRoute.Robots` with proper `rules`, `sitemap`, and `host`. Also add `alternates.canonical` and `openGraph` to the layout. |
| ttb-vision (2026-06-16) | 404 (no file at all) | Missing | Create `app/robots.ts` from scratch with the same shape. Also add `alternates.canonical` and `openGraph` to the layout. |

If `robots.txt` is 200 with a Content-Signals-only body and **no `User-agent:` line**, recommend overwrite (not append). If `robots.txt` is 404 with a chrome-stamp body, recommend create from scratch. If `robots.txt` is 200 with a real `User-agent: *` body, the issue is the metadata, not robots — skip the robots file change.

## Pre-class-3 rotation pitfall (why the 06-16 run almost missed this)

The 2026-06-15 `state.json` `next_candidates` was `["bee", "chatbox", "SoundVista", "life-agent-os", "medium-social-distributor"]` per the original algorithm in the durable-state section ("candidates from Max's original list that aren't in the last 5 days of `history`"). All five are non-public (Bun/CLI tool, Electron desktop app, empty sandbox, brain/ops repo, scripts/CLI for getlate.dev), so the algorithm would have produced another 0-actionable day.

The field-tested fix is a `find` for `vercel.json` / `wrangler.toml` / `netlify.toml` across `~/Desktop/Projects/*/` (depth 3, excluding `node_modules` / `.next` / `.git`), then for each match read `package.json` `homepage` + `README.md` first-URL line + `.env.example` URL keys. This is the durable algorithm for `next_candidates` rotation; the original "Max's original list" path is kept as the tiebreaker for when the find returns zero matches.

Field-tested 2026-06-16: the find produced `oss/usable-saas` (Cloudflare), `oss/ttb-vision` (Vercel), `oss/ttb-label` (Vercel — sibling of ttb-vision, not selected to avoid double-audit), `maxpetrusenko.com/nextjs` (Cloudflare), and several `oss/*` sub-projects. The first viable, not-yet-audited, not-Max-owned-in-suspicious-way project was ttb-vision.

## When NOT to apply this fix recipe

- **The repo is not owned by Max.** TTB Vision's git remote is `MandeeTopicz/ttb-vision`, not `maxpetrusenko/*` or `petrusenkokv/*`. The fix recipe is conditional on Max's relationship with that org. If he is a contributor with merge rights, ship the PR. If he is a consumer, file an issue linking this report and the canonical AEO class-3 reference.
- **The project is a closed-source web app with no public source.** Like elorm_loops (2026-06-09), there is no `app/layout.tsx` to edit; the fix has to be coordinated with the vendor. Drop a daytime-ask note in the report.
- **The deployment is in a long-tail Vercel protection state.** If curl returns 401/403 (Cloudflare Access in front of preview deploys), the empty-`<head>` probe is inconclusive. Defer to a user-attended session.
- **The 404 chrome is correctly `noindex` AND the live homepage has the metadata.** Then the 404 chrome is doing its job, and the audit is a "site is healthy" report. Don't ship a fix for healthy sites.

## Cross-references
- 2026-06-12 socialagent.com — first class-3 exemplar with two-host diff
- 2026-06-14 raspisanie — Vite-SPA variant (79 B alias-not-bound discriminator)
- 2026-06-15 tantraStudio — same class, Content-Signals-only robots sub-symptom
- 2026-06-13 healthClaw — class 4 (Vercel hijacked by unrelated product), distinct from class 3

# Cloudflare Pages implicit fallback (AEO failure class 5)

**Class 5 in the AEO failure taxonomy.** Distinct from class 3 (chrome-stamp 404) and class 4 (Vercel-alias-hijack) because the failure status is **200**, not 404, and the body is a valid HTML page that crawlers cannot distinguish from a real answer.

## The pattern

A Cloudflare Pages static project with:

- `public/` containing real HTML files
- **no** `_redirects` and **no** `_headers` file in the project root or `public/`
- **no** `robots.txt`, `sitemap.xml`, `llms.txt`, `llms-full.txt`, or `manifest.json` in `public/`

…will return `200 text/html` with the directory's `index.html` body for **every** non-matching path. This is Cloudflare Pages' default implicit fallback behavior. The "Auto Rewrites to 404 page" feature that would change this to a 404 is opt-in and not enabled.

## Live evidence (2026-06-17, wiki.maxpetrusenko.com)

```
GET /robots.txt        → 200 text/html 1995B  (homepage body, just without CF challenge script)
GET /sitemap.xml       → 200 text/html 2914B  (= /)
GET /llms.txt          → 200 text/html 1995B  (= /)
GET /llms-full.txt     → 200 text/html 1995B  (= /)
GET /manifest.json     → 200 text/html 2914B  (= /)
GET /api/health        → 200 text/html 2914B  (= /)
GET /nonexistent.html  → 200 text/html 2914B  <title>Max Wiki</title>
GET /chinola/drone-research.html  → 200 74685B (real page — fallback only fires for non-matching paths)
```

Headers on the 200 looked healthy to status-based audit:
```
HTTP/2 200
content-type: text/html; charset=utf-8
x-content-type-options: nosniff
cache-control: public, max-age=14400, must-revalidate
cf-cache-status: EXPIRED
server: cloudflare
```

## Why this is worse than class 3 or class 4

1. **The 200 hides the issue from any HTTP-status-based audit.** A crawler or audit tool that just checks `curl -o /dev/null -w "%{http_code}"` will see 200 and report "healthy."
2. **The body is a valid HTML page with a valid `<title>` and valid links.** The bot has no signal that anything is wrong — it can read the page, follow the links, and conclude the site is just a one-page wiki.
3. **Every Cloudflare Pages site without `_redirects`/`_headers` is vulnerable.** This is the framework's default behavior, not a one-off typo.
4. **Cascade effect on AI crawlers.** ChatGPT, Perplexity, and Google AI Overviews that check `llms.txt` get the homepage back and treat the site as having *no* llms.txt — they won't quote it in answers.

## The 3-file fix recipe

`public/robots.txt` (so AI crawlers + Googlebot get a real 200 text/plain):
```
User-agent: *
Allow: /
Sitemap: https://<canonical-domain>/sitemap.xml
```

`public/sitemap.xml` (covers all currently-deployed files; bump on deploy):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://<canonical-domain>/</loc><priority>1.0</priority></url>
  <!-- one <url> per real public file -->
</urlset>
```

`public/llms.txt` (the AEO/citation layer):
```
# <canonical-domain>

<one-line description>.

## Pages
- <Title>: <full URL>
- <Title>: <full URL>

## Contact
- <name>, <email>
```

Once those three files exist, the implicit fallback stops matching `/robots.txt` etc. (because the file is now a real file), and the 2914B HTML 200 becomes:

- `200 text/plain` 100B for `robots.txt`
- `200 application/xml` for `sitemap.xml`
- `200 text/plain` for `llms.txt`

## Probe recipe (one curl per path is enough)

```bash
UA="Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)"
HOST="https://<canonical-domain>"
for p in "/" "/robots.txt" "/sitemap.xml" "/llms.txt" "/llms-full.txt" \
         "/manifest.json" "/api/health" "/nonexistent-page.html" \
         "/<real-file-from-sitemap>"; do
  url="$HOST$p"
  curl -sL -A "$UA" -o /tmp/atw-probe.html --max-time 12 \
    -w "$p code=%{http_code} size=%{size_download} ctype=%{content_type}\n" \
    "$url"
done
```

Conclusive class-5 evidence in one pass:
- All seven discovery paths return `200 text/html` with **identical body size** (1995B for some, 2914B for others — the 919B diff is the Cloudflare JS challenge script that gets injected only on first hits)
- The `<title>` of the discovery-path 200 matches the homepage `<title>`, confirming it's the implicit fallback
- Real file paths return their real `size_download` (e.g. 74685B for a 74KB page) — proving the implicit fallback only fires for non-matching paths

## Discriminator against class 3 (chrome-stamp 404)

| Symptom | Class 3 (2026-06-12 ttb-vision) | Class 5 (2026-06-17 wiki) |
|---|---|---|
| Status | `404` | `200` |
| Body size | 2KB–50KB HTML | 1.5KB–3KB HTML |
| `<title>` on 404 | "404: This page could not be found." + production title leak | Matches homepage `<title>` |
| Cause | Next.js `notFound` page rendered with layout chrome | Cloudflare Pages implicit fallback to `index.html` |
| Detection | `code=404` flags it | `code=200` hides it; only `size` + `<title>` match the home flags it |
| Fix | Per-page metadata in `app/layout.tsx` + route handlers | Add real `robots.txt`/`sitemap.xml`/`llms.txt` in `public/` |

## When to apply this probe

Any time a Cloudflare Pages project is audited and the candidate list includes discovery paths (`robots.txt`, `sitemap.xml`, `llms.txt`, `llms-full.txt`, `manifest.json`, `api/health`). The probe is cheap (7 curls, 12s timeout each) and the false-negative cost of skipping it is high (an entire site invisible to AI crawlers).

Field-tested 2026-06-17 on `wiki.maxpetrusenko.com` (Cloudflare Pages project `wiki-maxpetrusenko-com`, custom domain `wiki.maxpetrusenko.com`). Source under `manager/brain/shared/wiki-sites/wiki.maxpetrusenko.com/public/`.

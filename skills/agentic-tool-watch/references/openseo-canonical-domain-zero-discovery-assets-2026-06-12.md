# 2026-06-12 OpenSEO daily: socialagent.com — canonical-domain zero-discovery-assets + Vercel og:url hijack

Daily OpenSEO scan produced a new AEO failure class on `https://socialagent.com/` (the
canonical `og:url` advertised by `https://social-agent.vercel.app/`). This is a sibling
of the 2026-06-10 (`geo-analyzer.com` support-email split + stale `lastmod`) and
2026-06-11 (`social.maxpetrusenko.com` SMM Agent root-layout hijack) findings, but the
**simplest** of the three — and the easiest to miss because the page is *not* 404 and
*not* broken, it's just silent.

## Diagnosis at a glance

| Path | `https://socialagent.com/` (143KB) | `https://social-agent.vercel.app/` (15KB) |
|---|---|---|
| `/` | 200, no `<title>`, no `<meta description>`, no `og:*`, no canonical link, no `robots` meta, **0 ld+json blocks**, 1 H1, 8 H2s, visible body leaks `your@email.com` placeholder alongside real `support@socialagent.com` | 200, full metadata, `og:url=https://socialagent.com` |
| `/robots.txt` | 404 (28KB error body) | 404 (9.6KB Next.js `notFound` page stamped with the **production `<title>`** and `og:url`) |
| `/sitemap.xml` | 404 | 404 |
| `/llms.txt` | 404 | 404 |
| `/llms-full.txt` | 404 | 404 |
| `/api/health` | 404 | 404 |
| `/docs` | 200 (per /sitemap sampling) | 200 |
| `/manifest.json` | n/a | 200 (829B) |
| `/favicon.ico` | n/a | 200 (15KB) |

The `og:url` mismatch is the structural failure: the Vercel marketing page (which has
full metadata) advertises the canonical as `https://socialagent.com`, but that
canonical literally has no `<title>` and no `og:*`. Search engines and AI crawlers see
two hosts disagreeing about the brand — the simplest "which is real?" failure mode.

The Vercel 404 stamp is the second structural failure: Next.js's default `notFound`
page in App Router renders with the layout's full metadata (because the layout's
`<head>` is shared). So every bot that hits `/robots.txt` or `/sitemap.xml` on the
Vercel alias gets a 9.6KB response body stamped with `<title>SocialAgent - AI-Powered
Social Media Management</title>` and `<meta property="og:url" content="https://socialagent.com">`
— *the same chrome the homepage ships*. That makes the Vercel 404s look like content
to the crawlers instead of infrastructure gaps, and makes the brand leak the wrong
canonical URL on every probe.

## Why the canonical has no metadata

The `social-agent` repo in `~/Desktop/Projects/` is **backend-only**:

- `package.json`: `better-sqlite3` + `node-cron`, scripts `dev/build/start` only, no
  `next.config.*`, no `app/` directory.
- `README.md` literally says: *"Keep the website on Cloudflare Pages and let it read
  status from this service instead of owning the scheduling logic itself."*
- The Vercel alias is a Next.js app (per `/_next/static/...` and `next-size-adjust`),
  but the source for that Next.js app is **not** in this clone. The `git remote -v`
  points to `maxpetrusenko/social-agent` on GitHub — that repo is just the backend.
- `socialagent.com` is a 143KB landing page (much larger than the 15KB Vercel
  mirror) — likely the real production target with the Vercel URL as a stale mirror
  or preview.

**Daytime ask for Max:** where does the `socialagent.com` Next.js source live? Without
it, the fix is gated on Max's reply. A simple `dig +short socialagent.com CNAME` would
also confirm whether Max owns the canonical.

## Probes that caught it (recipes for future runs)

1. **Empty-`<head>` probe.** After `curl -sL -A '<real UA>' -o /tmp/p.html
   https://socialagent.com/`, run:
   ```python
   import re
   h = open('/tmp/p.html', encoding='utf-8', errors='replace').read()
   print('title:', re.findall(r'<title>(.*?)</title>', h, re.S)[:1])
   print('desc:', re.findall(r'<meta\s+name="description"\s+content="([^"]+)"', h)[:1])
   print('canonical:', re.findall(r'rel="canonical"\s+href="([^"]+)"', h)[:1])
   print('og:url:', re.findall(r'og:url"\s+content="([^"]+)"', h)[:1])
   print('ld+json:', h.count('application/ld+json'))
   print('robots meta:', re.findall(r'<meta\s+name="robots"\s+content="([^"]+)"', h)[:3])
   print('H1:', re.findall(r'<h1[^>]*>(.*?)</h1>', h, re.S)[:2])
   print('emails visible:', set(re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', h)))
   ```
   **Default for any daily OpenSEO scan: always run this against the canonical and
   every alternate host (www, vercel alias, custom domain).** A zero-length list on
   any of `title/desc/canonical/og:url/ld+json` is a same-day AEO red flag.

2. **Vercel 404 chrome stamp probe.** When the candidate is a Vercel deployment,
   the discovery paths (`/robots.txt`, `/sitemap.xml`, `/llms.txt`,
   `/llms-full.txt`, `/api/health`) return the Next.js `notFound` page rendered
   with the layout chrome — typically 9.6KB, not 0B and not a hard 404 from a real
   server. Probe:
   ```bash
   curl -sL -A "$UA" -o /tmp/p --max-time 12 \
     -w "code=%{http_code} size=%{size_download} ctype=%{content_type}\n" \
     "$HOST/robots.txt"
   ```
   - If `size_download` is between **2KB and 50KB** *and* `content_type` is
     `text/html; charset=utf-8`, you got the chrome-stamped 404. Run the empty-`<head>`
     probe against it and check whether the `<title>` matches the live homepage —
     if yes, the layout is leaking brand to every crawler.
   - If `size_download` is <500B, you got a real 404 from a reverse proxy and
     there's no chrome stamp.
   - If `code=200`, you got a real file (good — `manifest.json`, `favicon.ico`,
     and explicit static assets usually 200 even when discovery paths 404).

3. **Email placeholder / typo probe.** A visible-body email scan that returns
   any of `your@email.com`, `you@example.com`, `noreply@example.com`, `test@test.com`,
   `foo@bar.com`, `email@email.com` is an AEO smell — template defaults. Always
   cross-reference with the same email in any JSON-LD block (`ld+json` keys
   `email`, `contactPoint`, `url`) and in any `llms.txt` `## Contact` section. A
   visible-body placeholder next to a real address (e.g.
   `support@socialagent.com` + `your@email.com`) is the worst case: crawlers
   treat both as authoritative.

4. **Backend-only repo signal.** If the local `~/Desktop/Projects/<name>/` repo
   has:
   - `better-sqlite3` / `node-cron` / `pg-boss` / no `next.config.*` / no `app/`
     / no `pages/`
   - README that says "the website is on Cloudflare Pages" or "the marketing
     site lives elsewhere"
   - Vite / Express / Fastify / Hono scripts
   - But the public URL is a Vercel/Next.js deployment (`/_next/static/...` in HTML)
   
   then **the marketing source is not in this repo.** Drop a note in the report
   like *"Next.js source is not in this clone — daytime ask for Max: where does
   the <canonical> Next.js source live?"* before recommending file-path fixes
   that can't land without the source.

## Recommended fix (3 small files, no schema rewrite)

1. **`app/robots.ts`** in the Next.js source for `socialagent.com`:
   ```ts
   import type { MetadataRoute } from 'next'
   export default function robots(): MetadataRoute.Robots {
     return {
       rules: [
         { userAgent: '*', allow: '/' },
         { userAgent: 'GPTBot', allow: '/' },
         { userAgent: 'ClaudeBot', allow: '/' },
         { userAgent: 'PerplexityBot', allow: '/' },
       ],
       sitemap: 'https://socialagent.com/sitemap.xml',
     }
   }
   ```
2. **`app/sitemap.ts`** listing `/`, `/docs`, and any `/blog`/`/changelog` routes.
3. **`app/llms.txt/route.ts`** (a 12-line static text route) so AI search engines
   stop getting a Next.js 404.

And in the layout, **flip `og:url` to whichever host is actually canonical** (or
drop it to `/` so the URL the crawler is on becomes the canonical by default).
Don't advertise a host you don't ship.

## Mini SSH unreachable — what to record in state

The Mac mini (`ssh maxsmacmini@maxiclaw.local`) returned `Could not resolve
hostname` across **four** hostnames: `.local`, `.lan`, `.home`, and bare
`maxsmacmini`. Per the procedure, fall back to local clone + public HTTP probes
and write the failure into `~/.hermes/state/openseo-daily/state.json`
under `remote_ok: false` and a clear `remote_error` string. Do not silently retry
or use a different user — the failure is the durable signal that the
orchestrator-to-mini lane is broken and a daytime user is needed to fix
networking (or provide a static IP / Tailscale hostname). The next session reads
`remote_ok` from state and decides whether to fall back automatically again.

## Rotation hygiene

`~/.hermes/state/openseo-daily/state.json` already carries `history` (per-day
audit record) and `next_candidates` (a small list Max wrote). The 2026-06-12 run
showed the `next_candidates` list was stale: it still contained `social.maxpetrusenko.com`
(just audited 6/11) and missed `social-agent`, `tantraStudio`, `bee`, etc. —
siblings of recently-changed repos that were never on the list. Default for the
state update on each run:

- Append the today's entry to `history` (one entry per date, dedupe on date).
- Refresh `next_candidates` to: candidates from Max's original list that **aren't
  in the last 5 days of history**, plus recently-changed repos with web markers
  that haven't been audited yet (find via `git log --since='14 days ago'` on
  `~/Desktop/Projects/*/`). Cap at 5.
- Keep a one-line `sibling_discovery` note in `last_result` when a known-broken
  project is encountered again (e.g. `healthclaw.vercel.app` now serves
  `peptide-stack` — same Vercel hijack pattern as 2026-06-11's
  `careparse.com`/`smmagent.app` reports).

## AEO failure class taxonomy (working list)

Three classes of AEO failure observed in 8 days of daily scans. Add to this
list when a new one appears so the next session can spot it from a single
sentence:

1. **Sitemap `<lastmod>` build-time pinning + multi-source email split**
   (2026-06-10, `geo-analyzer.com`). Tells: 15 colliding timestamps in
   `<lastmod>`, `support@` in body differs from `llms.txt` `## Contact` and
   from JSON-LD. Fix: drop the `T00:00:00.000Z` round-trip, expose real
   per-page `publishedAt`, and add a `llms.txt`.
2. **Root-layout hardcoded brand / cross-domain `og:url` hijack**
   (2026-06-11, `social.maxpetrusenko.com`/`smmagent.app`, and now also
   `careparse.com`/`healthclaw.vercel.app`). Tells: visible body says brand
   A, `<meta property="og:url">` says brand B's host, `<meta property="og:site_name">`
   says brand B. Fix: host-aware `metadataBase` in root layout.
3. **Canonical-domain zero-discovery-assets + Vercel chrome-stamp 404**
   (2026-06-12, `socialagent.com` / `social-agent.vercel.app`). Tells: 200 page
   with literally empty `<head>`, discovery paths return Next.js `notFound`
   rendered with the layout's full chrome. Fix: `app/robots.ts` +
   `app/sitemap.ts` + `app/llms.txt/route.ts` + flip `og:url` to the host
   you actually ship. **A Vite-SPA variant appeared 2026-06-14** on
   `raspisanie`/`raspisanie.vercel.app`: static `client/index.html` (copied
   byte-for-byte to `dist/public/index.html` on Vite build) ships with an
   empty `<head>`; `client/public/` has zero discovery assets; Vercel alias
   is **not bound** (`VERCEL_URL=""` in `.vercel/.env.production.local`; probe
   shows `404 79B text/plain`, not the 2KB–50KB Next.js chrome-stamp).
   Discriminator: 79B plain = alias not bound (Vite variant); 2KB–50KB HTML
   with chrome = Next.js `notFound` (this variant). Fix: 13-line meta block
   in `client/index.html` + drop plain text files in `client/public/` — no
   plugin, no React refactor, no `app/robots.ts`. Full evidence and reuse
   recipe in `references/openseo-vite-spa-empty-head-zero-discovery-2026-06-14.md`.

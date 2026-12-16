# tantraStudio 6-day re-audit (2026-06-21) — HEAD-vs-GET on `/robots.txt` and 6-day zero-uptake cadence

> Note (2026-10-21): the audited host was retired 2026-09-11 (NXDOMAIN). For re-audits use https://app.tantrastudio.app (app) and https://tantrastudio.app (public site).

## TL;DR

Two findings from the 2026-06-21 daily OpenSEO re-audit of `<old-studio-host>` (tantraStudio, Next.js App Router on Vercel):

1. **`curl -sI` (HEAD) on `/robots.txt` returns 404 even though `curl -sL` (GET) returns 200 with the actual Content-Signals file body.** Vercel's edge layer HEAD-requests the static-asset table, while `proxy.ts` / middleware-rewritten paths are only served on GET. This false-positives the discovery-path check and would lead an audit to recommend "create the file from scratch" when the file is actually present. See "Vercel/Next.js: `curl -sI` on `/robots.txt` can false-positive 404 — always probe with GET" in the SKILL body for the probe recipe update.

2. **The 2026-06-15 fix recipe has had zero uptake in 6 days.** Last commit on the repo is `2026-04-28 docs: outline auth landing flow` (8 weeks stale on the AEO surface); auth-flow work continues to land weekly but the marketing/crawler surface is unmaintained. The 7d re-audit window is the right cadence to detect either a fix landing or a sustained zero-uptake pattern.

## Probe transcript (2026-06-21 ~09:19 EDT)

Live canonical: `https://<old-studio-host>/`

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'

# HEAD on /robots.txt — false-positive 404
curl -sI -A "$UA" --max-time 12 "https://<old-studio-host>/robots.txt"
# HTTP/2 404

# GET on /robots.txt — actual file
curl -sL -A "$UA" --max-time 15 -w "code=%{http_code} size=%{size_download} ctype=%{content_type}\n" \
  "https://<old-studio-host>/robots.txt" -o /tmp/atw-tantra-robots-v2
# code=200 size=1248 ctype=text/plain; charset=utf-8

# Body: Content-Signals file, no User-agent: line, no Sitemap: directive
head -20 /tmp/atw-tantra-robots-v2
# # As a condition of accessing this website, you agree to abide by the following
# # content signals:
# ...

# HEAD on /sitemap.xml — chrome-stamped 404
curl -sI -A "$UA" --max-time 12 "https://<old-studio-host>/sitemap.xml"
# HTTP/2 404  (no body, no x-nextjs-cache: HIT)

# GET on /sitemap.xml — actual chrome-stamped 404 page
curl -sL -A "$UA" --max-time 15 -w "code=%{http_code} size=%{size_download} ctype=%{content_type}\n" \
  "https://<old-studio-host>/sitemap.xml" -o /tmp/atw-tantra-sitemap-v2
# code=404 size=10142 ctype=text/html; charset=utf-8

# Body title: matches production <title> = class-3 chrome-stamp leak
grep -oE '<title>[^<]+</title>' /tmp/atw-tantra-sitemap-v2
# <title>Tantra Studio</title>     (production title stamped on 404 page)
```

Empty-`<head>` probe on `/` (GET, real Mozilla UA):

- `og:url`: `[]` (missing)
- `og:title`: `[]` (missing)
- `og:description`: `[]` (missing)
- `og:image`: `[]` (missing)
- `og:site_name`: `[]` (missing)
- `twitter:card`: `[]` (missing)
- `twitter:title`: `[]` (missing)
- `canonical: []` (missing)
- `ld+json count: 0` (zero JSON-LD blocks on the homepage)
- `H1 count: 1` (healthy: "Practitioner studio")

Repo evidence (from `/Users/maxpetrusenko/Desktop/Projects/tantraStudio/`):

- `app/layout.tsx:24-31` — exports `metadata: { title: "Tantra Studio", description: "...", icons: {...} }` with **no `alternates.canonical`, no `openGraph`, no `twitter`, no `MetadataRoute.Robots`**
- `app/` — no `robots.ts`, no `sitemap.ts`, no `llms.txt/route.ts`
- `proxy.ts` — no robots/sitemap rewrite (so the Content-Signals robots file is shipped from another source, possibly a Vercel-level default or a build-time copy)
- `next.config.ts` — no robots/sitemap rewrite
- `public/` — only `favicon.svg` + `apple-touch-icon.svg`
- `git log` last 5 commits (all 2026-04-28): `docs: outline auth landing flow`, `feat: open open practitioner signup`, `fix: join auth users during session lookup`, `fix: redirect denied auth callbacks`, `fix: redirect stalled auth checks` — all auth-flow work, **zero AEO/SEO work**
- 7-day commit window: 0 commits

## Why this matters for the cron

**HEAD false-positive on Vercel + Next.js App Router:** if the daily OpenSEO scan relied on `curl -sI` alone for the discovery-path check, it would report tantraStudio as "missing robots.txt" (chrome-stamped 404) and recommend the **ttb-vision** sub-symptom fix (create `app/robots.ts` from scratch) instead of the **tantraStudio** sub-symptom fix (overwrite the existing Content-Signals file with a real `app/robots.ts`). Both fixes happen to land in the same 6-file PR, but the rationale differs: tantraStudio has a file already, just a malformed one. The discriminator matters for the "Why today?" section of the report.

**6-day zero-uptake cadence:** the 2026-06-15 audit recipe has been sitting in `state.json` for 6 days with zero AEO-related commits landing. The next tantraStudio re-audit is due 2026-06-28 (7d follow-up). If by then no `app/robots.ts`, `app/sitemap.ts`, `app/llms.txt/route.ts`, or `alternates.canonical` / `openGraph` / `twitter` has been added to `app/layout.tsx`, the cron should consider either (a) extending the window another 7 days, or (b) flagging the deprioritization in a daytime-ask note so the cron can stop re-auditing on the 7d cadence and switch to monthly. The default is to extend; the daytime-ask is the daytime-attended path.

## Best fix (unchanged from 06-15)

Overwrite the Content-Signals `/robots.txt` with a real `app/robots.ts` returning `MetadataRoute.Robots`, extend `app/layout.tsx` `metadata` with `alternates.canonical` + `openGraph` + `twitter`, add `app/sitemap.ts` + `app/llms.txt/route.ts`, plus per-page `metadata` on `/practitioners` and per-page `metadata.robots.noindex` on `/login` and `/api/admin`. ~50 lines across 6 files, no dependency changes, no schema migrations, byte-identical recipe to the 2026-06-16 ttb-vision cleanest class-3 fix.

```ts
// app/layout.tsx (extend existing metadata export at lines 24-31)
export const metadata: Metadata = {
  title: "Tantra Studio",
  description: "Approval-first WhatsApp, booking, payment, and practitioner admin.",
  alternates: { canonical: "https://<old-studio-host>/" },
  openGraph: {
    type: "website",
    url: "https://<old-studio-host>/",
    siteName: "Tantra Studio",
    title: "Tantra Studio — practitioner studio",
    description: "Approval-first WhatsApp, booking, payment, and practitioner admin.",
  },
  twitter: {
    card: "summary_large_image",
    title: "Tantra Studio — practitioner studio",
    description: "Approval-first WhatsApp, booking, payment, and practitioner admin.",
  },
  robots: { index: true, follow: true },
  icons: { icon: "/favicon.svg", apple: "/apple-touch-icon.svg" },
};
```

```ts
// app/robots.ts (new, overwrite the Content-Signals version)
import type { MetadataRoute } from "next";
export default function robots(): MetadataRoute.Robots {
  return {
    rules: [{ userAgent: "*", allow: "/" }],
    sitemap: "https://<old-studio-host>/sitemap.xml",
    host: "https://<old-studio-host>/",
  };
}
```

```ts
// app/sitemap.ts (new)
import type { MetadataRoute } from "next";
export default function sitemap(): MetadataRoute.Sitemap {
  const base = "https://<old-studio-host>";
  const now = new Date();
  return [
    { url: `${base}/`, lastModified: now, changeFrequency: "weekly", priority: 1.0 },
    { url: `${base}/practitioners`, lastModified: now, changeFrequency: "weekly", priority: 0.8 },
  ];
}
```

Plus `app/llms.txt/route.ts` (10 lines, see 06-16 reference), `/practitioners` page-level `metadata`, and `/api/admin` + `/login` page-level `metadata.robots.noindex`.

## When to read this

- When the daily OpenSEO scan's `curl -sI` probe on a Vercel + Next.js App Router site returns 404 for `/robots.txt` (or any middleware-served path).
- When the class-3 sub-symptom discrimination in the SKILL body points to tantraStudio-shaped patterns (Content-Signals robots, single canonical host, no `app/robots.ts`).
- When designing the next re-audit cadence for a site where the 7-day follow-up window produced zero uptake.
- When the cron is choosing between HEAD (response-headers-only) and GET (body + response-headers) probes for the discovery-path check.

# OpenSEO daily follow-up: tantraStudio Content-Signals robots unchanged (2026-06-28)

> Note (2026-10-21): the audited host was retired 2026-09-11 (NXDOMAIN). For re-audits use https://app.tantrastudio.app (app) and https://tantrastudio.app (public site).

## Context

Daily OpenSEO project-value scan re-audited `tantraStudio` / `https://<old-studio-host>/` after the 2026-06-21 finding that Vercel + Next.js can return different HEAD vs GET results for discovery assets.

Source repo inspected read-only:

- `/Users/maxpetrusenko/Desktop/Projects/tantraStudio/`
- Remote: `https://github.com/maxpetrusenko/TantraStudio.git`
- Public URL evidence from `.env.example:6`: `APP_URL=https://<old-studio-host>`

OpenSEO/DataForSEO paid path was not used because no `DATAFORSEO_API_KEY` was available locally or via Doppler `api_keys/dev`.

## Probe results

Public HTTP probes with UA `Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)`:

- `/` → `200`, `9745B`, `text/html`; title `Tantra Studio`, description present, H1 `Practitioner studio`.
- `/robots.txt` GET → `200`, `1248B`, `text/plain`; **Content-Signals-only body**, no `User-agent:` and no `Sitemap:`.
- `/robots.txt` HEAD → `404`; confirms the Vercel/Next HEAD-vs-GET mismatch. Do not diagnose this as “robots missing” from HEAD alone.
- `/sitemap.xml` → `404`, `10142B`, chrome-stamped Next.js `notFound` page with production title/description.
- `/llms.txt` → `404`, `9223B`, chrome-stamped Next.js `notFound` page.
- `/llms-full.txt` → `404`, `9223B`, chrome-stamped Next.js `notFound` page.
- `/manifest.json` → `404`, `10142B`, chrome-stamped Next.js `notFound` page.
- `/api/status` → `200`, `416B`, service live.

Homepage metadata parse:

- `title`: `Tantra Studio`
- `description`: `Approval-first WhatsApp, booking, payment, and practitioner admin.`
- `canonical`: missing
- `og:*`: 0
- `twitter:*`: 0
- `ld+json`: 0
- placeholder emails: none found

Repo evidence:

- `app/layout.tsx:24-31` contains only `title`, `description`, and icons.
- No `app/robots.ts`.
- No `app/sitemap.ts`.
- No `app/llms.txt/route.ts`.
- `proxy.ts` matcher covers protected app routes only; it is not serving discovery assets.

## Classification

No new AEO class. This is the class-3 malformed-robots sub-symptom, unchanged after the earlier audit:

- robots exists on GET, but is not a valid robots file.
- sitemap and llms paths are missing and leak production chrome through Next.js 404s.
- homepage has basic title/description but lacks canonical/social/schema metadata.

## Best fix recipe

Patch the source, then deploy and re-probe:

1. Expand `app/layout.tsx` metadata:
   - `metadataBase: new URL("https://<old-studio-host>")`
   - canonical alternates for `/`
   - OpenGraph title/description/url/siteName/type
   - Twitter card/title/description
   - JSON-LD `SoftwareApplication` or `LocalBusiness`/`WebApplication` depending on desired public positioning
2. Add `app/robots.ts` returning `MetadataRoute.Robots`:
   - `rules: { userAgent: "*", allow: ["/", "/book", "/invite", "/services/", "/practitioners/"] }`
   - disallow protected/private surfaces if needed (`/dashboard`, `/clients`, `/inbox`, `/settings`, etc.)
   - `sitemap: "https://<old-studio-host>/sitemap.xml"`
   - `host: "https://<old-studio-host>"`
3. Add `app/sitemap.ts` for public routes only:
   - `/`
   - `/book`
   - `/invite` if it is intentionally public
   - public practitioner/service pages only if they are crawlable without auth
4. Add `app/llms.txt/route.ts` with a compact summary of:
   - product purpose
   - public routes
   - what agents/crawlers should cite
   - contact/owner only if intentionally public

## Verification after deploy

Run GET, not HEAD, for discovery paths:

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
for path in / /robots.txt /sitemap.xml /llms.txt /llms-full.txt; do
  curl -sL -A "$UA" -o /tmp/tantra-${path//\//-}.body \
    -w "$path code=%{http_code} size=%{size_download} ctype=%{content_type}\n" \
    "https://<old-studio-host>$path"
done
```

Expected pass:

- `/robots.txt` GET is `200 text/plain` and contains `User-agent:` + `Sitemap:`.
- `/sitemap.xml` is `200` XML with public URLs only.
- `/llms.txt` is `200 text/plain` with useful public guidance.
- 404 probes no longer matter for those discovery paths because the assets exist.

## Reporting note

When this project appears in `next_candidates`, keep it on a 7-day follow-up cadence until the malformed robots + missing discovery assets are fixed. If unchanged, report “class-3 malformed-robots sub-symptom still unchanged” rather than rediscovering it as a new class.

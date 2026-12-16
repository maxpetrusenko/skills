# New-domain zero-index evidence — tantrastudio.app (2026-08-07)

## Context

- Domain born 2026-08-06 (Cloudflare Registrar), site deployed to CF Pages project `tantra-studio` (custom domain tantrastudio.app) starting 2026-08-05.
- Plan step still unchecked at audit time: `docs/plans/plan-tantra-indexed-site.md` line 84: "GSC: add property (domain), verify via DNS TXT" + line 85-86 "Submit sitemap; URL Inspect home + /approach + /about + /faq; request indexing (≤10/day)".

## Probes run (all showed ZERO index)

| Probe | Command | Result |
|---|---|---|
| DDG site: | `scrapling extract get "https://html.duckduckgo.com/html/?q=site%3Atantrastudio.app"` | "No results found for **site:tantrastudio.app**" (clean, no CAPTCHA) |
| DDG site: old host | same with `site:tantra-studio.pages.dev` | 0 matches |
| Brave plain | `curl https://api.search.brave.com/res/v1/web/search?q=tantrastudio.app` | 10 results, NONE are tantrastudio.app (only other tantra studios: apkpure, blogspot, thetantrastudio.com, etc.) |
| Brave site: | same with `q=site:tantrastudio.app` | 0 results |
| Bing via scrapling | `scrapling extract get "https://www.bing.com/search?q=site%3Atantrastudio.app"` | 296-byte JS shell — not usable for index checks |

## Healthy discovery surface (so the fix is NOT site edits)

- robots.txt: 200, 123B, `Allow: /` + both sitemaps referenced.
- sitemap.xml: 200, 3223B, 24 URLs all `<loc>` rooted at tantrastudio.app (home, approach, sessions, 4 session detail pages, modalities, research, referral, faq, about, inquiry, privacy, 10 blog posts, blog index).
- sitemap-images.xml: 200 (blog post images).
- Homepage JSON-LD: 3 valid blocks — ProfessionalService (+serviceType), Organization (+logo, +contactPoint with +1-954-275-9666), WebSite (+SearchAction → /inquiry?q=).
- Session detail pages: Service + Offer JSON-LD with price/currency ($222 / $400 USD).
- llms.txt: 200, present. WAS STALE (see below).

## llms.txt staleness finding

After the site added prices and 4 session detail pages (round 2 redesign), `site/llms.txt` still said:
`... No prices listed; inquiries by WhatsApp only.` and the Core pages list missed all 4 `/sessions/*` pages.
Fixed in `site/llms.txt` (summary + 4 new bullets with "From $222 / From $400"). Redeploy = `wrangler pages deploy . --project-name=tantra-studio --branch=main`.

## Expected timeline (from Max's own research doc)

`docs/research-tantra-seo-indexing.md` lines 145-149:
- URL Inspection request → indexed: 2–10 days (typically 2–5).
- New site, no manual request: 3–4 weeks (small site).
- Practical sequence: Verify GSC → submit sitemap → URL Inspect homepage + 3 inner pages → request indexing → wait 2–5 days → check Coverage.

## Unblocking action (needs Max)

1. GSC domain property for tantrastudio.app (DNS TXT verify — one record on Cloudflare DNS).
2. Submit `https://tantrastudio.app/sitemap.xml`.
3. URL Inspect: `/`, `/sessions`, `/approach`, `/faq` → Request Indexing (≤10/day).
4. Optionally remind in 2–5 days to check Coverage.

## GSC access on this machine

- `gws` CLI (google-workspace skill) does NOT have webmasters/Search Console API in its enabled APIs — no GSC automation available; the OAuth step must be done by Max in a foreground browser session.
- `DATAFORSEO_API_KEY` absent → OpenSEO status = `blocked-no-key` (per seo-geo-discovery-audit operating posture).

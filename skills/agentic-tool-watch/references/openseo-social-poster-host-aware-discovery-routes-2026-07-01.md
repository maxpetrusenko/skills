# OpenSEO daily: multidomain Next.js app with host-aware metadata but product-host discovery routes (2026-07-01)

## Context

Daily OpenSEO project-value scan audited `social-poster` locally because the Mac mini SSH target `maxiclaw.local` was unresolved. This was a read-only static audit of:

- `https://clawposter.app`
- `https://smmagent.app`
- `https://smmclaw.app`
- `https://social.maxpetrusenko.com`

OpenSEO/DataForSEO status: `DATAFORSEO_API_KEY` existed locally/Doppler, but paid execution was correctly held because neither `OPENSEO_DAILY_ALLOW_PAID=1` nor `OPENSEO_DAILY_MAX_COST_CENTS` was set.

## Finding

The app had already fixed the earlier root-layout multidomain metadata hijack: public marketing homepages self-canonicalized correctly.

Examples:

- `https://smmagent.app/` returned 200 with title/canonical/OG pointing to `smmagent.app`.
- `https://smmclaw.app/` returned 200 with title/canonical/OG pointing to `smmclaw.app`.

But discovery routes were still product-host-only:

- `https://smmagent.app/sitemap.xml` returned a sitemap whose sample/root URLs were `https://clawposter.app/...` plus `https://social.maxpetrusenko.com/docs`.
- `https://smmagent.app/robots.txt` advertised `Sitemap: https://clawposter.app/sitemap.xml`.
- `https://smmclaw.app/sitemap.xml` and `/robots.txt` showed the same mismatch.
- `/llms.txt` and `/llms-full.txt` returned 404 HTML on all public hosts.

Repo evidence:

- `src/lib/site-domains.ts` declared three canonical public marketing hosts: `clawposter.app`, `smmclaw.app`, `smmagent.app`.
- `src/app/robots.ts` imported/used `getProductCanonicalUrl` for the sitemap URL.
- `src/app/sitemap.ts` built product/blog URLs with `getProductCanonicalUrl` regardless of request host.

## Class-level lesson

For multidomain Next.js apps, do not stop after checking homepage metadata. A site can have host-aware `generateMetadata()` while `robots.ts`, `sitemap.ts`, and `llms.txt` remain hardcoded to the default/product host.

Default probe set for every host in `CANONICAL_PUBLIC_HOSTS` / domain constants:

1. Fetch `/` and verify `title`, `canonical`, `og:url`, and `og:site_name` match the requested host/brand.
2. Fetch `/robots.txt` and verify `Sitemap:` points to that host's intended sitemap, not the default product host.
3. Fetch `/sitemap.xml` and count/sampling-check `<loc>` hostnames. Mixed hostnames are allowed only when intentional and documented (e.g. app docs under an app host); otherwise it is an entity-clarity smell.
4. Fetch `/llms.txt` and `/llms-full.txt`; if they 404, recommend a minimal host-aware AI guidance route after the robots/sitemap fix.

## Fix shape

Best fix recommendation for `social-poster`:

- Change `src/app/robots.ts` and `src/app/sitemap.ts` to derive the current public host from request headers or split into explicit per-host route handlers.
- Ensure `smmagent.app` and `smmclaw.app` expose their own robots/sitemap discovery surfaces instead of forwarding AI crawlers to `clawposter.app`.
- Add minimal `src/app/llms.txt/route.ts` and `src/app/llms-full.txt/route.ts` for the three public marketing hosts.

## State hygiene

The run wrote:

- Report: `~/.hermes/state/openseo-daily/reports/2026-07-01.md`
- State `best_fix_type`: `multidomain_discovery_routes_hardcoded_to_product_host_plus_missing_llms`

No new AEO failure class: this is a re-audit variant of the prior social-poster multidomain issue where homepage metadata is fixed but discovery routes remain hardcoded to the product host.

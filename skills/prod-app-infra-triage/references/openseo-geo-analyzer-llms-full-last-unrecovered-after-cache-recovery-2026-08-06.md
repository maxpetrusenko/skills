# OpenSEO daily fallback: geo-analyzer.com — llms-full.txt last unrecovered asset after cache recovery (2026-08-06)

Daily OpenSEO fallback follow-up to the class-7 Netlify Durable-cache recovery (2026-06-19) and the
post-recovery contact split (2026-07-03). Audit was live-HTTP only: repo dir is stat-visible on the
orchestrator but listing still `Operation not permitted` (TCC), and the repo is absent on the mini.

## Live state (GET, HermesOpenSEODaily UA)
- `/robots.txt` 200 (448B) — **healthy**: real `User-agent:*` Allow/Disallow, GPTBot/CCBot/Anthropic/Perplexity allowed, Host + Sitemap lines. Class-7 recovery confirmed landed.
- `/sitemap.xml` 200 (26,740B) — 143 URLs; blog lastmods per-page; 22 URLs pinned to build-clock `2026-07-05T01:21:06.695Z` (15.4% concentration — minor class-1 smell, low priority).
- `/llms.txt` 200 (20,693B) — rich; `## Contact: leramuradyan@gmail.com`.
- `/llms-full.txt` **404 (19,266B) chrome-stamp** — carries BOTH production `<title>GeoAnalyzer – AI AEO GEO SEO Visibility Audit Tool</title>` AND `404: This page could not be found.` — class-3-style chrome leak on the 404 path; AI crawlers see a stamped 404, not content.
- Homepage 200 (37,053B); JSON-LD `Organization.contactPoint.email` = `leramuradyan@gmail.com`.

## Verdicts
- **Contact split RESOLVED**: JSON-LD contactPoint == llms.txt `## Contact` == `leramuradyan@gmail.com` (was `valerie@weblydev.com` vs `leramuradyan@gmail.com` on 07-03). Do NOT re-flag as an entity-contact split; the 07-03 finding landed.
- **Remaining highest-value fix**: add a real `/llms-full.txt` route (`public/llms-full.txt` static file or App Router route handler) — the ONLY unrecovered discovery asset.
- **Pattern**: after a class-7 Netlify cache recovery, robots + sitemap + llms.txt can all recover in one deploy while a missing llms-full.txt lingers as a chrome-stamped 404. **Probe llms-full.txt separately on every follow-up — do not assume it recovered with the rest.**
- Minor: `you@example.com` remains as the email-input `placeholder` attribute in homepage HTML — low risk (placeholder, not visible body text), but email regexes catch it alongside the real address.

## Repo access note
GEO-Analyzer dir is stat-visible on the orchestrator but listing still `Operation not permitted` (TCC); absent on mini. Audit was live-HTTP-only; no repo file paths could be verified. Daytime-ask: grant TCC read access or sync repo to mini before landing the llms-full.txt fix.

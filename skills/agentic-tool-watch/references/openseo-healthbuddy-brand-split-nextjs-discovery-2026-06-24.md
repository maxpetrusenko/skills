# OpenSEO daily scan: HealthBuddy / HealthKin brand split + Next.js discovery gaps (2026-06-24)

## Context

Daily OpenSEO project-value scan selected local repo:

- Repo: `/Users/maxpetrusenko/Desktop/Projects/HealthBuddy/`
- Remote: `https://github.com/balance-vision/visual-health-monitor.git`
- Canonical live URL inferred from docs: `https://healthbuddy.maxpetrusenko.com/`
- Stale doc URL: `https://visual-health-monitor-production.up.railway.app/`
- Old/hijacked Vercel alias: `https://healthclaw.vercel.app/`

OpenSEO/DataForSEO paid path was blocked because no `DATAFORSEO_API_KEY` was found locally or in Doppler `api_keys/dev`; mini SSH also failed, so the run used the free static audit path.

## Finding

This is a **class-3 Next.js discovery-assets failure with an entity/brand split**.

Live canonical evidence:

- `https://healthbuddy.maxpetrusenko.com/` returned `200` with `<title>healthClaw</title>`.
- Visible body/logo copy says **HealthKin** (`app/page.tsx` uses HealthKin in the nav/footer and landing copy).
- The URL/domain says **healthbuddy**.
- `app/layout.tsx:18-21` exports only:
  - `title: "healthClaw"`
  - `description: "Agent-led longitudinal visual health monitoring for providers"`
- No `metadataBase`, `alternates.canonical`, `openGraph`, `twitter`, or JSON-LD exists in the root metadata.
- `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`, and `/manifest.json` return 404 HTML pages stamped with the same `healthClaw` metadata.
- `/robots.txt` GET returns a Content-Signals-only body with no `User-agent:` and no `Sitemap:` directive.

Alternate-host evidence:

- `https://visual-health-monitor-production.up.railway.app/` and discovery paths returned `404` JSON (`101B application/json`). This is a stale README/CLAUDE live URL, not a current public site.
- `https://healthclaw.vercel.app/` returned unrelated `peptide-stack` / `careparse.com` content (`og:url https://careparse.com`). Treat it as an old/hijacked alias; do not cite it as HealthBuddy/HealthKin.

## Class-level lesson

When a project has multiple brand names across the domain, `<title>`, visible UI, README live URL, and Vercel/Railway aliases, the highest-value SEO/GEO fix is not just "add metadata". First normalize the entity identity, then ship discovery assets.

Probe all four identity surfaces before recommending file edits:

1. Domain / canonical URL (`healthbuddy.maxpetrusenko.com`)
2. HTML metadata (`<title>healthClaw</title>`)
3. Visible UI copy (`HealthKin`)
4. Docs/deploy aliases (`visual-health-monitor-production.up.railway.app`, `healthclaw.vercel.app`)

If these disagree, call it an **entity-clarity / brand-split failure** and make the fix conditional on Max confirming the intended public brand.

## Recommended fix recipe

After brand confirmation, patch:

1. `app/layout.tsx`
   - Set the chosen brand consistently in `title` and description.
   - Add `metadataBase: new URL("https://healthbuddy.maxpetrusenko.com")` or the confirmed canonical.
   - Add `alternates.canonical`.
   - Add `openGraph` and `twitter` metadata.
   - Add a `SoftwareApplication` or `WebApplication` JSON-LD block if the app has a meaningful public landing page.
2. `app/robots.ts`
   - Return a real `MetadataRoute.Robots` with `User-agent: *`, allow rules, and `sitemap`.
   - Do not leave Content-Signals-only text as the entire robots response.
3. `app/sitemap.ts`
   - Include at least `/`, `/login` if public, and other public landing/info routes.
   - Do not include authenticated provider/patient pages unless intentionally public.
4. `app/llms.txt/route.ts`
   - Include `# <brand>`, summary, public routes, source/repo if appropriate, and contact/support info.
5. README/CLAUDE/deployment docs
   - Replace dead Railway URL with the confirmed canonical.
   - Remove or label old/hijacked Vercel aliases.

## Probe nuance

For Vercel/Next-style deployments, keep using GET for discovery paths. In this run, `/robots.txt` GET returned `200` Content-Signals text while the header probe reported `404` for HEAD. This matches the existing HEAD-vs-GET mismatch pitfall: discovery status must be based on GET body + content type, not HEAD alone.

## Report phrasing

Best concise report line:

> Normalize the public identity and discovery assets: live URL is healthbuddy, title says healthClaw, visible UI says HealthKin, docs still point to dead Railway, and the old Vercel alias serves unrelated peptide-stack/careparse. Confirm the intended brand, then patch `app/layout.tsx`, `app/robots.ts`, `app/sitemap.ts`, and `app/llms.txt/route.ts`.

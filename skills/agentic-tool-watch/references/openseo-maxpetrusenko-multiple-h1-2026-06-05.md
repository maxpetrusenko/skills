# OpenSEO fallback — maxpetrusenko.com multiple-H1 route hero

Date: 2026-06-05
Project: `maxpetrusenko.com`
Repo path on mini: `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com`
Live URL: `https://www.maxpetrusenko.com/`

## Context

Daily OpenSEO project-value scan ran without DataForSEO credentials, so it used the free static SEO/GEO fallback. Checks were read-only: public HTTP GETs plus repo inspection over SSH to the Mac mini.

Credential gate result:
- Local env: no `DATAFORSEO_API_KEY`
- Local Doppler `api_keys/dev`: missing/inaccessible
- Mini env: no `DATAFORSEO_API_KEY`
- Mini Doppler `api_keys/dev`: missing/inaccessible
- Paid OpenSEO/DataForSEO calls were not run.

## Evidence

Homepage and machine-readable assets were mostly healthy:
- `https://www.maxpetrusenko.com/` → 200
- canonical → `https://www.maxpetrusenko.com/`
- `/robots.txt` → 200
- `/sitemap.xml` → 200, 1,079 URLs
- `/llms.txt` → 200, 333 bytes
- `/llm.txt` → 200
- `/.ai.txt` → 200
- `/llms-full.txt` → 404

Sampled sitemap pages exposed duplicate H1s because `nextjs/components/layout/RouteHero.tsx` renders a route label as `<h1>` before page content:
- `/tech/articles/claude-code-setup` → H1s: `Tech` + `Claude Code Setup Guide for Development Teams`
- `/max-petrusenko-ai-automation` → H1s: `Max Petrusenko Ai Automation` + `Max Petrusenko AI automation`
- `/blog/topics` → H1s: `Blog` + `Blog Topic Index`

Relevant file:
- `nextjs/components/layout/RouteHero.tsx`
  - `formatTitle(pathname)` derives a decorative route title from the first path segment.
  - Rendered as `<h1 className="...">{title}</h1>`.
  - Hidden for several top-level routes, but not all indexed article/detail pages.

## Durable lesson

In OpenSEO-style static audits, sample sitemap URLs — not just the homepage. Template-level semantic issues often only appear on detail pages. A reusable route/header component can create duplicate H1s across hundreds of indexed URLs even when homepage metadata is clean.

## Recommended fix shape

Demote the `RouteHero` decorative route label from `<h1>` to a styled non-H1 element, or hide the route hero on article/detail routes where page content already owns the H1. Then re-fetch representative sitemap URLs and verify exactly one semantic H1 per page.

## GEO follow-up

For large sites with working `/llms.txt` but missing `/llms-full.txt`, consider adding a richer `public/llms-full.txt` digest. This is a secondary improvement; the duplicate-H1 template fix is the higher-value SEO correction.
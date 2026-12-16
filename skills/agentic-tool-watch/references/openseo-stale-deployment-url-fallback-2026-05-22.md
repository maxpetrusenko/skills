# OpenSEO fallback note — stale deployment URL beats metadata tweaks (2026-05-22)

## Context

Daily OpenSEO project-value scan ran from the orchestrator and inspected Max's Mac mini via SSH (`maxsmacmini@maxiclaw.local`) under read-only constraints.

OpenSEO/DataForSEO paid path was blocked because no `DATAFORSEO_API_KEY` was found locally, on the mini, or in Doppler `api_keys/dev`, so the run correctly used the free static audit fallback.

## Project audited

- Project: `visual-health-monitor`
- Repo path on mini: `/Users/maxsmacmini/.hermes/state/healthbuddy-valerie-incident-20260502-130613/src/visual-health-monitor`
- Claimed URL: `https://visual-health-monitor-production.up.railway.app`
- Evidence paths:
  - `README.md:81` advertised `https://visual-health-monitor-production.up.railway.app/`
  - `CLAUDE.md:14` advertised `https://visual-health-monitor-production.up.railway.app/login`

## Finding

Public HTTP GETs to the claimed deployment all returned 404:

- `/` → 404
- `/login` → 404
- `/api/health` → 404
- root SEO/GEO assets (`/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`) → 404

The repo itself contained plausible Next routes and metadata, including `app/layout.tsx`, so the highest-value fix was not a title/description tweak. The blocker was availability/stale deployment wiring.

## Durable lesson

For daily OpenSEO/static fallback scans:

1. Treat README/CLAUDE/deployment-doc URLs as candidate claims, not truth.
2. Filter out non-project URLs inferred from READMEs before selecting a domain: X/Twitter profiles, GitHub/raw GitHub, badges, Discord, docs/vendor pages, cloud/admin consoles, placeholder comma-joined URLs, and image assets.
3. Verify the selected public URL with at least the homepage plus one app-specific route or health route when obvious (`/login`, `/api/health`, etc.).
4. If the deployment returns 404 across homepage and obvious app routes, report the stale deployment/live URL as the best fix. Do not spend the recommendation on homepage metadata until the deployment serves the app.
5. For same-day reruns, update the same report/state entry rather than preserving intermediate mistaken project selections.

## Report wording pattern

```text
Best fix: Fix or remove the stale Railway production URL before SEO work. Evidence: README.md advertises <url>, CLAUDE.md advertises <url>/login, but public GETs to /, /login, and /api/health all returned HTTP 404.
Next: verify the Railway service/start command or replace those stale live URLs; no repo mutation, commit, deploy, or ticket was made.
```

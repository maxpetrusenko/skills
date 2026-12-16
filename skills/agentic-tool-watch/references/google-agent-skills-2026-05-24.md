# Google Official Agent Skills — 2026-05-24

Source signal: X bookmark from @_guillecasaus on 2026-05-24, announcing 13 (now 19) skills.

## What exists

- **Repo**: `google/skills` on GitHub — 10,462 stars, 815 forks, Apache 2.0
- **Created**: 2026-03-31, last pushed 2026-05-21
- **Install**: `npx skills add google/skills`
- **Format**: AgentSkills.io — SKILL.md per skill directory, designed for Claude Code, Cursor, Copilot
- **License**: Apache 2.0

## Available skills (19)

### Gemini / agent-relevant
- `gemini-api` — Gemini API on Agent Platform (Vertex AI)
- `gemini-agents-api` — Managed Agents API on Agent Platform
- `gemini-interactions-api` — Gemini Interactions API
- `agent-platform-skill-registry` — Skill Registry API

### GCP platform
- `alloydb-basics`, `bigquery-basics`, `cloud-run-basics`, `cloud-sql-basics`, `firebase-basics`, `gke-basics`
- `google-cloud-networking-observability`
- `google-cloud-recipe-auth`, `google-cloud-recipe-onboarding`
- `google-cloud-waf-*` (security, reliability, cost, ops, performance, sustainability)

## Critical pitfall: Credential gate

The `gemini-api` skill SKILL.md frontmatter says:
```
compatibility: Requires active Google Cloud credentials and Agent Platform API enabled.
```

It uses `google-genai` SDK (not the standard Gemini API), requires `gcloud auth` + Agent Platform API enabled on a GCP project. **Not usable with the standalone `GEMINI_API_KEY`** that Max currently uses for Hermes via the `gemini` provider.

## Ratings

| Metric | Score |
|--------|-------|
| quality | 8 — well-structured, official Google, active maintenance |
| usefulness_to_max | 4 — only useful if Max has GCP project + Agent Platform |
| installability | 3 — requires `gcloud auth`, GCP project, API enablement |
| safety | 7 — Apache 2.0, from Google, no opaque scripts |
| momentum | 9 — 10.4k stars in ~7 weeks, frequent pushes |
| overall | 5 — blocked by GCP dependency for current setup |

## Verdict

`watch` — revisit if Max sets up GCP/Vertex AI for agent workloads. The Gemini Agents API skill could be especially useful when Hermes needs to orchestrate long-running cloud agents.

## Next check

Monitor `google/skills` for:
- New skills added beyond the 19 current ones
- A non-GCP-credentialed Gemini skill variant
- Skills for non-GCP Google products (Gmail, Calendar, Drive)

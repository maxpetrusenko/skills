# Medium pipeline machine inventory & environment (verified 2026-09-04)

## Live machines
- **mini** = maxsmacmini. Has the workspace, gate scripts, `/usr/local/bin/claude`. Canonical article packages live here.
- **pro / macbook-pro** = THIS Mac = localhost. This is where you dispatch subagents (`delegate_task`).
- **uniclaw is offline 64d** — do NOT count on it as a third machine. Do not claim a 3-machine fan-out.

## gpt-5.6-luna TPM limit
- ~2,000,000 tokens/min, per-ORG (not per-machine). Spreading subagents across machines does NOT dodge it.
- 4-concurrent on one box runs clean. 8-concurrent on the shared key fails on load.

## Determining 'already published on Medium'
- Medium profile page (`medium.com/@max.petrusenko`) 403s on direct curl fetch.
- The RSS feed (`https://medium.com/feed/@max.petrusenko`) caps at ~10 items but is the AUTHORITATIVE published ground-truth — it only returns published stories.
- Package `workflow.json` / `version.json` status is often STALE (says `not_created_waiting_for_max_approval` even when published) because Max schedules/publishes manually. Do NOT trust it for publish state.
- Reconcile by matching RSS titles against packages. **Medium retitles articles on publish** (e.g. published 'Why Your Life Feels Empty Even When You're Never Bored' vs local 'Modern Life Has No Empty Moments. That's Why It Feels Empty.'). Match by source video ID / known mapping, not by title string.

## Notion Medium tracker
- Data source id: `52ef8d3f-d097-4e53-a0e7-a0773ff1758b` (db `6d5d0af8-a0b9-4618-a071-81652bd3c0e5`).
- The Notion MCP API token is READ-ONLY — PATCH returns `403 restricted_resource`. Writes go through the `ntn` CLI authed as Max's own user (`ntn whoami` shows a `person` user, not the read-only `openClaw` bot).
- Write pattern: `ntn api /v1/pages/<page_id> -X PATCH -d '<json>'`. Status is a select; set `Medium URL` (rich_text) to the real permalink.
- Populate existing columns only (`Status`, `Medium URL`, `Article Link`, `Medium Title`, `articleRating`, `Content`) — you cannot add a column from the read-only token.

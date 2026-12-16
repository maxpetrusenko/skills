# X operator account sources for agent/tool monitoring

Session: 2026-04-30, Max asked Hermes to use Garry Tan and Peter Steinberger/steipete X accounts as update sources.

## Accounts

- `@garrytan` — gstack, gbrain, OpenClaw, Hermes-adjacent workflow updates.
- `@steipete` — agent-scripts, OpenClaw, Claude Code/Codex, Oracle, MCPorter, Peekaboo, and operator workflow updates.

## Read-only polling command

Use `bird`, not X API credentials, unless Max explicitly asks otherwise:

```bash
bird --chrome-profile "Profile 2" --plain user-tweets garrytan -n 8
bird --chrome-profile "Profile 2" --plain user-tweets steipete -n 8
```

Known verified output on 2026-04-30 included:
- `@garrytan` posting/quoting about GStack and GBrain v0.23.0.
- `@steipete` posting/retweeting about Link CLI + OpenClaw, Claude Code/OpenClaw behavior, and AI/CD discussion.

## Filtering

Treat posts as relevant when they mention or quote-discuss:
- `gstack`, `gbrain`, `OpenClaw`, `Hermes`
- `agent`, `agents`, `skills`, `context`, `workflow`, `AI/CD`
- `Claude Code`, `Codex`, `MCP`, `browser`, `terminal`
- `oracle`, `mcporter`, `Peekaboo`, `agent-scripts`

Keep status URLs in reports so follow-up browser/X lanes can inspect exact posts.

## Pipeline changes from this session

- `~/.hermes/scripts/ai_updates_digest.py` was generalized from Garry-only polling to `fetch_x_account_candidates()` with both accounts.
- `agentic-tool-watch-twice-daily` cron prompt was updated to require polling both accounts or listing a source error.
- A gbrain page was added with slug `x-operator-account-sources-agent-tool-monitoring` after fixing a stale gbrain DB path.

## Pitfalls

- Do not use X API credentials for this lane by default; bird/browser-cookie read-only polling is sufficient.
- If `bird user-tweets` fails, report the source error rather than silently dropping X as a source.
- Do not treat these accounts as reply/post targets automatically; they are update sources. Live X actions still belong to the X/social browser lane with normal quality gates.

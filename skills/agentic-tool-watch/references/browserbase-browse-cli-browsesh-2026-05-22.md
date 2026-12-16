# Browserbase Browse CLI / Browse.sh sandbox trial — 2026-05-22

Source signal: X bookmark https://x.com/HermesAgentTips/status/2057150133410701793 resolved to https://browse.sh/.

## What changed

Browserbase's `browse` npm package is now an agent-facing browser CLI and Browse.sh skills catalog client.

Verified sources:
- `https://browse.sh/` homepage says it is "A browser CLI for your AI Agents" and shows `browse skills add ...` commands.
- npm package `browse@0.8.0` describes itself as `Unified Browserbase CLI for browser automation and cloud APIs`, repository `browserbase/cli`, latest release `2026-05-21T20:28:19Z`.
- Packaged README says the CLI can drive local/remote browser sessions, inspect snapshots/network/console, use Browse.sh catalog skills, and call Browserbase fetch/search/functions APIs.

## Safe sandbox proof

Trial directory: `~/.hermes/state/agentic-tool-watch/runs/20260522-030718-x-bookmarks/browse-trial/`

Commands used:

```bash
npm install --ignore-scripts --no-audit --no-fund --prefix "$TRIAL" --cache "$TRIAL/npm-cache" browse@0.8.0
HOME="$TRIAL/home" XDG_CONFIG_HOME="$TRIAL/xdg" \
  BROWSERBASE_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1 \
  BROWSE_DISABLE_UPDATE_CHECK=1 BB_DISABLE_UPDATE_CHECK=1 \
  "$TRIAL/node_modules/.bin/browse" --version
HOME="$TRIAL/home" XDG_CONFIG_HOME="$TRIAL/xdg" \
  BROWSERBASE_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1 \
  BROWSE_DISABLE_UPDATE_CHECK=1 BB_DISABLE_UPDATE_CHECK=1 \
  "$TRIAL/node_modules/.bin/browse" skills find alltrails.com --json
```

Proof snippets:
- Version: `browse/0.8.0 darwin-arm64 node-v24.4.0`
- Catalog query returned `alltrails.com/search-trails-dsqvnx`, title `AllTrails Search Trails`, `recommendedMethod: browser`, `verified: true`, `updated: 2026-05-21`, source URL `https://github.com/browserbase/browse.sh/blob/main/skills/alltrails.com/search-trails-dsqvnx/SKILL.md`.
- `browse skills list --json` returned 288 catalog skills in this run.

## Safety notes

- Package has no install-time script needed for the runtime trial when installed with `--ignore-scripts`.
- CLI has PostHog telemetry enabled by default. Disable during unattended trials with `BROWSERBASE_TELEMETRY_DISABLED=1` or `DO_NOT_TRACK=1`.
- CLI has a background update check hook. Disable during unattended trials with `BROWSE_DISABLE_UPDATE_CHECK=1` or `BB_DISABLE_UPDATE_CHECK=1`.
- `browse skills add` shells out to `npx --yes skills add ...`; do not run it unattended against Max's real global agent skill directories. Use exact slug discovery only in cron, then install only after approval or inside a disposable sandbox.
- `browse network on` can write request/response headers and bodies, including cookies/authorization headers, to a local owner-only capture directory. Treat it as sensitive; clear after use.
- Remote Browserbase/cloud commands require `BROWSERBASE_API_KEY`; do not use real credentials in unattended trials.
- `--auto-connect` can attach to an existing debuggable Chrome session with live cookies. Use only when explicitly intended; prefer isolated local/remote sessions for trials.

## Adoption recommendation

Verdict: `try_more` / likely useful.

Use Browse CLI as a candidate browser-research path for future Browserbase/web-agent evaluations, especially when Browse.sh has a site-specific skill. For Hermes/GStack, do not replace the existing headed gstack browser lane yet; evaluate Browse CLI in a dedicated sandbox/empty profile first and only wire credentials or persistent skills after approval.

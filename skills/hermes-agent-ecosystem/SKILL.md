---
name: hermes-agent-ecosystem
description: "Umbrella for Hermes Agent operational topics: gbrain/gstack setup, Firecrawl disable, OpenClaw parity and removal, context engines (LCM), SSH/tailscale fleet inspection, autoupdate scheduling, and multi-host orchestration. Load this for anything beyond basic CLI config — gstack, gbrain, context engines, OpenClaw comparison, fleet inspection, safe restarts."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, operations, gstack, gbrain, context, lcm, openclaw, fleet, autoupdate, multi-host]
    related_skills: [hermes-agent]
---

# Hermes Agent Ecosystem

## Overview

This umbrella covers the operational layer of the Hermes ecosystem beyond basic CLI configuration — gstack/gbrain setup, context engines (LCM), OpenClaw parity and removal, SSH/fleet inspection, autoupdate scheduling, and multi-host orchestration. For core CLI commands and config reference, use the `hermes-agent` skill first.

## Sub-skill Details

### hermes-agent-operations

Field notes and operational playbooks for Max's specific setup. Covers:

- **gbrain/gstack setup:** Install and verify external Hermes-adjacent tooling with concrete smoke tests. See `references/garrytan-gbrain-gstack-hermes-setup.md`.
- **Firecrawl disable:** Disable Firecrawl at both configuration and availability-check layers. Use gstack/browser as the default research lane. See `references/firecrawl-disable-and-browser-first-web-research.md`.
- **OpenClaw parity:** Compare Hermes to OpenClaw capabilities, identify high-value parity steps, implement and verify. See `references/openclaw-parity-for-hermes.md`.
- **OpenClaw removal:** Runtime/service cleanup from specific hosts. See `references/macbook-openclaw-removal-and-tool-wedge.md`, `references/openclaw-headless-macos-gateway.md`.
- **OpenClaw fleet repair:** Stale OpenAI Codex profiles, Matrix gateway, model auth issues. See `references/openclaw-matrix-codex-fleet-repair.md`.
- **Continuity logging:** Daily plans, logs, action ledgers, weekly rollups for Hermes continuity. See `references/hermes-continuity-logging.md`.
- **Daily ecosystem ingestion:** Recurring r/hermesagent monitoring, smoke-test new items, preserve durable lessons. See `references/hermes-daily-reddit-ingestion.md`.
- **Lossless context engines:** Hermes LCM plugin installation, activation, fresh-session verification. See `references/hermes-lcm-plugin.md`, `references/lossless-context-for-hermes-and-openclaw.md`.
- **WhatsApp group bot safety:** Owner-only sender gates, mention requirements, restricted tool profiles. See `references/whatsapp-group-bot-safety.md`.
- **Agent swarms:** Hermes vs OpenClaw multi-agent patterns, delegation vs spawned processes. See `references/agent-swarms-hermes-openclaw.md`.
- **Shared Hermes/OpenClaw skills:** Real shared source under `~/.agents/skills/`, Hermes `skills.external_dirs` config. See `references/shared-hermes-openclaw-skills.md`.

### hermes-lcm-model-routing

Explain or adjust the Hermes LCM context engine and model routing:

- **Default runtime:** `openai-codex` with `gpt-5.5`
- **Context engine:** `lcm`, provided by `hermes-lcm` plugin
- **NVIDIA-hosted MiniMax fallback**
- **Direct MiniMax fallback**
- **Compression behavior and decision logic**
- **Memory behavior**

### hermes-context-and-continuity

Umbrella for context engine configuration and OpenClaw-style continuity features:

- Configure Hermes/OpenClaw context engines
- Continuity logs and daily update ingestion
- OpenClaw-style parity features
- Lossless context tuning
- Umbrella activation guidance

### hermes-s6-container-supervision

Modify, debug, or extend the s6-overlay supervision tree under `~/.hermes/services/`. The s6-overlay manages long-running Hermes processes (gateway, agent, background workers). This skill covers:
- Identifying which service owns which PID
- Adding new services to the s6 hierarchy
- Restarting individual services without restarting the whole tree
- Interpreting s6-log output for debugging crashes

### hermes-tui-debugging

Debug Hermes TUI slash commands across three layers:

1. **Python command registry** — backend command definitions
2. **tui_gateway JSON-RPC bridge** — TUI ↔ Python communication
3. **Ink/TypeScript frontend** — autocomplete and rendering

When a command is missing from autocomplete, works in CLI but not TUI, or persists config but doesn't apply live — the bug is usually one layer out of sync with another.

### hermes-agent-skill-authoring

Author in-repo SKILL.md files for Hermes. Covers frontmatter schema, structure conventions, validator patterns, and how to publish skills locally for testing.

---

## Common Operational Patterns

### SSH/Fleet Inspection

```bash
# Discover hosts
grep -RniE 'contabo|vps|uniclaw|mini|ssh|tailscale|coolify' ~/.hermes/manager ~/.ssh/config 2>/dev/null | head -120

# Check Tailscale state
tailscale status
tailscale status --json | python3 -c 'import json,sys; j=json.load(sys.stdin); print([...])'

# Remote Hermes probe (read-only)
ssh -o BatchMode=yes -o ConnectTimeout=6 <host> 'hostname; command -v hermes || true; ps aux | egrep hermes; ls ~/.hermes/sessions | tail -5'
```

### Remote Manager Runbook

When Max asks that a remote Hermes "has a manager" for a repo/domain/project, create or update:
- `~/.hermes/manager/reference/<project>-hosting.md` — verified facts, commands, pitfalls
- `~/.hermes/manager/workflows/<project>-manager.md` — short manager answer, first commands
- `~/.hermes/manager/tools/TOOLS.md` and `~/.hermes/manager/README.md` pointers

See `references/remote-manager-runbook-pattern.md` for the field-tested pattern.

### VPS Control Station Folder

For a VPS/control-plane setup manageable from laptop/phone and spawning isolated agents per project:

```text
vps-agents/
├── docs/          # per-agent inventory/runbook/env-map/backup files
├── shared/        # security/commands, no secret values in git/docs
└── <agent-name>/  # per-agent working directories
```

### Safe Autoupdate Restart

For scheduled Hermes autoupdate that must not hard-restart the gateway/daemon while hot sessions may be working:

1. Run `hermes update --yes` which detects whether the git revision changed
2. Queue/notify a safe restart instead of direct `hermes gateway restart`
3. Force immediate restart only when Max explicitly asks or the code cannot safely continue without it

See `references/hermes-autoupdate-safe-restarts.md` for the maintctl pattern.

### OpenClaw Removal Pattern (MacBook Pro)

```bash
# Inspect before deleting
launchctl print "gui/$(id -u)" 2>/dev/null | egrep -i 'openclaw|nanoclaw'
ps aux | egrep -i '[o]penclaw|[n]anoclaw'
ls ~/Library/LaunchAgents | egrep -i 'openclaw'

# Archive before removing
archive="$HOME/.hermes/archive/openclaw-removal-$(date '+%Y%m%d-%H%M%S')"
mkdir -p "$archive/LaunchAgents" "$archive/runtime"

# Boot out and disable
for label in com.max.codex.nanoclaw-heartbeat ai.openclaw.gateway openclaw-gateway; do
  launchctl bootout "gui/$(id -u)/$label" >/dev/null 2>&1 || true
done
# Move plists/dirs into archive (NOT delete)
```

Key rules:
- Preserve Hermes gateway/processes
- Don't delete repos/docs/assets merely because filenames contain `openclaw`
- Stale LaunchAgent plist can keep firing every 15 min even when script path is gone — remove the plist

### OpenClaw Update Pattern

1. Check all known hosts first before touching anything
2. Use `openclaw update --yes --no-restart --timeout 1200 --json`
3. Watch for stale wrappers — updater may install one path while `PATH` resolves another
4. Force-install into bundled prefix if npm/global stays stale:
   ```bash
   NODE_PREFIX="$HOME/.openclaw/tools/node-v22.22.0"
   "$NODE_PREFIX/bin/npm" i -g --prefix "$NODE_PREFIX" openclaw@latest
   ```
5. Verify `openclaw --version`, `update status`, `config validate`, and `gateway status`
6. Check `openclaw tasks list` for running work before restarting gateways

## Verification Checklist

- [ ] Loaded `hermes-agent` for core CLI/config facts when relevant
- [ ] Identified whether the task is setup, continuity, context, parity, or ingestion
- [ ] Ran concrete smoke tests instead of relying on install success
- [ ] For shared Hermes/OpenClaw skills, used `~/.agents/skills` as the real source
- [ ] Kept secrets out of persisted files
- [ ] Promoted only durable lessons to memory/skills
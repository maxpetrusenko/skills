---
name: hermes-agent
description: Complete guide to using and extending Hermes Agent — CLI usage, setup, configuration, spawning additional agents, gateway platforms, skills, voice, tools, profiles, and a concise contributor reference. Load this skill when helping users configure Hermes, troubleshoot issues, spawn agent instances, or make code contributions.
version: 2.0.0
author: Hermes Agent + Teknium
license: MIT
metadata:
  hermes:
    tags: [hermes, setup, configuration, multi-agent, spawning, cli, gateway, development]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [claude-code, codex, opencode]
---

# Hermes Agent

Hermes Agent is an open-source AI agent framework by Nous Research that runs in your terminal, messaging platforms, and IDEs. It belongs to the same category as Claude Code (Anthropic), Codex (OpenAI), and OpenClaw — autonomous coding and task-execution agents that use tool calling to interact with your system. Hermes works with any LLM provider (OpenRouter, Anthropic, OpenAI, DeepSeek, local models, and 15+ others) and runs on Linux, macOS, and WSL.

What makes Hermes different:

- **Self-improving through skills** — Hermes learns from experience by saving reusable procedures as skills. When it solves a complex problem, discovers a workflow, or gets corrected, it can persist that knowledge as a skill document that loads into future sessions. Skills accumulate over time, making the agent better at your specific tasks and environment.
- **Persistent memory across sessions** — remembers who you are, your preferences, environment details, and lessons learned. Pluggable memory backends (built-in, Honcho, Mem0, and more) let you choose how memory works.
- **Multi-platform gateway** — the same agent runs on Telegram, Discord, Slack, WhatsApp, Signal, Matrix, Email, and 10+ other platforms with full tool access, not just chat.
- **Provider-agnostic** — swap models and providers mid-workflow without changing anything else. Credential pools rotate across multiple API keys automatically.
- **Profiles** — run multiple independent Hermes instances with isolated configs, sessions, skills, and memory.
- **Extensible** — plugins, MCP servers, custom tools, webhook triggers, cron scheduling, and the full Python ecosystem.

People use Hermes for software development, research, system administration, data analysis, content creation, home automation, and anything else that benefits from an AI agent with persistent context and full system access.

**This skill helps you work with Hermes Agent effectively** — setting it up, configuring features, spawning additional agent instances, troubleshooting issues, finding the right commands and settings, and understanding how the system works when you need to extend or contribute to it.

**Docs:** https://hermes-agent.nousresearch.com/docs/

## Quick Start

```bash
# Install
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash

# Interactive chat (default)
hermes

# Single query
hermes chat -q "What is the capital of France?"

# Setup wizard
hermes setup

# Change model/provider
hermes model

# Check health
hermes doctor
```

---

## CLI Reference

### Global Flags

```
hermes [flags] [command]

  --version, -V             Show version
  --resume, -r SESSION      Resume session by ID or title
  --continue, -c [NAME]     Resume by name, or most recent session
  --worktree, -w            Isolated git worktree mode (parallel agents)
  --skills, -s SKILL        Preload skills (comma-separate or repeat)
  --profile, -p NAME        Use a named profile
  --yolo                    Skip dangerous command approval
  --pass-session-id         Include session ID in system prompt
```

No subcommand defaults to `chat`.

### Chat

```
hermes chat [flags]
  -q, --query TEXT          Single query, non-interactive
  -m, --model MODEL         Model (e.g. anthropic/claude-sonnet-4)
  -t, --toolsets LIST       Comma-separated toolsets
  --provider PROVIDER       Force provider (openrouter, anthropic, nous, etc.)
  -v, --verbose             Verbose output
  -Q, --quiet               Suppress banner, spinner, tool previews
  --checkpoints             Enable filesystem checkpoints (/rollback)
  --source TAG              Session source tag (default: cli)
```

### Configuration

```bash
hermes setup [section]      Interactive wizard (model|terminal|gateway|tools|agent)
hermes model                Interactive model/provider picker
hermes config               View current config
hermes config edit          Open config.yaml in $EDITOR
hermes config set KEY VAL   Set a config value
hermes config path          Print config.yaml path
hermes config env-path      Print .env path
hermes config check         Check for missing/outdated config
hermes config migrate       Update config with new options
hermes login [--provider P] OAuth login (nous, openai-codex)
hermes logout               Clear stored auth
hermes doctor [--fix]       Check dependencies and config
hermes status [--all]       Show component status

# Example: Configure DeepSeek as primary model
hermes config set model.provider deepseek
hermes config set model.default deepseek-v4-pro
hermes config set model.base_url https://api.deepseek.com
```

### Tools & Skills

```
hermes tools                Interactive tool enable/disable (curses UI)
hermes tools list           Show all tools and status
hermes tools enable NAME    Enable a toolset
hermes tools disable NAME   Disable a toolset

hermes skills list          List installed skills
hermes skills search QUERY  Search the skills hub
hermes skills install ID    Install a skill
hermes skills inspect ID    Preview without installing
hermes skills config        Enable/disable skills per platform
hermes skills check         Check for updates
hermes skills update        Update outdated skills
hermes skills uninstall N   Remove a hub skill
hermes skills publish PATH  Publish to registry
hermes skills browse        Browse all available skills
hermes skills tap add REPO  Add a GitHub repo as skill source
```

#### Installing third-party skill packs from GitHub

Use this when the user points at a GitHub repo that ships Hermes skills or prompts, especially repos with `skills/*/SKILL.md`, `install.sh`, or manual copy instructions.

1. Inspect before running anything:
   ```bash
   tmp=$(mktemp -d)
   git clone --depth 1 <repo-url> "$tmp/repo"
   find "$tmp/repo" -maxdepth 3 -name SKILL.md -o -name install.sh -o -name README.md
   sed -n '1,220p' "$tmp/repo/README.md"
   sed -n '1,220p' "$tmp/repo/install.sh" 2>/dev/null || true
   ```
2. Prefer the repo's installer only after reading it. Most simple packs install by copying `skills/*` to `~/.hermes/skills/` and optional prompt/reference assets to a sibling directory such as `~/.hermes/prisms/`.
3. If there is no safe installer, install manually:
   ```bash
   mkdir -p ~/.hermes/skills
   cp -R "$tmp/repo/skills/"* ~/.hermes/skills/
   # Copy any documented extra assets, e.g. prompts/templates, only if the README says they are used.
   ```
4. Verify with the concrete Hermes entrypoint. If plain `hermes` is not on PATH, use `~/.hermes/hermes-agent/venv/bin/hermes`:
   ```bash
   ~/.hermes/hermes-agent/venv/bin/hermes skills list | grep '<expected-skill-name>'
   find ~/.hermes/skills -path '*/SKILL.md' -maxdepth 4 | grep '<expected-skill-name>'
   ```
5. Tell the user that a fresh Hermes session or `/reset` may be needed before newly installed skills are loaded into the active prompt.

### MCP Servers

```
hermes mcp serve            Run Hermes as an MCP server
hermes mcp add NAME         Add an MCP server (--url or --command)
hermes mcp remove NAME      Remove an MCP server
hermes mcp list             List configured servers
hermes mcp test NAME        Test connection
hermes mcp configure NAME   Toggle tool selection
```

Field-tested non-interactive pitfall: `hermes mcp add` may prompt to enable discovered tools. In a non-interactive/tool shell, an unhandled prompt can print `Cancelled` and the server may not appear in `hermes mcp list`. Pipe an explicit answer and verify with `hermes mcp test` plus `hermes mcp list`:

```bash
hermes mcp remove <name> >/dev/null 2>&1 || true
printf 'Y\n' | hermes mcp add <name> --command /absolute/path/to/server-wrapper
hermes mcp test <name>
hermes mcp list
```

For long stdio commands, prefer a small executable wrapper under `~/.local/bin/` so both Hermes and Codex can reference the same stable entrypoint.

### Gateway (Messaging Platforms)

For mobile/iPhone access through Hermes WebUI on a private Tailscale address, use `references/mobile-webui-tailscale-launchd.md`. Field-tested pattern: install WebUI on the always-on host, **always check the current Tailscale IP** (do not rely on memorized values), bind to the host's Tailscale IP, enable `HERMES_WEBUI_PASSWORD`, and supervise on macOS with launchd running `start.sh --foreground`.

**Enabling TLS/HTTPS for iOS compatibility:** 
iOS blocks insecure HTTP connections unless they're to private IP ranges (like Tailscale's 100.64.0.0/10). To enable HTTPS:
1. Generate a self-signed certificate: `mkdir -p ~/.hermes/hermes-webui/cert && cd ~/.hermes/hermes-webui/cert && openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj '/CN=<your-tailscale-ip>'`
2. Update .env: `echo "HERMES_WEBUI_TLS_CERT=/Users/maxsmacmini/.hermes/hermes-webui/cert/cert.pem" >> ~/.hermes/hermes-webui/.env && echo "HERMES_WEBUI_TLS_KEY=/Users/maxsmacmini/.hermes/hermes-webui/cert/key.pem" >> ~/.hermes/hermes-webui/.env`
3. Restart the WebUI: `pkill -f server.py && cd ~/.hermes/hermes-webui && nohup ./start.sh > /tmp/webui.log 2>&1 &`
4. Verify: `curl -I https://<tailscale-ip>:8787` should show HTTP/2 200

Note: The WebUI automatically detects TLS_ENABLED when both TLS_CERT and TLS_KEY are set and switches to HTTPS.

```
hermes gateway run          Start gateway foreground
hermes gateway install      Install as background service
hermes gateway start/stop   Control the service
hermes gateway restart      Restart the service
hermes gateway status       Check status
hermes gateway setup        Configure platforms
```

Supported platforms: Telegram, Discord, Slack, WhatsApp, Signal, Email, SMS, Matrix, Mattermost, Home Assistant, DingTalk, Feishu, WeCom, BlueBubbles (iMessage), Weixin (WeChat), API Server, Webhooks. Open WebUI connects via the API Server adapter.

Platform docs: https://hermes-agent.nousresearch.com/docs/user-guide/messaging/

### Sessions

```
hermes sessions list        List recent sessions
hermes sessions browse      Interactive picker
hermes sessions export OUT  Export to JSONL
hermes sessions rename ID T Rename a session
hermes sessions delete ID   Delete a session
hermes sessions prune       Clean up old sessions (--older-than N days)
hermes sessions stats       Session store statistics
```

### Cron Jobs

```
hermes cron list            List jobs (--all for disabled)
hermes cron create SCHED    Create: '30m', 'every 2h', '0 9 * * *'
hermes cron edit ID         Edit schedule, prompt, delivery
hermes cron pause/resume ID Control job state
hermes cron run ID          Trigger on next tick
hermes cron remove ID       Delete a job
hermes cron status          Scheduler status

Cron troubleshooting note: `hermes cron run ID` and cronjob(action='run') schedule a job for the next gateway scheduler tick; they do not necessarily run synchronously in the calling process. If `cron status` keeps showing a past `Next run` after the tick and no output file appears, the gateway scheduler/job coroutine may be wedged. Pause the affected job, restart the gateway, verify `cron status` advances to a future run, then inspect the session file under `~/.hermes/sessions/session_cron_<job_id>_*.json` before resuming.
```

### Webhooks

```
hermes webhook subscribe N  Create route at /webhooks/<name>
hermes webhook list         List subscriptions
hermes webhook remove NAME  Remove a subscription
hermes webhook test NAME    Send a test POST
```

### Profiles

```
hermes profile list         List all profiles
hermes profile create NAME  Create (--clone, --clone-all, --clone-from)
hermes profile use NAME     Set sticky default
hermes profile delete NAME  Delete a profile
hermes profile show NAME    Show details
hermes profile alias NAME   Manage wrapper scripts
hermes profile rename A B   Rename a profile
hermes profile export NAME  Export to tar.gz
hermes profile import FILE  Import from archive
```

### Credential Pools

```
hermes auth add             Interactive credential wizard
hermes auth list [PROVIDER] List pooled credentials
hermes auth remove P INDEX  Remove by provider + index
hermes auth reset PROVIDER  Clear exhaustion status
hermes auth refresh P TARGET  Renew ONE OAuth entry (index, entry id, or label)
hermes auth status PROVIDER   Token presence only — not account/plan/entitlement
```
`hermes auth refresh` refuses a bare provider that has several entries, and
`the saved session is no longer valid` means the refresh token is dead, not
cooling down — only a fresh `auth add` recovers it.

### OpenRouter response caching

Hermes v0.12+ supports OpenRouter's beta response cache via request headers. It is useful for repeated cron/auxiliary/retry calls and separate from Anthropic prompt caching. Configure explicitly when OpenRouter is used:

```bash
hermes config set openrouter.response_cache true
hermes config set openrouter.response_cache_ttl 300   # 1-86400 seconds
```

Environment overrides from the merged implementation are also supported:

```bash
export HERMES_OPENROUTER_CACHE=true
export HERMES_OPENROUTER_CACHE_TTL=300
```

PR/source: https://github.com/NousResearch/hermes-agent/pull/19132

### Other

```
hermes insights [--days N]  Usage analytics
hermes update               Update to latest version
hermes computer-use install Install/repair cua-driver for macOS Computer Use
hermes computer-use status  Check whether cua-driver is on PATH
hermes pairing list/approve/revoke  DM authorization
hermes plugins list/install/remove  Plugin management
hermes honcho setup/status  Honcho memory integration (requires honcho plugin)
hermes memory setup/status/off  Memory provider config
hermes completion bash|zsh  Shell completions
hermes acp                  ACP server (IDE integration)
hermes claw migrate         Migrate from OpenClaw
hermes uninstall            Uninstall Hermes
```

Current Hermes main docs also describe `hermes computer-use install --upgrade` and note that `hermes update` refreshes an already-installed `cua-driver`; older local installs may only support `install`/`status`, so verify with `hermes computer-use --help` before advising `--upgrade`.

### Decommission OpenClaw/NanoClaw on a Hermes Host

Use this when Max asks to remove OpenClaw from a host while preserving Hermes. Keep scope tight: remove runtime services and launch agents, not repos/docs/assets unless explicitly requested.

1. Identify live host/role and confirm whether the machine is awake with real system checks, not memory.
2. Inspect launchd and runtime paths before deleting:
   ```bash
   launchctl print "gui/$(id -u)" 2>/dev/null | egrep -i 'openclaw|nanoclaw|clawd|open claw' || true
   ps -axo pid,ppid,etime,stat,command | egrep -i '[o]penclaw|[n]anoclaw|[c]lawd|[o]pen claw' || true
   for p in ~/.codex/nanoclaw ~/.openclaw ~/.config/openclaw ~/.local/share/openclaw "$HOME/Library/Application Support/OpenClaw"; do [ -e "$p" ] && echo "$p"; done
   ```
3. Archive before removing so the operation is reversible:
   ```bash
   archive="$HOME/.hermes/archive/openclaw-removal-$(date '+%Y%m%d-%H%M%S')"
   mkdir -p "$archive/LaunchAgents" "$archive/runtime"
   ```
4. Boot out and disable known labels, then move only runtime plists/dirs into the archive:
   ```bash
   for label in com.max.codex.nanoclaw-heartbeat ai.openclaw.gateway openclaw-gateway; do
     launchctl bootout "gui/$(id -u)/$label" >/dev/null 2>&1 || true
     launchctl disable "gui/$(id -u)/$label" >/dev/null 2>&1 || true
   done
   for f in ~/Library/LaunchAgents/com.max.codex.nanoclaw-heartbeat.plist ~/Library/LaunchAgents/ai.openclaw.gateway.plist ~/Library/LaunchAgents/openclaw-gateway.plist; do
     [ -e "$f" ] && mv "$f" "$archive/LaunchAgents/"
   done
   for d in ~/.codex/nanoclaw ~/.openclaw ~/.config/openclaw ~/.local/share/openclaw "$HOME/Library/Application Support/OpenClaw"; do
     [ -e "$d" ] && mv "$d" "$archive/runtime/"
   done
   ```
5. Verify no OpenClaw/NanoClaw files, processes, PATH commands, or Hermes cron jobs remain. It is acceptable for macOS to retain inert `launchctl print gui/$UID` override rows in `/var/db/com.apple.xpc.launchd/disabled.$UID.plist`; those are cosmetic without backing plist files and may require root/SIP-protected writes to remove.

Pitfalls:
- Do not delete project repositories, Notion exports, docs, website images, or gbrain/gstack compatibility code just because filenames contain `openclaw`.
- A broken LaunchAgent can keep firing every 15 minutes even when its script path is gone; remove the plist, not only the missing script directory.
- On Max's fleet, local MBP remains orchestration/control plane; default execution should still move to mini/workers unless he says to run locally.

### Removing OpenClaw Runtime While Preserving Hermes

Use `references/openclaw-runtime-removal-macos.md` when Max asks to remove OpenClaw/Open Claw/NanoClaw from a Mac, especially the MacBook Pro control plane. The key field-tested pattern is: discover launchd/process/PATH/runtime/cron references; archive runtime artifacts instead of hard-deleting; preserve Hermes gateway/processes; avoid deleting repos/docs/assets merely because filenames contain `openclaw` or `claw`; and treat root-owned macOS launchd override rows as cosmetic if no backing plist/process/runtime remains.

Field-tested update note:
- If `hermes` is not on `PATH` but the source checkout exists under `~/.hermes/hermes-agent`, do not stop there. Check for the project venv first and run Hermes via the concrete entrypoint, typically `~/.hermes/hermes-agent/venv/bin/hermes`.
- For updates in this install shape, use the repo-backed entrypoint directly, e.g. `venv/bin/python hermes update` from `~/.hermes/hermes-agent` or `~/.hermes/hermes-agent/venv/bin/hermes update`.
- Verify both the version and whether the plain `hermes` launcher resolves on `PATH` after updating; the update can succeed even when the shell still lacks a global `hermes` command.

### Root / Server Install For Broad VPS Access

Use this when the user wants Hermes to run on a server/VPS with access to every project on the box. Install as the account that needs the access, often `root` on a single-user VPS, and verify with a real tool-using Hermes run.

1. First check whether Hermes is already installed, and distinguish code from data:
   ```bash
   hostname; id; echo "HOME=$HOME"
   command -v hermes || true
   for p in /root/.hermes/hermes-agent /home/*/.hermes/hermes-agent /opt/hermes-agent /usr/local/lib/hermes-agent; do [ -e "$p" ] && ls -ld "$p"; done
   find /root/.hermes /opt -maxdepth 3 -name config.yaml -o -name .env -o -name auth.json 2>/dev/null | head -80
   ```
   Existing data under paths like `/opt/hermes-vps/data` does not mean an executable Hermes install exists for root.
2. For an explicit root-owned legacy-compatible install under `/root/.hermes/hermes-agent`, use `--dir`; otherwise newer Linux root installs may choose `/usr/local/lib/hermes-agent` while data still lives in `/root/.hermes`:
   ```bash
   export HERMES_HOME=/root/.hermes
   curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh \
     | bash -s -- --dir /root/.hermes/hermes-agent --skip-setup
   export PATH=/root/.local/bin:$PATH
   /root/.hermes/hermes-agent/venv/bin/hermes --version
   ```
3. If older Hermes data exists elsewhere, migrate only config/secrets/auth deliberately and back up first:
   ```bash
   ts=$(date +%Y%m%d-%H%M%S)
   cp -a /root/.hermes/.env /root/.hermes/.env.before-merge-$ts 2>/dev/null || true
   cp -a /root/.hermes/config.yaml /root/.hermes/config.yaml.before-merge-$ts 2>/dev/null || true
   cp -a /old/hermes/data/.env /root/.hermes/.env
   cp -a /old/hermes/data/auth.json /root/.hermes/auth.json 2>/dev/null || true
   chmod 600 /root/.hermes/.env /root/.hermes/auth.json 2>/dev/null || true
   ```
   Do not blindly overwrite the new `config.yaml` with an old one; old provider labels can be stale.
4. Configure server-wide local terminal access by setting the working directory to `/`:
   ```bash
   hermes config set terminal.backend local
   hermes config set terminal.cwd /
   ```
- Verify providers with actual Hermes generation, not just `doctor`. If one provider is balance-blocked, has consumed OAuth, or is being misrouted through stale `model.base_url` / `model.api_mode`, try another configured provider before leaving the install unusable. For the concrete stale Codex/OpenAI-on-server repair flow, see `references/server-hermes-stale-provider-config.md`.
   ```bash
   hermes chat -q 'Reply with exactly OK' --provider gemini -m gemini-3-flash-preview -Q
   hermes chat -q 'Reply with exactly OK' --provider minimax -m MiniMax-M2.7 -Q
   ```
   Then set a working default:
   ```bash
   hermes config set model.provider gemini
   hermes config set model.default gemini-3-flash-preview
   hermes config set model.base_url ""
   hermes config set model.api_mode ""
   ```
6. Verify filesystem reach with an actual tool-using prompt from `/`:
   ```bash
   hermes chat -q 'Use the terminal tool to print pwd and list top-level directories under /opt, then answer in one short line.' -Q
   ```

Pitfalls:
- The old `api-openai` provider label may be rejected by current Hermes; do not preserve it just because it appears in old config.
- `hermes doctor` can show API keys configured while the default model still fails due provider balance or stale provider labels. Always smoke-test `hermes chat`.
- Installing root Hermes has broad filesystem authority. Use it only when that is what the user asked for, and keep secrets in `/root/.hermes/.env`, not in project files or notes.

### Scheduled Hermes Autoupdate Across Machines

Use this when the user asks to keep Hermes updated automatically on one or more machines, especially a mixed macOS/Linux fleet reachable over SSH.

Reporting preference for Max's fleet: daily autoupdate should be verified, but do not spam routine success. A quiet watchdog should report only missing/broken/stale/unreachable updater state. `hermes --version` saying `Update available` is not report-worthy by itself if the daily schedule is installed and the latest update log succeeded; new commits can land after the daily run.

Restart preference for Max's fleet: scheduled autoupdate must not hard-restart the gateway/daemon while hot sessions may be working. Use `--yes` to avoid prompt hangs, detect whether the repo revision actually changed, then queue/notify a safe restart instead of killing the gateway. Only force an immediate restart when Max explicitly asks or the updated code cannot safely continue without it, and notify him when that is required. See `references/hermes-autoupdate-safe-restarts.md` for the local maintctl pattern, escape hatch, and spinner-face UI preference captured from the 2026-05-01 session.

1. Discover hosts and current install shape before writing schedules:
   ```bash
   hostname; command -v hermes || true
   test -x ~/.hermes/hermes-agent/venv/bin/hermes && ~/.hermes/hermes-agent/venv/bin/hermes --version || hermes --version 2>/dev/null || true
   git -C ~/.hermes/hermes-agent status --short --branch 2>/dev/null || true
   ~/.hermes/hermes-agent/venv/bin/hermes gateway status 2>/dev/null || hermes gateway status 2>/dev/null || true
   ```
   For remotes, repeat through SSH with `BatchMode=yes` and a short `ConnectTimeout`. Check `~/.ssh/config`, past-session search, or existing known keys if aliases are unclear.
2. Prefer the concrete venv entrypoint in the update script. A safe reusable script should:
   - set a predictable `PATH`
   - derive `HERMES_HOME=${HERMES_HOME:-$HOME/.hermes}`
   - require `$HERMES_HOME/hermes-agent/.git`; if absent, log and skip rather than installing unexpectedly
   - lock with a simple lock directory to avoid overlapping updates
   - append output to `$HERMES_HOME/logs/daily-hermes-update.log`
   - run `HERMES_UPDATE_SKIP_GATEWAY_RESTART=1 "$HERMES_HOME/hermes-agent/venv/bin/hermes" update --yes` when available, falling back to `command -v hermes`
   - run `hermes --version` after update
   - if the gateway is running and the git revision changed, queue/notify a safe restart instead of direct `hermes gateway restart`; direct restarts are only for explicit/required cases
   - verify that the installed Hermes source actually honors `HERMES_UPDATE_SKIP_GATEWAY_RESTART`; otherwise `hermes update --yes` may internally restart launchd/systemd gateways before the wrapper can queue a safe restart

Reference: `references/safe-autoupdate-restart-guard.md` covers diagnosing scheduled updates that restart/wedge gateway sessions and the suppression/queue pattern.
3. On macOS, install as a per-user LaunchAgent:
   ```bash
   mkdir -p ~/.hermes/scripts ~/Library/LaunchAgents
   chmod +x ~/.hermes/scripts/daily_hermes_update.sh
   launchctl bootout "gui/$(id -u)" ~/Library/LaunchAgents/com.hermes.daily-update.plist 2>/dev/null || true
   launchctl bootstrap "gui/$(id -u)" ~/Library/LaunchAgents/com.hermes.daily-update.plist
   launchctl enable "gui/$(id -u)/com.hermes.daily-update" 2>/dev/null || true
   launchctl print "gui/$(id -u)/com.hermes.daily-update" | sed -n '1,80p'
   ```
   Use staggered `StartCalendarInterval` times across hosts, e.g. 03:17, 03:27, 03:37, to avoid simultaneous pulls/builds.
4. On Linux servers, install via user crontab unless systemd timers are explicitly preferred:
   ```bash
   mkdir -p ~/.hermes/scripts ~/.hermes/logs
   chmod +x ~/.hermes/scripts/daily_hermes_update.sh
   tmp=$(mktemp)
   crontab -l 2>/dev/null | grep -v 'HERMES_AUTOUPDATE' > "$tmp" || true
   printf '47 3 * * * %s/.hermes/scripts/daily_hermes_update.sh >/dev/null 2>&1 # HERMES_AUTOUPDATE\n' "$HOME" >> "$tmp"
   crontab "$tmp" && rm -f "$tmp"
   crontab -l | grep HERMES_AUTOUPDATE
   ```
5. Verify immediately by running the script once on each host and tailing the log. Then verify scheduler registration (`launchctl print ...` on macOS, `crontab -l` on Linux) and final `hermes --version` reports `Up to date` where Hermes is installed.

Pitfalls:
- `hermes update` may report a tiny number of commits still behind after a large update when local changes are restored; run it a second time and re-check `git status --short --branch`.
- The updater can safely autostash/restore local changes, but leave a clear note if modified files remain.
- Do not install Hermes on a server merely because an autoupdate was requested; if the repo is missing, install a skip-safe schedule and report the caveat unless the user asked for installation.

### Remote Hermes Fleet Inspection

Use this when the user asks where Hermes is running, whether this instance can access other Hermes installs, or what remote Hermes/gateway processes are doing across Macs/VPSes.

1. Inspect local manager/tool notes before guessing hostnames:
   ```bash
   grep -RniE 'contabo|vps|uniclaw|mini|ssh|tailscale|coolify' ~/.hermes/manager ~/.ssh/config 2>/dev/null | head -120
   ssh -G <alias> 2>/dev/null | awk 'BEGIN{IGNORECASE=1} /^(hostname|user|port|identityfile|hostkeyalias) /{print}'
   ```
2. Check Tailscale state when aliases or `.local` hosts are ambiguous:
   ```bash
   tailscale status
   tailscale status --json | python3 -c 'import json,sys; j=json.load(sys.stdin); print([(p.get("HostName"),p.get("DNSName"),p.get("TailscaleIPs"),p.get("Online")) for p in (j.get("Peer") or {}).values()])'
   tailscale ping --timeout=5s --c 2 <host-or-tailnet-ip>
   ```
   If `tailscale status` says stopped but peers exist in JSON, run `tailscale up` if local policy allows it, then retry. A successful `tailscale ping` only proves WireGuard/DERP reachability; SSH/TCP can still be blocked by sshd/firewall/Tailscale ACLs.
3. Use read-only SSH probes first. Keep timeouts short and do not restart/kill remote services unless asked:
   ```bash
   ssh -o BatchMode=yes -o ConnectTimeout=6 <host> 'hostname; whoami; command -v hermes || true; test -d ~/.hermes && echo ~/.hermes exists; ps -axo pid,ppid,etime,stat,command 2>/dev/null | egrep -i "[h]ermes|[r]un_agent|[g]ateway|[p]ython.*hermes|openclaw" | head -120; ls -lt ~/.hermes/sessions 2>/dev/null | head -20; ls -lt ~/.hermes/logs 2>/dev/null | head -20'
   ```
4. For macOS remotes, inspect LaunchAgents and logs:
   ```bash
   ssh <host> 'launchctl print gui/$(id -u)/ai.hermes.gateway 2>/dev/null | head -80; ls ~/Library/LaunchAgents /Library/LaunchAgents /Library/LaunchDaemons 2>/dev/null | egrep -i "hermes|openclaw" || true; tail -40 ~/.hermes/logs/gateway.error.log 2>/dev/null || true'
   ```
5. For Linux/VPS remotes, inspect both user and system services plus ports if SSH fails:
   ```bash
   nc -vz -G 5 <tailnet-ip> 22
   ssh <host> 'systemctl --user --no-pager --plain list-units "*hermes*" 2>/dev/null || true; systemctl --no-pager --plain list-units "*hermes*" 2>/dev/null || true; crontab -l 2>/dev/null || true'
   ```
   If a Tailscale peer answers `tailscale ping` but normal TCP/SSH to the tailnet IP times out, do not assume sshd is down. Try any known public IP/SSH alias from manager notes, `~/.ssh/config`, known_hosts, and past sessions. Once in via public SSH, verify the actual server-side state:
   ```bash
   systemctl is-active ssh || systemctl is-active sshd || true
   systemctl is-active tailscaled || true
   tailscale debug prefs 2>/dev/null | sed -n '/RunSSH/p;/LoggedOut/p;/ShieldsUp/p;/WantRunning/p'
   ss -tlnp | grep -E ':(22|80|443)\\b' || true
   ufw status verbose 2>/dev/null || true
   iptables -S ts-input 2>/dev/null || true
   ```
   A useful discriminator is remote packet capture while probing the tailnet IP from local: if `tcpdump -ni tailscale0 tcp port 22` captures zero packets, the failure is upstream of the VPS (local Tailscale routing/ACL/client path), not sshd/UFW on the server. In that case, inspect local routing/VPN state before changing server firewall or ACLs:
   ```bash
   route -n get <tailnet-ip>
   netstat -rn -f inet | awk '$1 ~ /^100\./ || $1=="default" {print}'
   scutil --nwi 2>/dev/null | sed -n '1,120p'
   ps ax -o pid,comm,args | egrep -i 'tailscale|nord|mullvad|proton|warp|vpn|wireguard|openvpn' | egrep -v 'egrep'
   ```
   On macOS, another VPN can install a competing utun/default route that breaks normal Tailscale OS traffic while `tailscale ping` still works. Quitting/disconnecting the VPN, then retrying `ping`, `nc -vz <tailnet-ip> 22`, and SSH can resolve it without any server change. If Tailscale SSH is enabled on the server and intercepts port 22 with browser/device auth but normal OpenSSH key auth is desired, disable it on that server with `tailscale set --ssh=false` and verify `ssh -o BatchMode=yes <tailnet-alias> 'hostname; whoami'`. Record the working alias plus tailnet caveat in manager notes.
6. To summarize what a remote Hermes has been doing, read session indexes and the latest session JSONs rather than relying only on process names. Redact secrets and quote only brief prompt/response snippets.
7. If Max asks that a remote Hermes “has a manager” for a repo/domain/project, do not just answer locally. Create or update the remote manager artifacts so the remote agent can answer later:
   - `~/.hermes/manager/reference/<project>-hosting.md` or another stable runbook with verified facts, commands, and pitfalls.
   - `~/.hermes/manager/workflows/<project>-manager.md` with the short manager answer and first commands.
   - `~/.hermes/manager/tools/TOOLS.md` and `~/.hermes/manager/README.md` pointers.
   - remote durable memory if that host uses `~/.hermes/memories/`.
   Verify by reading the files back over SSH. See `references/remote-manager-runbook-pattern.md` for a field-tested pattern and the `maxpetrusenko.com` Cloudflare Pages example.
8. For a VPS/control-plane setup that should be manageable from laptop/phone and spawn isolated agents per project, use `references/vps-control-station-folder.md`: top-level `vps-agents/` docs, per-agent inventory/runbook/env-map/backup files, shared security/commands, no secret values in git/docs.
9. If you discover stable non-secret host facts, update local manager/tool notes (`~/.hermes/manager/tools/TOOLS.md`) or durable memory; keep keys, tokens, and credentials out of docs.

Pitfalls:
- `ssh -G host` can show default identity files even when no useful alias exists; verify with actual SSH.
- `.local` success and Tailscale success are different paths. Test both when one fails.
- Tailscale peer `Online: true` plus `tailscale ping` success does not mean TCP 22 is open.
- On macOS, `pgrep -af` can show only PIDs; prefer `ps -axo pid,ppid,etime,stat,command | egrep ...` for useful process detail.
- If remote Python lacks `yaml`, use the Hermes venv Python (`~/.hermes/hermes-agent/venv/bin/python`) for config parsing.

---

## Slash Commands (In-Session)

Type these during an interactive chat session.

### Session Control
```
/new (/reset)        Fresh session
/clear               Clear screen + new session (CLI)
/retry               Resend last message
/undo                Remove last exchange
/title [name]        Name the session
/compress            Manually compress context
/stop                Kill background processes
/rollback [N]        Restore filesystem checkpoint
/background <prompt> Run prompt in background
/queue <prompt>      Queue for next turn
/goal [text|status|pause|resume|clear]  Set/manage a standing goal that auto-continues across turns until achieved
/resume [name]       Resume a named session
```

#### Standing Goals (`/goal`)

Use `/goal <text>` when Max wants Hermes to keep working toward a persistent objective across turns instead of stopping after one answer. Hermes judges after each turn and auto-queues continuation until the goal is achieved, paused/cleared, preempted by the user, or the turn budget is exhausted.

Subcommands:
- `/goal` or `/goal status` — show active goal status.
- `/goal pause` — pause auto-continuation without clearing.
- `/goal resume` — resume the goal and reset the turn counter; send a follow-up like `continue` to kick it off.
- `/goal clear` — clear the active goal. `/goal stop` and `/goal done` are accepted aliases.

Config: `goals.max_turns` controls the default continuation budget; local default observed on 2026-05-01 was 20 turns.

### Configuration
```
/config              Show config (CLI)
/model [name]        Show or change model
/provider            Show provider info
/personality [name]  Set personality
/reasoning [level]   Set reasoning (none|minimal|low|medium|high|xhigh|show|hide)
/verbose             Cycle: off → new → all → verbose
/voice [on|off|tts]  Voice mode
/yolo                Toggle approval bypass
/skin [name]         Change theme (CLI)
/statusbar           Toggle status bar (CLI)
```

### Tools & Skills
```
/tools               Manage tools (CLI)
/toolsets            List toolsets (CLI)
/skills              Search/install skills (CLI)
/skill <name>        Load a skill into session
/cron                Manage cron jobs (CLI)
/reload-mcp          Reload MCP servers
/plugins             List plugins (CLI)
```

### Gateway
```
/approve             Approve a pending command (gateway)
/deny                Deny a pending command (gateway)
/restart             Restart gateway (gateway)
/sethome             Set current chat as home channel (gateway)
/update              Update Hermes to latest (gateway)
/platforms (/gateway) Show platform connection status (gateway)
```

### Utility
```
/branch (/fork)      Branch the current session
/btw                 Ephemeral side question (doesn't interrupt main task)
/fast                Toggle priority/fast processing
/browser             Open CDP browser connection
/history             Show conversation history (CLI)
/save                Save conversation to file (CLI)
/paste               Attach clipboard image (CLI)
/image               Attach local image file (CLI)
```

### Info
```
/help                Show commands
/commands [page]     Browse all commands (gateway)
/usage               Token usage
/insights [days]     Usage analytics
/status              Session info (gateway)
/profile             Active profile info
```

### Exit
```
/quit (/exit, /q)    Exit CLI
```

---

## Key Paths & Config

```
~/.hermes/config.yaml       Main configuration
~/.hermes/.env              API keys and secrets
~/.hermes/auth.json         OAuth tokens and credential pools
~/.hermes/SOUL.md           Global personality/voice identity layer
~/.hermes/memories/         Durable MEMORY.md and USER.md snapshots
$HERMES_HOME/skills/        Installed skills (SKILL.md plus references/scripts/assets)
~/.hermes/sessions/         Session transcripts and per-platform session metadata
~/.hermes/state.db          SQLite/FTS session and memory/search state
~/.hermes/cron/             Scheduled jobs and cron output/state
~/.hermes/logs/             Gateway, agent, and error logs
~/.hermes/plugins/          Installed/managed plugins, when enabled
~/.hermes/hermes-agent/     Source code (if git-installed)
```

Profiles use `~/.hermes/profiles/<name>/` with the same layout.

### Context Files / Identity Files

Hermes core currently supports these context files:
- `~/.hermes/SOUL.md` or `$HERMES_HOME/SOUL.md`: global personality/voice layer, loaded as primary identity when context files are not skipped. Hermes does not scan the workspace/project root for `SOUL.md`.
  - For Max's host-role SOUL versioning and scheduled Dream Mode / multiplicity self-maintenance pattern, see `references/soul-dream-mode.md`. Use it when editing SOUL.md, setting up MacBook-vs-mini-vs-subagent identity variants, or scheduling dream/reflection jobs.
  - Max fleet convention: MacBook Pro/orchestrator uses v2; Mac minis/local operators use v3; subagents use v1. See `references/soul-versioning-and-research.md` for the versioning workflow, public SOUL.md research sources, and safe update procedure.
- `.hermes.md` / `HERMES.md`: project instructions; discovered from the working directory and walking up to the git root.
- `AGENTS.md` / `CLAUDE.md`: project instructions; discovered from the startup working directory and progressively in subdirectories.
- `.cursorrules` and `.cursor/rules/*.mdc`: Cursor-compatible project rules.

OpenClaw-style `IDENTITY.md` and `TOOLS.md` are useful durable artifacts under `~/.hermes/` (and Honcho/OpenClaw-style seeding may recognize them), but Hermes core does not currently auto-inject them into every prompt. If they need prompt weight, fold the critical bits into `SOUL.md`, memory, or a supported project context file, or patch Hermes to load them explicitly.

### Config Sections

Edit with `hermes config edit` or `hermes config set section.key value`.

| Section | Key options |
|---------|-------------|
| `model` | `default`, `provider`, `base_url`, `api_key`, `context_length` |
| `agent` | `max_turns` (90), `tool_use_enforcement` |
| `terminal` | `backend` (local/docker/ssh/modal), `cwd`, `timeout` (180) |
| `compression` | `enabled`, `threshold` (0.50), `target_ratio` (0.20) |
| `display` | `skin`, `tool_progress`, `show_reasoning`, `show_cost` |
| `stt` | `enabled`, `provider` (local/groq/openai/mistral) |
| `tts` | `provider` (edge/elevenlabs/openai/minimax/mistral/neutts) |
| `memory` | `memory_enabled`, `user_profile_enabled`, `provider` |
| `security` | `tirith_enabled`, `website_blocklist` |
| `delegation` | `model`, `provider`, `base_url`, `api_key`, `max_iterations` (50), `reasoning_effort` |
| `checkpoints` | `enabled`, `max_snapshots` (50) |

Full config reference: https://hermes-agent.nousresearch.com/docs/user-guide/configuration

### Providers

20+ providers supported. Set via `hermes model` or `hermes setup`.

| Provider | Auth | Key env var |
|----------|------|-------------|
| OpenRouter | API key | `OPENROUTER_API_KEY` |
| Anthropic | API key | `ANTHROPIC_API_KEY` |
| Nous Portal | OAuth | `hermes auth` |
| OpenAI Codex | OAuth | `hermes auth` |
| GitHub Copilot | Token | `COPILOT_GITHUB_TOKEN` |
| Google Gemini | API key | `GOOGLE_API_KEY` or `GEMINI_API_KEY` |
| DeepSeek | API key | `DEEPSEEK_API_KEY` |
| xAI / Grok | API key | `XAI_API_KEY` |
| Hugging Face | Token | `HF_TOKEN` |
| Z.AI / GLM | API key | `GLM_API_KEY` |
| MiniMax | API key | `MINIMAX_API_KEY` |
| MiniMax CN | API key | `MINIMAX_CN_API_KEY` |
| Kimi / Moonshot | API key | `KIMI_API_KEY` |
| Alibaba / DashScope | API key | `DASHSCOPE_API_KEY` |
| Xiaomi MiMo | API key | `XIAOMI_API_KEY` |
| Kilo Code | API key | `KILOCODE_API_KEY` |
| AI Gateway (Vercel) | API key | `AI_GATEWAY_API_KEY` |
| OpenCode Zen | API key | `OPENCODE_ZEN_API_KEY` |
| OpenCode Go | API key | `OPENCODE_GO_API_KEY` |
| Qwen OAuth | OAuth | `hermes login --provider qwen-oauth` |
| Custom endpoint | Config | `model.base_url` + `model.api_key` in config.yaml |
| GitHub Copilot ACP | External | `COPILOT_CLI_PATH` or Copilot CLI |

Full provider docs: https://hermes-agent.nousresearch.com/docs/integrations/providers

### Toolsets

Enable/disable via `hermes tools` (interactive) or `hermes tools enable/disable NAME`.

| Toolset | What it provides |
|---------|-----------------|
| `web` | Web search and content extraction |
| `browser` | Browser automation (Browserbase, Camofox, or local Chromium) |
| `terminal` | Shell commands and process management |
| `file` | File read/write/search/patch |
| `code_execution` | Sandboxed Python execution |
| `vision` | Image analysis |
| `image_gen` | AI image generation |
| `tts` | Text-to-speech |
| `skills` | Skill browsing and management |
| `memory` | Persistent cross-session memory |
| `session_search` | Search past conversations |
| `delegation` | Subagent task delegation |
| `cronjob` | Scheduled task management |
| `clarify` | Ask user clarifying questions |
| `messaging` | Cross-platform message sending |
| `search` | Web search only (subset of `web`) |
| `todo` | In-session task planning and tracking |
| `rl` | Reinforcement learning tools (off by default) |
| `moa` | Mixture of Agents (off by default) |
| `homeassistant` | Smart home control (off by default) |

Tool changes take effect on `/reset` (new session). They do NOT apply mid-conversation to preserve prompt caching.

---

## Voice & Transcription

### STT (Voice → Text)

Voice messages from messaging platforms are auto-transcribed.

Provider priority (auto-detected):
1. **Local faster-whisper** — free, no API key: `pip install faster-whisper`
2. **Groq Whisper** — free tier: set `GROQ_API_KEY`
3. **OpenAI Whisper** — paid: set `VOICE_TOOLS_OPENAI_KEY`
4. **Mistral Voxtral** — set `MISTRAL_API_KEY`

Config:
```yaml
stt:
  enabled: true
  provider: local        # local, groq, openai, mistral
  local:
    model: base          # tiny, base, small, medium, large-v3
```

### TTS (Text → Voice)

| Provider | Env var | Free? |
|----------|---------|-------|
| Edge TTS | None | Yes (default) |
| ElevenLabs | `ELEVENLABS_API_KEY` | Free tier |
| OpenAI | `VOICE_TOOLS_OPENAI_KEY` | Paid |
| MiniMax | `MINIMAX_API_KEY` | Paid |
| Mistral (Voxtral) | `MISTRAL_API_KEY` | Paid |
| NeuTTS (local) | None (`pip install neutts[all]` + `espeak-ng`) | Free |

Voice commands: `/voice on` (voice-to-voice), `/voice tts` (always voice), `/voice off`.

---

## Spawning Additional Hermes Instances

Run additional Hermes processes as fully independent subprocesses — separate sessions, tools, and environments.

### When to Use This vs delegate_task

| | `delegate_task` | Spawning `hermes` process |
|-|-----------------|--------------------------|
| Isolation | Separate conversation, shared process | Fully independent process |
| Duration | Minutes (bounded by parent loop) | Hours/days |
| Tool access | Subset of parent's tools | Full tool access |
| Interactive | No | Yes (PTY mode) |
| Use case | Quick parallel subtasks | Long autonomous missions |

### One-Shot Mode

```
terminal(command="hermes chat -q 'Research GRPO papers and write summary to ~/research/grpo.md'", timeout=300)

# Background for long tasks:
terminal(command="hermes chat -q 'Set up CI/CD for ~/myapp'", background=true)
```

### Interactive PTY Mode (via tmux)

Hermes uses prompt_toolkit, which requires a real terminal. Use tmux for interactive spawning:

```
# Start
terminal(command="tmux new-session -d -s agent1 -x 120 -y 40 'hermes'", timeout=10)

# Wait for startup, then send a message
terminal(command="sleep 8 && tmux send-keys -t agent1 'Build a FastAPI auth service' Enter", timeout=15)

# Read output
terminal(command="sleep 20 && tmux capture-pane -t agent1 -p", timeout=5)

# Send follow-up
terminal(command="tmux send-keys -t agent1 'Add rate limiting middleware' Enter", timeout=5)

# Exit
terminal(command="tmux send-keys -t agent1 '/exit' Enter && sleep 2 && tmux kill-session -t agent1", timeout=10)
```

### Multi-Agent Coordination

```
# Agent A: backend
terminal(command="tmux new-session -d -s backend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t backend 'Build REST API for user management' Enter", timeout=15)

# Agent B: frontend
terminal(command="tmux new-session -d -s frontend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t frontend 'Build React dashboard for user management' Enter", timeout=15)

# Check progress, relay context between them
terminal(command="tmux capture-pane -t backend -p | tail -30", timeout=5)
terminal(command="tmux send-keys -t frontend 'Here is the API schema from the backend agent: ...' Enter", timeout=5)
```

### Session Resume

```
# Resume most recent session
terminal(command="tmux new-session -d -s resumed 'hermes --continue'", timeout=10)

# Resume specific session
terminal(command="tmux new-session -d -s resumed 'hermes --resume 20260225_143052_a1b2c3'", timeout=10)
```

### Tips

- **Prefer `delegate_task` for quick subtasks** — less overhead than spawning a full process
- **Use `-w` (worktree mode)** when spawning agents that edit code — prevents git conflicts
- **Set timeouts** for one-shot mode — complex tasks can take 5-10 minutes
- **Use `hermes chat -q` for fire-and-forget** — no PTY needed
- **Use tmux for interactive sessions** — raw PTY mode has `\r` vs `\n` issues with prompt_toolkit
- **For scheduled tasks**, use the `cronjob` tool instead of spawning — handles delivery and retry

### Current Delegation / Swarm Notes

For Max's long or multi-part tasks, proactively choose background continuation or subagents before the parent turn hits tool-call/iteration pressure. If a task has many checks, file edits, browser verification, web research, remote inspection, config changes, and reporting, do not rely on one foreground loop to finish everything. Max explicitly dislikes Telegram being blocked by tool-by-tool foreground work. Either split bounded subtasks with `delegate_task`, spawn/tmux a durable Hermes process, or dispatch remote background workers with one self-contained prompt plus report-file output. See `references/long-running-task-continuation.md` for the field-tested configuration and handoff pattern, `references/background-agent-routing-cursor-sdk.md` for the MiniMax/background-worker and Cursor SDK/cloud-agent routing pattern, and `references/context-hygiene-delegation-compaction.md` for the parent-context hygiene pattern from the compression/delegation tuning session.

Max-specific orchestration correction: the Telegram/parent agent is the controller, not the worker. For multi-thread asks, keep a visible task board, route each thread to mini/background workers when it is not a short foreground lookup, and come back with consolidated completion replies per thread. Do not abandon earlier asks when a new prompt arrives, and do not quietly convert orchestration into parent-side command-by-command execution. If a user says stop, first stop/poll/list background processes and then hold.

Context-hygiene correction: Max expects heavy research, web searches, docs reconnaissance, broad file scans, and skill-discovery passes to run in worker lanes when possible so the parent context stays small. The parent should route, synthesize compact evidence, and verify only decisive claims. Do not let the parent become the research transcript. When tuning Hermes for this, avoid over-eager compression (e.g. thresholds around 0.38) and overly large protected tails; prefer later compression, smaller protected tails, bounded leaf workers, and artifact/report-file handoffs for large findings.

Before gateway, network, VPN, daemon, scheduler, or other maintenance that could interrupt active agents, use a drain/queue coordinator rather than direct restart commands. On Max's machine this is currently `~/.local/bin/maintctl`; see `references/safe-maintenance-coordinator.md` for the field-tested pattern, regression tests, Mission Control integration, and pitfalls.

For Hermes swarms, first decide whether the work is bounded inside the current parent turn or must survive independently:

- Use `delegate_task` for bounded in-turn parallelism. It is synchronous, not durable, and active children are interrupted when the parent is interrupted.
- Use spawned `hermes` processes, tmux, `hermes -w`, or Hermes cron for durable/long-running agents.
- Subagents start with fresh context; pass all required facts in `goal` and `context`. Do not rely on them knowing parent conversation history.
- Batch delegation defaults to `delegation.max_concurrent_children: 3` and can be raised; there is no hard ceiling, but cost and provider pressure scale quickly.
- Nested orchestration is opt-in: `role="orchestrator"` plus `delegation.max_spawn_depth: 2` or `3`. The default `max_spawn_depth: 1` is flat parent→leaf only, so `role="orchestrator"` is effectively a no-op at defaults.
- Leaf subagents cannot call `delegate_task`, `clarify`, `memory`, `send_message`, or `execute_code`. Orchestrator children may retain `delegate_task` only within the depth cap.
- Useful current config keys include `delegation.child_timeout_seconds`, `reasoning_effort`, `max_concurrent_children`, `max_spawn_depth`, `orchestrator_enabled`, `inherit_mcp_toolsets`, and `subagent_auto_approve`.
- For OpenClaw comparisons and cross-runtime swarm setup, see the operations skill reference `hermes-agent-operations/references/agent-swarms-hermes-openclaw.md`.
- OpenHands orchestration is available as an official optional skill, not installed by default: `hermes skills install official/autonomous-ai-agents/openhands`. Source-backed probe on 2026-06-04: the skill is bundled under `optional-skills/autonomous-ai-agents/openhands`, Hermes security scan marked it SAFE, and the upstream CLI can be sandbox-installed with `UV_TOOL_DIR=$SANDBOX/uv-tools UV_TOOL_BIN_DIR=$SANDBOX/uv-bin uv tool install openhands --python 3.12`; `openhands --version` returned `OpenHands CLI 1.16.0`. Do not run unattended headless tasks without disposable model credentials: `--headless` auto-approves actions and needs `--override-with-envs` plus `LLM_MODEL`/`LLM_API_KEY`.

---

## Troubleshooting

### Disk full / temporary directory failures

If Hermes tools or Python fail with `No usable temporary directory`, `No space left on device`, or shell wrappers cannot write under `/var/folders/.../T`, check disk before debugging the agent logic:

```bash
df -h / /tmp /var/tmp
du -sh ~/.hermes ~/.hermes/* 2>/dev/null | sort -h | tail -20
```

Field-tested on Max's MBP: runaway duplicate skill-sync backups under `~/.hermes/backups/skills-local-before-sync-*` can consume hundreds of GB. See `references/skill-sync-backup-runaway.md` for the full triage/fix runbook.

Core pattern:

1. Confirm exact size pressure:
   ```bash
   du -sh "$HOME/.hermes/backups" "$HOME/.hermes" 2>/dev/null || true
   du -sh "$HOME/.hermes/backups"/* 2>/dev/null | sort -h | tail -30
   find "$HOME/.hermes/backups" -maxdepth 1 -type d -name 'skills-local-before-sync-*' -print | sort | tail -20
   ```
2. Identify the generator and schedule before deleting, usually `~/.hermes/scripts/hermes_skill_fleet_sync.sh` plus `~/Library/LaunchAgents/com.hermes.skill-fleet-sync.plist`:
   ```bash
   launchctl print "gui/$(id -u)/com.hermes.skill-fleet-sync" 2>/dev/null | sed -n '1,120p' || true
   tail -180 "$HOME/.hermes/logs/hermes-skill-fleet-sync.log" 2>/dev/null || true
   ps -axo pid,ppid,etime,stat,command | egrep -i '[h]ermes_skill_fleet_sync|[r]sync' | head -120
   ```
3. Emergency cleanup: keep the latest few and delete older duplicates:
   ```bash
   python3 - <<'PY'
   from pathlib import Path
   import shutil
   base=Path.home()/'.hermes/backups'
   items=sorted([p for p in base.iterdir() if p.is_dir() and p.name.startswith('skills-local-before-sync-')], key=lambda p:p.name)
   for p in items[:-3]:
       shutil.rmtree(p)
   print(f'kept {len(items[-3:])}, removed {max(0, len(items)-3)}')
   PY
   ```
4. Durable fix: patch the sync script so local backups default off, keep count defaults to 3, and pruning runs every sync even when backups are disabled.

Re-run `df -h /` and the failed tool after cleanup, and report before/after sizes plus whether a live runaway process remains.

### Voice not working
1. Check `stt.enabled: true` in config.yaml
2. Verify provider: `pip install faster-whisper` or set API key
3. In gateway: `/restart`. In CLI: exit and relaunch.

### Tool not available
1. `hermes tools` — check if toolset is enabled for your platform
2. Some tools need env vars (check `.env`)
3. `/reset` after enabling tools

### Model/provider issues
1. `hermes doctor` — check config and dependencies
2. `hermes login [--provider P]` / `hermes auth add <provider> --type oauth` —
   re-authenticate OAuth providers. For subscription providers, "logged in" is
   not proof: `hermes auth status <provider>` only reports token presence, and a
   device-code approval silently inherits whatever account the browser held. If a
   fresh Codex credential still yields `not entitled to <model>` (400) or a
   429 with a multi-week reset, the login belongs to the WRONG ChatGPT account.
   Decode `chatgpt_account_id` + `chatgpt_plan_type` from the stored token and
   compare with `~/.codex/auth.json`, then re-approve in a private window. Full
   procedure: `hermes-config-provider-diagnostics` Class 7.
3. Check `.env` has the right API key
4. **Copilot 403**: `gh auth login` tokens do NOT work for Copilot API. You must use the Copilot-specific OAuth device code flow via `hermes model` → GitHub Copilot.
5. **Main-chat fallback is separate from auxiliary fallback.** If GPT/OpenAI-Codex hits `HTTP 429 usage_limit_reached`, `auxiliary.compression.fallback_providers` will not save the main turn. Configure top-level `fallback_providers`, e.g. MiniMax, and verify with a real `hermes chat` plus `_try_activate_fallback()` smoke test. See `references/main-chat-fallback-and-telegram-progress.md`.
6. **Telegram progress for Max should be human-intent status, not raw tool spam.** Keep `display.platforms.telegram.tool_progress: off` if desired, but still emit concise status when checking/working/degraded/done: `👀`, `⏳`, `⚠️`, `✅`. Fallback switches should be user-visible, e.g. `🔄 Primary model failed — switching to fallback: MiniMax-M2.7 via minimax`.

### Changes not taking effect
- **Tools/skills:** `/reset` starts a new session with updated toolset
- **Config changes:** In gateway: `/restart`. In CLI: exit and relaunch.
- **Code changes:** Restart the CLI or gateway process. On Max's machine, do not hard-restart a hot gateway just because code changed during autoupdate; queue/notify a safe restart unless the restart is required and Max has been notified.
- **Context engine plugins:** Installing a context-engine plugin is a two-part activation. Enable the plugin itself with `hermes plugins enable <plugin-name>`, then set the runtime engine name under `context.engine` in `~/.hermes/config.yaml`. These names may differ. Example: the `hermes-lcm` plugin installs under the plugin name `hermes-lcm`, but the runtime context engine selector is `lcm`, so the correct config is:
```yaml
plugins:
  enabled:
    - hermes-lcm
context:
  engine: lcm
```
If you set `context.engine: hermes-lcm`, Hermes will not select the plugin's context engine correctly. After changing context engines, start a fresh CLI session (`/reset` or relaunch Hermes).

### Skills not showing
1. `hermes skills list` — verify installed
2. `hermes skills config` — check platform enablement
3. Load explicitly: `/skill name` or `hermes -s name`
4. For external skill directories, verify the YAML shape directly after using `hermes config set`. A field-tested failure mode is `hermes config set skills.external_dirs '["$HOME/.agents/skills"]'` writing a quoted scalar instead of a YAML list, so Hermes silently does not load the directory. The working shape is:
```yaml
skills:
  external_dirs:
    - /absolute/path/to/.agents/skills
```
After fixing, re-run `hermes skills list | grep <skill>` from the concrete venv entrypoint on each host.

### Gateway issues
Check logs first:
```bash
grep -i "failed to send\|error" ~/.hermes/logs/gateway.log | tail -20
```

Common gateway problems:
- **Gateway dies on SSH logout**: Enable linger: `sudo loginctl enable-linger $USER`
- **Gateway dies on WSL2 close**: WSL2 requires `systemd=true` in `/etc/wsl.conf` for systemd services to work. Without it, gateway falls back to `nohup` (dies when session closes).
- **Gateway crash loop**: Reset the failed state: `systemctl --user reset-failed hermes-gateway`

### Matrix gateway / Element notifications

For Hermes notifications delivered to Element/iPhone, prefer the Matrix runtime env keys below. If the homeserver is self-hosted on a VPS, keep Synapse/server ownership separate from Hermes gateway ownership; the VPS can host Matrix while the Mac mini continues to own WhatsApp/Telegram gateway receive paths.

```env
MATRIX_HOMESERVER=https://matrix.example.com
MATRIX_USER_ID=@hermes:matrix.example.com
MATRIX_ACCESS_TOKEN=...
MATRIX_HOME_ROOM=!roomid:matrix.example.com
MATRIX_HOME_ROOM_NAME=Hermes_Leads
MATRIX_ENCRYPTION=false
MATRIX_REQUIRE_MENTION=false
MATRIX_FREE_RESPONSE_ROOMS=!roomid:matrix.example.com
MATRIX_ALLOWED_ROOMS=!roomid:matrix.example.com
MATRIX_ALLOWED_USERS=@max:matrix.example.com
```

Pitfalls:
- If Matrix transport is connected but Hermes does not reply, distinguish sync/listening from user authorization. Check gateway logs for `Unauthorized user: @... on matrix`; if present, add the human Matrix ID to `MATRIX_ALLOWED_USERS` for future restarts or approve it in the pairing store for live authorization, then verify with a unique marker reply.
- A stale pairing code may disappear by the time `hermes pairing approve matrix <CODE>` runs; `hermes pairing list` can show no pending requests even though the earlier chat saw a code. In that case, use the durable allowlist (`MATRIX_ALLOWED_USERS`) or re-trigger a fresh Matrix message/pairing request rather than chasing the expired code.
- If Element says “Registration has been disabled on this homeserver”, do not enable public registration as the first fix. On private Hermes/Synapse homeservers this is usually correct: the user is in Create account instead of Sign in. Tell them to use Sign in with the pre-created Matrix ID/password, and verify via the Matrix login API without printing tokens/passwords if needed.
- If you need to source `.env` from shell during verification, avoid bare spaces in values such as `MATRIX_HOME_ROOM_NAME=Hermes Leads`; use `Hermes_Leads` or quote consistently.
- Sync only Matrix runtime keys across hosts unless the user explicitly wants gateway ownership moved. Do not blindly copy Telegram/WhatsApp tokens to every host.
- Verify with an actual Matrix send-and-reply proof marker, not just `gateway status` or a one-way Matrix `send` request.
- For Matrix channel-coverage audits, keep three views separate:
  1. Runtime env/config allowlists: `MATRIX_HOME_ROOM`, `MATRIX_ALLOWED_USERS`, `MATRIX_ALLOWED_ROOMS`, `MATRIX_FREE_RESPONSE_ROOMS`, `MATRIX_REQUIRE_MENTION`, `MATRIX_REACTIONS`.
  2. Hermes target discovery: `~/.hermes/channel_directory.json` may list only the DM/home room even when the bot account has joined many Matrix rooms; explicit `matrix:!roomid:server` sends can still work if the room is joined and power levels permit it.
  3. Actual Matrix server state: use the bot access token only for non-secret read checks such as `/account/whoami`, `/joined_rooms`, room name/alias/member count, and `m.room.power_levels`. Do not print the token.
- Inbound Matrix replies are additionally gated by pairing/authorization and room policy. If `MATRIX_ALLOWED_ROOMS` is non-empty, non-DM room messages outside that set are ignored even from an allowed user. `MATRIX_REQUIRE_MENTION=false` removes mention gating only after the allowed-room check has passed.
- Matrix progress/status emojis are implemented as lifecycle reactions in `gateway/platforms/matrix.py`: transient 👀 on processing start, then ✅ on success or ❌ on failure. `MATRIX_REACTIONS` defaults to enabled unless set false. A completed historical proof can be checked by reading room timeline reaction events around a unique marker; the 👀 may have been redacted after completion.

### Platform-specific issues
- **OpenAI-Codex / ChatGPT `cyber_policy` false-positive flags**: If a request fails with `This content was flagged for possible cybersecurity risk`, inspect `~/.hermes/logs/errors.log`, `agent.log`, `gateway.error.log`, and matching `~/.hermes/sessions/request_dump*.json` before guessing. Request dumps may store the payload in `request.body.input` rather than `messages`; parse both and identify the exact prompt/tool-call bundle. Triggers seen in practice include phrases like `probe public API`, `infer routes`, large browser/scraping histories, social-platform automation, and temporary public tunnel context. For recurring cron jobs that produced the flag, pause them before reporting and only resume after prompt/model sanitization. The separate ChatGPT banner `Your conversations have multiple flags for possible cybersecurity risk` is account/provider metadata: Hermes can hide it locally in the Codex stream/final text, but cannot disable the upstream extra checks/latency except by switching provider/model or getting Trusted Access.
- **Telegram bot shows as configured but `send_message list` finds no targets**: The bot token may be valid and the gateway may be running, but Hermes will not discover a Telegram DM/group until that chat has actually sent the bot a message at least once. Verify with Telegram `getUpdates` if needed. If the bot replies with a pairing code, approve it with `hermes pairing approve telegram <CODE>` — the CLI accepts only `platform` and `code`, not trailing notes.
- **Telegram “not working” while `send_message` succeeds**: Distinguish transport from agent processing. First run `send_message(action='list')`, send a harmless DM test, verify Bot API `getMe`/`getWebhookInfo` without printing tokens, and inspect gateway logs for the inbound message. If Bot API/send path succeeds and logs show `inbound message` followed by tool calls/session updates but no `response ready`, the bot is alive and the active Telegram task is slow/stalled. Report that honestly instead of restarting immediately; only restart/stop after checking for hot sessions and warning that it will abort the active task.
### Platform-specific issues
- **Discord bot/channel missing from Hermes targets**: Treat this as a gateway/auth/config triage, not a browser problem. First run `send_message(action='list')` or `hermes gateway status` and inspect `~/.hermes/.env` for `DISCORD_BOT_TOKEN` (redact value). If no Discord targets appear and `DISCORD_BOT_TOKEN` is absent, Hermes is not connected to Discord yet even if gstack/browser has the Discord web UI open. Set the target channel explicitly with `hermes config set discord.allowed_channels <channel_id>` on every host/profile that should respond, then add each bot token to that host's `~/.hermes/.env`, verify the bot is invited to the server/channel, enable Message Content Intent, and restart/queue-restart the gateway only after checking for hot sessions.
- **Discord bot silent**: Must enable **Message Content Intent** in Bot → Privileged Gateway Intents.
- **Slack bot only works in DMs**: Must subscribe to `message.channels` event. Without it, the bot ignores public channels.
- **Telegram gateway says token is invalid, but manual API checks worked earlier**: Check whether `~/.hermes/.env` contains a redacted placeholder like `TELEGRAM_BOT_TOKEN=***` or a shortened token with `...` instead of the full BotFather token. This can happen after careless manual/scripted edits to `.env`. Restore the full token exactly, then `hermes gateway restart`. Verify with both `hermes gateway status` and a direct `getMe` call using the Hermes venv Python if needed.
- **Windows HTTP 400 "No models provided"**: Config file encoding issue (BOM). Ensure `config.yaml` is saved as UTF-8 without BOM.

  2. Inspect `~/.hermes/logs/gateway.error.log` for allowlist warnings like `No user allowlists configured`.
  3. Verify the bot token directly with Telegram using the Hermes venv Python (`.../venv/bin/python`) and Bot API methods like `getMe`, `getWebhookInfo`, and `getUpdates`.
  4. If `getUpdates` returns `0`, the bot has not seen any chats yet — message the bot directly in Telegram first so Hermes can discover the chat.
  5. If allowlists are enabled, set `TELEGRAM_ALLOWED_USERS=<your_numeric_user_id>` in `~/.hermes/.env` (or temporarily `GATEWAY_ALLOW_ALL_USERS=true` for testing), then restart the gateway.
  6. Re-run `hermes gateway restart` and `send_message(action='list')` to confirm discovery.
  7. `getMe` also reveals the bot username, which is useful for telling the user exactly which bot to message.
- **Windows HTTP 400 "No models provided"**: Config file encoding issue (BOM). Ensure `config.yaml` is saved as UTF-8 without BOM.

### Auxiliary models not working
If `auxiliary` tasks (vision, compression, session_search) fail silently, the `auto` provider can't find a backend. Either set `OPENROUTER_API_KEY` or `GOOGLE_API_KEY`, or explicitly configure each auxiliary task's provider:
```bash
hermes config set auxiliary.vision.provider <your_provider>
hermes config set auxiliary.vision.model <model_name>
```

### Checking model usage in observability events
To verify which models were actually used in past sessions (useful for confirming fallback behavior or diagnosing unexpected model usage), see `references/checking-model-usage.md`.
```
For context compression/provider-fallback incidents, load `references/context-compression-lcm-provider-failures.md`. It now covers GLM/Z.AI balance failures, Gemini→MiniMax→NVIDIA compression fallback, forced-failure smoke tests, repeated subagent compaction warnings, and the difference between scheduled autoupdate succeeding versus hot gateway sessions still running old imports.

Additional field-tested checks:
- **Verify providers with real Hermes calls, not just raw API auth.** A key can authenticate successfully yet still fail generation because of provider-side balance/credit limits. Validate with a tiny one-shot command like:
```bash
hermes chat -q 'Reply with exactly OK' --provider gemini -m gemini-2.5-pro -Q
```
Then repeat for the exact providers/models you plan to assign to auxiliary tasks.
- **Kimi / Moonshot keys may need the Moonshot base URL override.** If a `KIMI_API_KEY` fails against the default coding endpoint but works on Moonshot's standard endpoint, set:
```bash
KIMI_BASE_URL=https://api.moonshot.ai/v1
```
- **Prefer only providers that succeed inside Hermes for active auxiliary tasks.** If Anthropic/Kimi authenticate but generation is quota- or balance-blocked, route the current auxiliary split to providers that actually completed a Hermes request (for example Gemini, Z.AI/GLM, or MiniMax) and keep the blocked providers as future fallbacks instead of primary aux backends.
- **OpenAI API keys and `openai` provider labels are not interchangeable across every Hermes surface.** A valid `OPENAI_API_KEY` can exist in `.env`, but some Hermes CLI/provider pickers may still expose OpenAI access via OpenRouter-compatible routing or Codex OAuth rather than a direct top-level `--provider openai` choice. Before assigning `provider: openai` in config, verify that the exact Hermes surface you plan to use actually accepts it.
- **Firecrawl is inactive on Max's machine.** Do not use Firecrawl as the default web research lane. Use gstack/browser first; if `web_search`/`web_extract` surface Firecrawl quota/credit errors, rotate immediately to gstack browser, direct HTTP/GitHub/API, Vercel browser/search if available, or Brave/manual alternatives. Keep Brave keys separately for manual rotation/reference if desired. If Firecrawl must be hard-disabled in Hermes code/config, set both `HERMES_DISABLE_FIRECRAWL=true` and `FIRECRAWL_DISABLED=true`, ensure `FIRECRAWL_API_KEY` is not exported, and make Firecrawl availability checks honor those flags before considering direct keys or managed tool-gateway access. The operational runbook lives in `hermes-agent-operations/references/firecrawl-disable-and-browser-first-web-research.md`.

---

## Where to Find Things

| Looking for... | Location |
|----------------|----------|
| Config options | `hermes config edit` or [Configuration docs](https://hermes-agent.nousresearch.com/docs/user-guide/configuration) |
| Available tools | `hermes tools list` or [Tools reference](https://hermes-agent.nousresearch.com/docs/reference/tools-reference) |
| Slash commands | `/help` in session or [Slash commands reference](https://hermes-agent.nousresearch.com/docs/reference/slash-commands) |
| Skills catalog | `hermes skills browse` or [Skills catalog](https://hermes-agent.nousresearch.com/docs/reference/skills-catalog) |
| Provider setup | `hermes model` or [Providers guide](https://hermes-agent.nousresearch.com/docs/integrations/providers) |
| Platform setup | `hermes gateway setup` or [Messaging docs](https://hermes-agent.nousresearch.com/docs/user-guide/messaging/) |
| MCP servers | `hermes mcp list` or [MCP guide](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp) |
| Profiles | `hermes profile list` or [Profiles docs](https://hermes-agent.nousresearch.com/docs/user-guide/profiles) |
| Cron jobs | `hermes cron list` or [Cron docs](https://hermes-agent.nousresearch.com/docs/user-guide/features/cron) |
| Memory | `hermes memory status` or [Memory docs](https://hermes-agent.nousresearch.com/docs/user-guide/features/memory) |
| Env variables | `hermes config env-path` or [Env vars reference](https://hermes-agent.nousresearch.com/docs/reference/environment-variables) |
| CLI commands | `hermes --help` or [CLI reference](https://hermes-agent.nousresearch.com/docs/reference/cli-commands) |
| Gateway logs | `~/.hermes/logs/gateway.log` |
| Session files | `~/.hermes/sessions/` or `hermes sessions browse` |
| Source code | `~/.hermes/hermes-agent/` |

---

## Contributor Quick Reference

For occasional contributors and PR authors. Full developer docs: https://hermes-agent.nousresearch.com/docs/developer-guide/

### Project Layout

```
hermes-agent/
├── run_agent.py          # AIAgent — core conversation loop
├── model_tools.py        # Tool discovery and dispatch
├── toolsets.py           # Toolset definitions
├── cli.py                # Interactive CLI (HermesCLI)
├── hermes_state.py       # SQLite session store
├── agent/                # Prompt builder, context compression, memory, model routing, credential pooling, skill dispatch
├── hermes_cli/           # CLI subcommands, config, setup, commands
│   ├── commands.py       # Slash command registry (CommandDef)
│   ├── config.py         # DEFAULT_CONFIG, env var definitions
│   └── main.py           # CLI entry point and argparse
├── tools/                # One file per tool
│   └── registry.py       # Central tool registry
├── gateway/              # Messaging gateway
│   └── platforms/        # Platform adapters (telegram, discord, etc.)
├── cron/                 # Job scheduler
├── tests/                # ~3000 pytest tests
└── website/              # Docusaurus docs site
```

Config: `~/.hermes/config.yaml` (settings), `~/.hermes/.env` (API keys).

### Adding a Tool (3 files)

**1. Create `tools/your_tool.py`:**
```python
import json, os
from tools.registry import registry

def check_requirements() -> bool:
    return bool(os.getenv("EXAMPLE_API_KEY"))

def example_tool(param: str, task_id: str = None) -> str:
    return json.dumps({"success": True, "data": "..."})

registry.register(
    name="example_tool",
    toolset="example",
    schema={"name": "example_tool", "description": "...", "parameters": {...}},
    handler=lambda args, **kw: example_tool(
        param=args.get("param", ""), task_id=kw.get("task_id")),
    check_fn=check_requirements,
    requires_env=["EXAMPLE_API_KEY"],
)
```

**2. Add to `toolsets.py`** → `_HERMES_CORE_TOOLS` list.

Auto-discovery: any `tools/*.py` file with a top-level `registry.register()` call is imported automatically — no manual list needed.

All handlers must return JSON strings. Use `get_hermes_home()` for paths, never hardcode `~/.hermes`.

### Adding a Slash Command

1. Add `CommandDef` to `COMMAND_REGISTRY` in `hermes_cli/commands.py`
2. Add handler in `cli.py` → `process_command()`
3. (Optional) Add gateway handler in `gateway/run.py`

All consumers (help text, autocomplete, Telegram menu, Slack mapping) derive from the central registry automatically.

### Agent Loop (High Level)

```
run_conversation():
  1. Build system prompt
  2. Loop while iterations < max:
     a. Call LLM (OpenAI-format messages + tool schemas)
     b. If tool_calls → dispatch each via handle_function_call() → append results → continue
     c. If text response → return
  3. Context compression triggers automatically near token limit
```

### Testing

```bash
python -m pytest tests/ -o 'addopts=' -q   # Full suite
python -m pytest tests/tools/ -q            # Specific area
```

- Tests auto-redirect `HERMES_HOME` to temp dirs — never touch real `~/.hermes/`
- Run full suite before pushing any change
- Use `-o 'addopts='` to clear any baked-in pytest flags

### Commit Conventions

```
type: concise subject line

Optional body.
```

Types: `fix:`, `feat:`, `refactor:`, `docs:`, `chore:`

### Key Rules

- **Never break prompt caching** — don't change context, tools, or system prompt mid-conversation
- **Message role alternation** — never two assistant or two user messages in a row
- Use `get_hermes_home()` from `hermes_constants` for all paths (profile-safe)
- Config values go in `config.yaml`, secrets go in `.env`
- New tools need a `check_fn` so they only appear when requirements are met
- Treat `write_file` as a whole-file replacement path. For small edits to existing files, prefer `patch`/V4A patches, inspect diffs, and verify readback. Known failure classes include config save wipe regressions, `read_file` line-number pollution, and truncation-overwrite workflows; do not overgeneralize broad social claims without primary evidence.

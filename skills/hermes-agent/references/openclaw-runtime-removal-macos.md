# OpenClaw/NanoClaw Runtime Removal on macOS while Preserving Hermes

Use when Max asks to remove OpenClaw/Open Claw/NanoClaw from a Mac, especially the MacBook Pro control plane, without uninstalling Hermes or deleting project documentation/repos.

## Field-tested session: 2026-05-01 MacBook Pro cleanup

Goal: remove OpenClaw runtime from the MacBook Pro while preserving Hermes as the orchestration control plane and leaving Mac mini/maxiclaw as the default execution worker.

### Discovery commands

```bash
hostname; whoami; date '+%Y-%m-%d %H:%M:%S %Z'; uptime
pmset -g assertions
pmset -g log | egrep -i ' Sleep | Wake | DarkWake | MaintenanceWake ' | tail -20
ps -axo pid,ppid,etime,stat,command | egrep -i '[o]penclaw|[n]anoclaw|[c]lawd|[c]law|[h]ermes'

{ ls ~/Library/LaunchAgents 2>/dev/null; ls /Library/LaunchAgents 2>/dev/null; ls /Library/LaunchDaemons 2>/dev/null; } | egrep -i 'openclaw|nanoclaw|clawd|claw'
for p in "$HOME/.codex/nanoclaw" "$HOME/.openclaw" "$HOME/.config/openclaw" "$HOME/.local/share/openclaw" "$HOME/Library/Application Support/OpenClaw"; do [ -e "$p" ] && echo "$p"; done
command -v openclaw || true; command -v openclaw-gateway || true; command -v claw || true
```

Also inspect local Hermes cron jobs for OpenClaw references before deleting anything:

```python
import json, pathlib
p=pathlib.Path.home()/'.hermes/cron/jobs.json'
if p.exists():
    data=json.loads(p.read_text())
    for job in data.get('jobs',[]):
        blob=json.dumps(job, ensure_ascii=False).lower()
        if any(s in blob for s in ['openclaw','open claw','nanoclaw','clawd']):
            print(job.get('id'), job.get('name'), job.get('enabled'), job.get('state'))
```

### Removal pattern

Archive rather than hard-delete runtime artifacts:

```bash
archive="$HOME/.hermes/archive/openclaw-removal-$(date '+%Y%m%d-%H%M%S')"
mkdir -p "$archive"
for label in com.max.codex.nanoclaw-heartbeat ai.openclaw.gateway openclaw-gateway; do
  launchctl bootout "gui/$(id -u)/$label" >/dev/null 2>&1 || true
  launchctl disable "gui/$(id -u)/$label" >/dev/null 2>&1 || true
done
for f in \
  "$HOME/Library/LaunchAgents/com.max.codex.nanoclaw-heartbeat.plist" \
  "$HOME/Library/LaunchAgents/ai.openclaw.gateway.plist" \
  "$HOME/Library/LaunchAgents/openclaw-gateway.plist"; do
  if [ -e "$f" ]; then mkdir -p "$archive/LaunchAgents"; mv "$f" "$archive/LaunchAgents/"; fi
done
for d in \
  "$HOME/.codex/nanoclaw" \
  "$HOME/.openclaw" \
  "$HOME/.config/openclaw" \
  "$HOME/.local/share/openclaw" \
  "$HOME/Library/Application Support/OpenClaw"; do
  if [ -e "$d" ]; then mkdir -p "$archive/runtime"; mv "$d" "$archive/runtime/"; fi
done
```

Do **not** delete repos, docs, images, or notes merely because filenames contain `openclaw` or `claw`; those may be source/history/website assets.

### Verification

Pass criteria:

- No OpenClaw/NanoClaw processes.
- No `openclaw`, `openclaw-gateway`, or broad `claw` executable on PATH.
- No runtime dirs in `~/.codex/nanoclaw`, `~/.openclaw`, `~/.config/openclaw`, `~/.local/share/openclaw`, or `~/Library/Application Support/OpenClaw`.
- No LaunchAgent plist files matching OpenClaw/NanoClaw remain.
- No local Hermes cron jobs reference OpenClaw/NanoClaw.
- Hermes gateway/processes are preserved unless the user explicitly asks to remove Hermes.

### macOS launchd override caveat

After removing plist files, `launchctl print gui/$(id -u)` may still show inert override rows like:

```text
"openclaw-gateway" => enabled
"ai.openclaw.gateway" => enabled
"com.max.codex.nanoclaw-heartbeat" => enabled
```

These can live in root-owned `/var/db/com.apple.xpc.launchd/disabled.<uid>.plist`; normal user writes may fail with `PermissionError(1, 'Operation not permitted')`. If there is no backing plist, no process, and no runtime dir, treat this as cosmetic/inert unless Max authorizes sudo/root cleanup.

### Host-role rule from this session

For Max's fleet: MBP/main Mac remains the orchestration/control plane; Mac mini/maxiclaw/workers perform default execution unless Max says to run locally/on his machine.

---
name: lossless-context-for-hermes-and-openclaw
description: Configure lossless context management for Hermes and OpenClaw, including the easy-to-miss activation details for hermes-lcm and practical subagent-friendly tuning for OpenClaw lossless-claw.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [context, memory, lcm, openclaw, hermes, subagents]
---

# Lossless Context for Hermes and OpenClaw

Use this skill when the goal is:
- keep active context clean
- avoid losing earlier conversation details
- support subagent-heavy workflows without polluting long-term context
- configure Hermes or OpenClaw with an LCM-style context engine

## What was learned

There are two important practical findings:

1. OpenClaw may already have `lossless-claw` installed and active, but still need tuning for subagent-heavy workflows.
2. Hermes `hermes-lcm` uses TWO names:
   - plugin name: `hermes-lcm`
   - runtime engine name: `lcm`

The second point is easy to get wrong. Enabling the plugin is not enough; `context.engine` must be set to `lcm`, not `hermes-lcm`.

## OpenClaw: verify and tune `lossless-claw`

### Verify installation and activation

```bash
openclaw plugins list
```

Look for:
- `lossless-claw` loaded/enabled
- context engine slot using `lossless-claw`

Also inspect config:

```bash
python3 - <<'PY'
import json
from pathlib import Path
p = Path('~/.openclaw/openclaw.json').expanduser()
obj = json.loads(p.read_text())
print(obj['plugins']['entries'].get('lossless-claw', {}))
print('contextEngine slot =', obj['plugins'].get('slots', {}).get('contextEngine'))
PY
```

### Useful OpenClaw tuning for subagent-heavy workflows

Recommended config keys under:
`plugins.entries.lossless-claw.config`

```json
{
  "skipStatelessSessions": true,
  "statelessSessionPatterns": ["agent:*:subagent:**"],
  "summaryModel": "minimax/MiniMax-M2.7",
  "expansionModel": "minimax/MiniMax-M2.7",
  "timezone": "America/Chicago",
  "newSessionRetainDepth": 2,
  "proactiveThresholdCompactionMode": "deferred",
  "promptAwareEviction": false
}
```

Those last two values match current lossless-claw defaults and are worth knowing because recent releases moved compaction toward deferred maintenance and disabled prompt-aware eviction by default.

Practical meaning:
- subagent sessions can read but do not pollute persistent context
- summarization and expansion are routed to a cheaper/faster working provider
- `/new` still preserves useful depth

If the expansion/summarization provider is not already trusted, add it to the OpenClaw plugin allowlist.

### Safety notes
- Back up `~/.openclaw/openclaw.json` before editing.
- Check that the database exists, usually `~/.openclaw/lcm.db`.
- If gateway/runtime health looks odd, verify service status separately rather than assuming LCM config is broken.

## Hermes: install and activate `hermes-lcm`

### Install plugin

```bash
hermes plugins install stephenschoettler/hermes-lcm
```

Then enable it:

```bash
hermes plugins enable hermes-lcm
```

### Critical activation detail

This plugin uses two names:
- plugin name: `hermes-lcm`
- context engine name: `lcm`

So the correct Hermes config is:

```yaml
plugins:
  enabled:
    - hermes-lcm

context:
  engine: lcm
```

NOT:

```yaml
context:
  engine: hermes-lcm
```

That wrong value is a common trap.

### Verify

```bash
hermes plugins list
```

Expect:
- `hermes-lcm` enabled

Then inspect config:

```bash
python3 - <<'PY'
from pathlib import Path
p = Path('~/.hermes/config.yaml').expanduser()
for i, line in enumerate(p.read_text(errors='replace').splitlines(), start=1):
    if line.strip() == 'context:' or 'engine:' in line:
        print(f'{i}|{line}')
PY
```

Expected:
- `context.engine: lcm`

### Session note
Plugin enablement takes effect on the next fresh Hermes session.
Use:
- `/reset`
- or restart Hermes CLI/gateway

## When to prefer this setup

Prefer LCM-style context when:
- tasks are long-running
- subagents are used frequently
- context truncation would be expensive
- you need drill-down retrieval of earlier details

## When not to overcomplicate

If tasks are short and straightforward, Hermes built-in compression + session search may be enough.
LCM is most valuable when context loss is a real operational problem.

## Practical recall fallback

When a user says something like "that was at the beginning of the chat" or disputes what the agent claims happened earlier:

1. try current-session LCM tools first:
   - `lcm_status`
   - `lcm_grep`
   - `lcm_describe`
   - `lcm_expand_query`
2. if the current-session LCM store is empty or not yet helpful, fall back immediately to `session_search`
3. use recent-session mode first if the current chat may have rolled into a new session id
4. if needed, run a focused keyword search and read the raw preview before answering

Practical lesson: do not confidently summarize "what happened earlier" from memory when the user is challenging the framing. Verify the session opening instruction and recent transcript evidence first.

## Related workflow

Pair this skill with:
- `task-preflight-and-live-research`

Recommended order:
1. preflight skills/tools
2. gather latest task-specific updates if the area is fast-moving
3. spawn subagents
4. rely on LCM to keep active context bounded without losing history

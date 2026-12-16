---
name: garrytan-gbrain-gstack-hermes-setup
description: Install and verify garrytan/gbrain and garrytan/gstack for Hermes on macOS, including the current Hermes-specific manual gstack layout and known gbrain CLI/linking quirks.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [gbrain, gstack, hermes, macos, setup, delegation]
---

# garrytan gbrain + gstack setup for Hermes

Use when the user wants `garrytan/gbrain` and `garrytan/gstack` installed and actually usable from Hermes, especially on macOS.

This is worth following exactly because the current path is not fully automated:
- `gstack ./setup --host hermes` does not install anything; it only prints instructions
- `gbrain bun link` can leave a non-executable linked CLI target
- even when `gbrain` is linked correctly, the shebang is `#!/usr/bin/env bun`, so Bun must actually be installed and reachable on PATH in the shell Hermes uses
- on macOS arm64, gstack compiled binaries may need ad-hoc codesigning before they run

## Use subagents

Default to 2 subagents so the parent thread stays lean:
1. gbrain install/config/verification
2. gstack Hermes-layout install/verification

## Preconditions

Expected local clone paths in this environment:
- gbrain repo: `/Users/maxsmacmini/Desktop/Projects/gbrain`
- gstack repo: `/Users/maxsmacmini/Desktop/Projects/gstack`

If paths differ, adapt all commands accordingly.

## Part 1: gbrain

### Install

First make sure Bun exists. On this machine, missing Bun was a real cause of `gbrain` looking broken even though the repo and symlink wiring were present.

Check:

```bash
command -v bun
bun --version
```

If Bun is missing on macOS, install it first:

```bash
brew install bun
```

Then from the repo:

```bash
cd /Users/maxsmacmini/Desktop/Projects/gbrain
bun install
bun link
```

Verify:

```bash
gbrain --version
```

### Pitfall: linked CLI may still fail in Hermes shell contexts

Even if `~/.bun/bin/gbrain` exists, `gbrain` can still fail in practice for two different reasons:
1. the symlink target is not executable
2. Bun or the linked CLI path is not on PATH in the shell Hermes is using

Check:

```bash
command -v bun
command -v gbrain
file ~/.bun/bin/gbrain
ls -l ~/.bun/bin/gbrain
readlink ~/.bun/bin/gbrain
```

If the target script is not executable, fix it:

```bash
chmod +x /Users/maxsmacmini/Desktop/Projects/gbrain/src/cli.ts
```

If `gbrain` itself is not discoverable from Hermes, expose the linked CLI on a stable PATH entry:

```bash
ln -sf /Users/maxsmacmini/.bun/bin/gbrain /usr/local/bin/gbrain
```

Re-verify:

```bash
gbrain --version
```

### Initialize local brain

Use local PGLite unless the user explicitly wants Supabase/shared remote:

```bash
gbrain init --pglite
```

Expected config path:
- `~/.gbrain/config.json`

Expected local DB path:
- `~/.gbrain/brain.pglite`

### Durable key configuration

Do not rely on shell exports if durable local config is possible.

If `~/.hermes/.env` already contains provider keys, safely source/copy them into `~/.gbrain/config.json` without exposing values. Add:
- `openai_api_key`
- `anthropic_api_key`

Reason: some gbrain CLI paths still effectively depend on provider keys being visible via process env semantics.

### Pitfall: config file alone may not be enough for CLI internals

In this repo state, patch `src/cli.ts` so startup hydrates:
- `OPENAI_API_KEY` from `~/.gbrain/config.json` `openai_api_key`
- `ANTHROPIC_API_KEY` from `~/.gbrain/config.json` `anthropic_api_key`

Only do this when the shell env does not already provide them.

Why: embedding/search paths may read `process.env` directly.

### Pitfall: stale database_path can point at another macOS user

On this machine, `~/.gbrain/config.json` once contained:

```json
"database_path": "/Users/maxpetrusenko/.gbrain/brain.pglite"
```

while the live account was `/Users/maxsmacmini`. Every `gbrain` command then failed with:

```text
EACCES: permission denied, mkdir '/Users/maxpetrusenko'
```

Before debugging migrations, providers, or PGLite, inspect config with secrets redacted and verify `database_path` points at the current `$HOME`:

```bash
python3 - <<'PY'
import json, pathlib
p=pathlib.Path.home()/'.gbrain/config.json'
data=json.loads(p.read_text())
print(data.get('engine'), data.get('database_path'))
PY
```

If it is stale, patch only the path, not secrets:

```bash
python3 - <<'PY'
import json, pathlib
p=pathlib.Path.home()/'.gbrain/config.json'
data=json.loads(p.read_text())
data['database_path']=str(pathlib.Path.home()/'.gbrain/brain.pglite')
p.write_text(json.dumps(data, indent=2))
PY

gbrain stats
```

A successful fix should make `gbrain stats`, `gbrain search`, and `gbrain put/get` work again.

### Minimal verification flow

Create/import a starter brain if needed, then verify all of these from a shell that does not rely on already-exported provider keys:

```bash
env -u OPENAI_API_KEY -u ANTHROPIC_API_KEY gbrain --version
env -u OPENAI_API_KEY -u ANTHROPIC_API_KEY gbrain doctor --fast
env -u OPENAI_API_KEY -u ANTHROPIC_API_KEY gbrain stats
env -u OPENAI_API_KEY -u ANTHROPIC_API_KEY gbrain put <slug> < page.md
gbrain get <slug>
gbrain search "distinctive terms"
```

For small operational facts discovered during Hermes work, write a compact Markdown page to `/tmp`, then `gbrain put` it under a stable slug and verify with `gbrain get`. Example from 2026-04-30: `x-operator-account-sources-agent-tool-monitoring` captured the `@garrytan`/`@steipete` bird polling lane for agent/tool monitoring.

Healthy-enough result on a tiny local brain:
- version works from the normal shell PATH
- doctor works using config-backed credentials
- stats show readable embedded content
- query returns content
- doctor may still warn about graph/timeline coverage or missing skills dir; that is not a setup failure

## Part 2: gstack for Hermes

### Build and generate Hermes-host skills

From the repo:

```bash
cd /Users/maxsmacmini/Desktop/Projects/gstack
bun install
bun run build
bun run gen:skill-docs --host hermes
```

Generated Hermes skill docs land under:
- `/Users/maxsmacmini/Desktop/Projects/gstack/.hermes/skills/`

### Important finding: no official Hermes installer yet

Do not assume `./setup --host hermes` performs installation.
Currently it only prints instructions and exits.

So install the Hermes layout manually from `hosts/hermes.ts`.

### Required installed layout

Read and honor `hosts/hermes.ts`:
- globalRoot: `.hermes/skills/gstack`
- linkingStrategy: `symlink-generated`
- runtime symlinks:
  - `bin`
  - `browse/dist`
  - `browse/bin`
  - `gstack-upgrade`
  - `ETHOS.md`
- runtime files:
  - `review/checklist.md`
  - `review/TODOS-format.md`

Install root should be:
- `~/.hermes/skills/gstack`

### Manual install shape

Create `~/.hermes/skills/gstack` and symlink it to repo-generated/runtime content:
- `SKILL.md` -> repo `.hermes/skills/gstack/SKILL.md`
- `bin` -> repo `bin`
- `browse/dist` -> repo `browse/dist`
- `browse/bin` -> repo `browse/bin`
- `gstack-upgrade` -> repo `gstack-upgrade`
- `ETHOS.md` -> repo `ETHOS.md`
- `review/checklist.md` -> repo `review/checklist.md`
- `review/TODOS-format.md` -> repo `review/TODOS-format.md`

Also link each generated Hermes skill dir into:
- `~/.hermes/skills/gstack-*`

### macOS arm64 pitfall: compiled binaries may be killed

If gstack compiled binaries exit with 137 / get killed, ad-hoc codesign them.

Targets that mattered here:
- `browse/dist/browse`
- `browse/dist/find-browse`
- `design/dist/design`
- `make-pdf/dist/pdf`
- `bin/gstack-global-discover`

Use the same remove-signature then sign approach:

```bash
codesign --remove-signature <binary> 2>/dev/null || true
codesign -s - -f <binary>
```

### Verification

Verify concrete runtime paths and commands, not just file presence:

```bash
test -e ~/.hermes/skills/gstack-review/SKILL.md
~/.hermes/skills/gstack/bin/gstack-global-discover --help
~/.hermes/skills/gstack/browse/dist/browse --help
```

A successful install means:
- root runtime exists under `~/.hermes/skills/gstack`
- generated skills are discoverable under `~/.hermes/skills/gstack-*`
- runtime helper commands execute

## Update behavior on this machine

Do not assume either tool auto-updates daily after installation.

Current proven defaults here:
- gstack: `update_check` may be enabled, but `auto_upgrade` is false unless explicitly set
- gstack: no daily Hermes cron, user crontab entry, or launchd job performs upgrades by default
- gbrain: no daily update checker or autopilot install exists by default
- `gbrain autopilot --status` is the quick check for whether gbrain background maintenance is actually installed

So if the user wants daily check-only or daily auto-update behavior, wire that separately. Installation alone does not provide it.

## What to tell the user

Report plainly:
- gbrain is configured and verified
- gstack is configured for Hermes and verified
- Hermes-side gstack install is currently manual because upstream installer support is not implemented yet
- any remaining doctor warnings on a tiny local gbrain are non-blocking

## Notes

- Prefer durable config over one-off shell workarounds.
- Do not print secret values.
- For multi-part work, split gbrain and gstack into separate subagents by default.

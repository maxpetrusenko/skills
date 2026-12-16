---
name: orca-fleet
description: Max fleet rules for Orca orchestration from Hermes on maxiclaw. Load together with orchestration and orca-cli whenever starting Orca workers on maxiclaw or uniclaw.
---
# Orca fleet rules (maxiclaw coordinator)

Hosts
- Coordinator: this machine (maxiclaw). Saved environment: `uniclaw` (ws://100.78.92.101:6768). Local workers: omit `--on`.
- Repos must be registered per host: `orca repo add --path <dir>` (local) or `--environment uniclaw` (remote).

Hard rules
- NEVER copy credentials (Claude/Codex tokens, keychain items, .env, auth.json) to uniclaw or any other host. uniclaw is partner-safe and must never hold Max credentials.
- If a worker agent is not logged in on its host, stop: fence the worker, release it, mark the task blocked, and report "<agent> not authenticated on <host>; Max must log in". Do not work around it.
- Worker agent logins on uniclaw use the agents account only, done by Max.
- Never create Orca automations; recurring work stays in Hermes cron.

Launch recipe
1. `orca terminal create` a coordinator terminal; pass its handle as `--from` (headless Hermes has no Orca pane).
2. `orca orchestration run-create ... --from <handle>`.
3. Remote worker: `worker-start --on uniclaw --worktree path:<abs repo path> --agent claude|codex` (`--on` forbids `--worktree current`; `--repo` is rejected for existing worktrees).
4. Wait with `orchestration check --terminal <coordinator handle>` (`run:<id>` gives stable_pane_required).
5. Always `worker-release` and close the coordinator terminal at the end.

Known state (2026-11-07)
- Codex on maxiclaw: agents account, Plus, usage limit until 2026-11-11 12:40 ET. Prefer `--agent claude` until then.
- Shell is zsh on macOS: no `timeout`, no `readlink -f`, avoid `${!var}`.

# 2026-04-30 main-Mac to mini/maxiclaw orchestration cutover

This reference captures the field-tested details behind the class-level multi-host Hermes orchestration skill. Use it as a concrete example, not as a replacement for live inspection.

## Outcome

- Main Mac became the Hermes control plane and active Telegram gateway owner for `agent_paperclip_bot`.
- Mini/maxiclaw Hermes gateway was stopped and mini became the SSH worker lane.
- Main and mini were both configured for nested orchestration depth 4.
- A local helper was created to spawn clean one-shot remote Hermes workers on mini.
- Manager docs and memory were updated on both sides.

## Host facts verified during the task

Main Mac:

- Host/user: `macbook-pro` / `maxpetrusenko`.
- Hermes: `/Users/maxpetrusenko/.local/bin/hermes`, v0.11.0.
- Config: `/Users/maxpetrusenko/.hermes/config.yaml`.
- gbrain: `/Users/maxpetrusenko/.local/bin/gbrain`, v0.22.9.
- GitHub CLI authenticated as `maxpetrusenko`.
- Telegram token present locally; value was never printed.

Mini/maxiclaw:

- SSH alias: `mini`.
- Host/user: `Mac` / `maxsmacmini`.
- Hermes: `/usr/local/bin/hermes`, v0.11.0, available through `zsh -lc`.
- gbrain: `/usr/local/bin/gbrain`, v0.22.9, available through `zsh -lc`.
- Plain non-login SSH PATH did not expose `hermes`, `gbrain`, or `gh`.
- Repo: `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com`.
- Repo remote: `git@github.com:appDevelopment-tech/maxpetrusenko.com.git`.
- Hosting runbook exists at `/Users/maxsmacmini/.hermes/manager/reference/maxpetrusenko.com-hosting.md`.

## Commands that mattered

Raise delegation depth on main:

```bash
hermes config set delegation.max_spawn_depth 4
hermes config set delegation.orchestrator_enabled true
hermes config set delegation.max_concurrent_children 4
```

Raise delegation depth on mini:

```bash
ssh -o BatchMode=yes -o ConnectTimeout=8 mini 'zsh -lc '\''
hermes config set delegation.max_spawn_depth 4
hermes config set delegation.orchestrator_enabled true
hermes config set delegation.max_concurrent_children 4
'\'''
```

Remote Hermes smoke test:

```bash
ssh -o BatchMode=yes -o ConnectTimeout=8 mini 'zsh -lc '\''
cd ~/Desktop/Projects/maxpetrusenko.com && \
hermes chat -q "Reply with exactly MINI_OK" -Q --toolsets terminal,file,skills,session_search,memory
'\'''
```

Gateway cutover:

```bash
ssh -o BatchMode=yes -o ConnectTimeout=8 mini 'zsh -lc '\''hermes gateway stop || true; sleep 2; hermes gateway status || true'\'''
hermes gateway start
hermes gateway status
```

Bot API smoke used only redacted/boolean output:

- `getMe` OK for `agent_paperclip_bot`.
- `getWebhookInfo` showed no webhook URL set and zero pending updates.

## Helper created

Local helper path:

```bash
/Users/maxpetrusenko/.hermes/scripts/hermes_mini_worker.sh
```

Default behavior:

- SSH host: `${HERMES_MINI_HOST:-mini}`.
- Remote workdir: `${HERMES_MINI_WORKDIR:-/Users/maxsmacmini/Desktop/Projects}`.
- Toolsets: `${HERMES_MINI_TOOLSETS:-terminal,file,skills,session_search,memory,web}`.
- Runs `hermes chat -q "$prompt" -Q` inside `zsh -lc` on mini.

Smoke test passed with `MINI_HELPER_OK`.

## Manager updates made

Main Mac:

- `/Users/maxpetrusenko/.hermes/manager/reference/multi-host-hermes-orchestration.md`
- `/Users/maxpetrusenko/.hermes/manager/README.md`
- `/Users/maxpetrusenko/.hermes/manager/tools/TOOLS.md`

Mini:

- `/Users/maxsmacmini/.hermes/manager/reference/multi-host-hermes-orchestration.md`
- Mini memory got a compact fact: main Mac owns Telegram gateway; mini is SSH-worker only; ask Max for extra permissions.

## Pitfalls found

- `hermes config set` succeeded on mini, but naive top-level grep missed nested `delegation` keys. Verify the YAML block (`grep -n -A12 '^delegation:' ~/.hermes/config.yaml`) rather than only searching root-level keys.
- Mini PATH is the main remote gotcha. Always use `zsh -lc` or absolute paths for Hermes/gbrain/gh.
- Gateway logs may contain old mini paths after cutover because logs are append-only. Filter by timestamp and current session storage path before concluding the wrong host is running.
- Avoid printing secrets. Token verification should report presence, length, username, webhook state, and API success only.

## Follow-up convention learned

After Max is happy with an important task, run a post-success closeout pass:

1. gbrain/wiki if stable project/entity/research knowledge changed.
2. manager if host-local commands, paths, ownership, or pitfalls changed.
3. skills if the procedure should be reusable.
4. memory only for compact durable facts/preferences.
5. continuity logs for meaningful multi-step/autonomous outcomes.

Skip any layer that did not gain durable value. The target is useful continuity, not sludge.

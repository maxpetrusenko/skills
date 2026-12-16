# Nina Mac Hermes SSH + Gateway Recovery

Use this as a concrete field note for recovering a family/secondary Mac Hermes install that is awake on LAN but not reachable through the expected Tailscale/LAN identity.

## What was verified

- Live Bonjour target resolved as `Eninas-MacBook-Pro.local` at `192.168.1.236`, not the old cached `192.168.1.177` MacBook Air target.
- SSH username: `nina`.
- Password auth worked after trying username variants with a bounded `pexpect` helper.
- Hermes install existed at `/Users/nina/.local/bin/hermes` -> `/Users/nina/.hermes/hermes-agent/venv/bin/hermes`.
- Hermes version smoke-tested: `Hermes Agent v0.15.1 (2026.5.29)`.
- `hermes chat -q 'Reply with exactly OK' -Q` worked for default `openai-codex` after model slug normalization.
- `hermes chat -q 'Reply with exactly OK' --provider minimax -m MiniMax-M2.7 -Q` also worked.

## Doppler/secrets lesson

When Max asks to save a newly supplied machine password to Doppler:

1. Check the active Doppler project/config and existing secret names without printing secret values.
2. Attempt the write only through Doppler; do not persist the password in memory, skills, manager docs, logs, or chat.
3. If Doppler reports read-only/no-write access, report that exact access boundary and keep only non-secret host facts in memory/runbooks.

Observed failure from mini for `api_keys/prd`:

```text
Doppler Error: You do not have write access to this config's secrets.
```

## macOS launchd-over-SSH pitfall

A macOS LaunchAgent can exist and be correct but still not start from SSH because the GUI launchd domain is unavailable or does not support the action in that context.

Observed symptoms:

```text
hermes gateway status:
  Launchd plist: ~/Library/LaunchAgents/ai.hermes.gateway.plist
  Service definition matches the current Hermes install
  Gateway service is not loaded

hermes gateway start:
  Could not kickstart service "ai.hermes.gateway": 125: Domain does not support specified action

launchctl bootstrap user/501 ...:
  Bootstrap failed: 5: Input/output error
```

Interpretation: this is not proof Hermes is broken. It is a macOS session/domain boundary. A durable fix usually needs the logged-in desktop session, a proper user LaunchAgent load from that context, or a different supervision path.

## Detached fallback pattern

If Max explicitly wants it running now and understands it is not durable, a temporary detached gateway can be started over SSH:

```python
import os, pathlib, subprocess
home = pathlib.Path.home()
logs = home / '.hermes/logs'
logs.mkdir(parents=True, exist_ok=True)
stdout = open(logs / 'gateway.log', 'ab', buffering=0)
stderr = open(logs / 'gateway.error.log', 'ab', buffering=0)
env = os.environ.copy()
env.update({
    'HERMES_HOME': str(home / '.hermes'),
    'VIRTUAL_ENV': str(home / '.hermes/hermes-agent/venv'),
    'PATH': f"{home}/.hermes/hermes-agent/venv/bin:{home}/.local/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin",
})
p = subprocess.Popen(
    [str(home / '.hermes/hermes-agent/venv/bin/python'), '-m', 'hermes_cli.main', 'gateway', 'run', '--replace'],
    cwd=str(home / '.hermes/hermes-agent'),
    env=env,
    stdout=stdout,
    stderr=stderr,
    start_new_session=True,
    close_fds=True,
)
(home / '.hermes/gateway-ssh-detached.pid').write_text(str(p.pid))
print(p.pid)
```

Verify with:

```bash
ps -axo pid,ppid,etime,stat,command | grep -E '[p]ython.*-m hermes_cli.main gateway run|[p]ython.*hermes_cli.main.*gateway.*run'
tail -80 ~/.hermes/logs/gateway.log
~/.local/bin/hermes gateway status
```

Expected caveat: `gateway status` may still say the LaunchAgent service is not active while also reporting a manual gateway process. That is acceptable only as a temporary live-run proof.

## Telegram token ownership signal

Repeated Telegram long-polling conflicts mean another gateway/process is also trying to own the same bot token:

```text
Telegram polling conflict ... terminated by other getUpdates request; make sure that only one bot instance is running
```

Do not label this as model/provider failure. It is gateway ownership contention. Pick one active owner or use a distinct bot token/channel for the secondary Mac.

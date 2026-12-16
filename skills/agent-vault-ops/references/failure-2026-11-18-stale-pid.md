# Failure: agent-vault stale PID → Claude "signed out" (2026-11-18)

## Symptom

```
Couldn't log in: connect ECONNREFUSED 127.0.0.1:14322
```

Claude Code looked signed out / forced `claude auth login`. OAuth authorize URL
and pasted code were fine; failure was local.

## Root cause

1. Agent Vault process gone; ports 14321/14322 closed.
2. `~/.agent-vault/agent-vault.pid` still held `842`, which was now
   `/usr/libexec/routined` (PID reuse), not agent-vault.
3. LaunchAgent KeepAlive + `hermes_service_watchdog.sh` kickstart failed with
   `server is already running (PID 842)`.
4. Watchdog logged recovery FAILED at 12:12 / 12:18 / 12:34 UTC.
5. Claude Code `HTTPS_PROXY` → dead `:14322` → ECONNREFUSED on token exchange /
   refresh → session looks signed out.

## Fix applied

- Manual: `agent-vault server stop`; clear pid; `launchctl kickstart -k
  gui/$(id -u)/com.maxpetrusenko.agent-vault`.
- Watchdog: clear stale pid when recorded process is not `agent-vault`, then
  kickstart; second pass before hard-fail notify.
- `NO_PROXY`: add `claude.com`, `*.claude.com`, `platform.claude.com`,
  `console.anthropic.com` so OAuth hosts skip the MITM proxy.

## Prove

```bash
# plant stale lock
agent-vault server stop || true
echo 1 > ~/.agent-vault/agent-vault.pid   # PID 1 is not agent-vault
# run heal
bash ~/.hermes/scripts/hermes_service_watchdog.sh
lsof -nP -iTCP:14322 -sTCP:LISTEN   # must LISTEN
```

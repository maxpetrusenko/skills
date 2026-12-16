# OpenClaw on headless macOS remotes

Use this when OpenClaw is installed on a Mac reachable by SSH but the gateway LaunchAgent will not load or `launchctl print gui/$UID/...` reports no GUI domain.

## Symptom

- `openclaw --version` works.
- `openclaw config validate` is clean.
- `openclaw gateway status` says LaunchAgent plist exists but is not loaded.
- `launchctl print gui/$(id -u)/ai.openclaw.gateway` returns `Domain does not support specified action`.
- `openclaw gateway restart` may hang from a non-interactive SSH session.

This can happen on headless/remote macOS sessions where the per-user GUI launchd domain is not active. Treat it as a service-start context issue, not as an OpenClaw install failure.

## Fast functional fallback

If Max needs the gateway reachable now and a GUI login is not available, run the gateway under tmux using the bundled OpenClaw node path:

```bash
ssh <host> 'zsh -lc '\''
  mkdir -p ~/.openclaw/logs
  tmux has-session -t openclaw-gateway 2>/dev/null && tmux kill-session -t openclaw-gateway || true
  tmux new-session -d -s openclaw-gateway \
    "cd ~/.openclaw && PATH=\"$HOME/.local/bin:$HOME/.openclaw/tools/node-v22.22.0/bin:$PATH\" openclaw gateway --port 18789 >> ~/.openclaw/logs/gateway-tmux.log 2>&1"
  sleep 4
  curl -fsS http://127.0.0.1:18789 >/dev/null && echo openclaw_gateway_http_ok
'\'''
```

Then verify:

```bash
ssh <host> 'zsh -lc '\''
  tmux ls | grep openclaw-gateway
  curl -fsS http://127.0.0.1:18789 >/dev/null && echo ok
  timeout 20 openclaw gateway status 2>&1 | head -80 || true
'\'''
```

`openclaw gateway status` may still say the LaunchAgent is not loaded, but if the connectivity probe is ok and the dashboard answers on loopback, the runtime is usable.

## Cleaner long-term fix

When someone can log into the Mac GUI session, load/restart the LaunchAgent normally:

```bash
openclaw gateway restart
openclaw gateway status
```

If PATH is broken for SSH, repair only the runtime launchers:

```bash
mkdir -p ~/.local/bin
ln -sfn ~/.hermes/hermes-agent/venv/bin/hermes ~/.local/bin/hermes
ln -sfn ~/.openclaw/bin/openclaw ~/.local/bin/openclaw
ln -sfn ~/.openclaw/tools/node-v22.22.0/bin/node ~/.local/bin/node
```

## Pitfalls

- Do not classify `command not found` or stale PATH as a missing install until you check `~/.openclaw/bin/openclaw`, `~/.openclaw/tools/node-v*/bin/node`, and `~/.hermes/hermes-agent/venv/bin/hermes`.
- Do not hard-restart unrelated Hermes gateways while fixing OpenClaw.
- Avoid leaving an SSH foreground `openclaw gateway restart` hanging. Wrap status calls with `timeout` when probing remotely.

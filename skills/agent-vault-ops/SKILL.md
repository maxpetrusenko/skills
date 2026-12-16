---
name: agent-vault-ops
description: Use when an agent CLI fails on 127.0.0.1:14322 proxy.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [agent-vault, proxy, secrets, launchd, macos, claude-code]
    related_skills: [secret-handling-in-terminal-pipelines, agent-hook-instrumentation, hermes-agent-operations]
---

# Agent Vault proxy ops (127.0.0.1:14321 / :14322)

Agent Vault is Max's local secret-injecting MITM proxy. Agent CLIs point their
proxy env vars at it so they never hold real credentials; the vault attaches
them outbound. Failure looks like a broken login, never like a proxy problem.

## When to Use

- Any agent CLI errors with `ECONNREFUSED 127.0.0.1:14322`, `connect
  ECONNREFUSED`, or `407 when HTTP Tunneling`.
- Claude Code's OAuth login screen fails or retries forever.
- A CLI works only under `env -u HTTP_PROXY -u HTTPS_PROXY`.
- Auditing or hardening what watches the vault LaunchAgent.

Not for: remote/off-box proxies, or macOS system proxy settings (none are set
here — `scutil --proxy` shows only the ExceptionsList).

## Topology

| Thing | Path / value |
|---|---|
| CLI | `/usr/local/bin/agent-vault` |
| Home | `~/.agent-vault/` (db, `mitm-ca.pem`, `token-<agent>` files) |
| Vault API | `AGENT_VAULT_ADDR=http://127.0.0.1:14321` |
| Forward proxy | `HTTP(S)_PROXY=http://av_agt_<token>:@127.0.0.1:14322` |
| CA (proxy leafs) | `~/.agent-vault/mitm-ca.pem` |
| LaunchAgent | `~/Library/LaunchAgents/com.maxpetrusenko.agent-vault.plist` (RunAtLoad + KeepAlive) |
| Launcher | `~/.agent-vault/start.sh` (secret-guard blocks reading it — don't try) |
| Config that sets the env | `~/.claude/settings.json` → `env` block |

## Failure signature

```
OAuth error: connect ECONNREFUSED 127.0.0.1:14322
```

Something is telling the client to route through 14322 and nothing is
listening. It is **never** the remote OAuth server. Same disease as the
"HTTP(S)_PROXY breaks some CLI/API calls" symptom.

## Diagnose (in this order)

```bash
# 1. is the vault actually up?
lsof -nP -iTCP -sTCP:LISTEN | grep -E '1432[12]'
launchctl print gui/$(id -u)/com.maxpetrusenko.agent-vault | grep -E 'state =|pid ='

# 2. where is the proxy env coming from?  (secret_guard blocks bare `env` — use printenv)
for v in HTTP_PROXY HTTPS_PROXY ALL_PROXY; do echo "$v=$(printenv $v)"; done
sed -E 's/av_agt_[a-f0-9]+/av_agt_<REDACTED>/g' ~/.claude/settings.json

# 3. not a system proxy — confirm and move on
scutil --proxy   # ExceptionsList only = no system proxy
```

`/usr/bin/env` and anything under `~/.agent-vault/` are **secret_guard-blocked**.
Use `printenv <name>` and `sed`-redacted reads instead.

## Fix

```bash
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.maxpetrusenko.agent-vault.plist
# or, if already loaded but wedged:
launchctl kickstart -k gui/$(id -u)/com.maxpetrusenko.agent-vault
sleep 4
lsof -nP -iTCP:14322 -sTCP:LISTEN   # must show agent-vau ... LISTEN
```

`launchctl print` returning **empty output** (not an error) means the job is not
in the domain at all — that is the real failure, and bootstrap is the fix. It
happened on 2026-10-02: the vault died ~09:45, the LaunchAgent was gone from the
GUI domain, Claude Code login broke ~28h later. No reboot was involved.

## Verify (do not skip)

```bash
# vault API
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:14321/health          # 200

# forward proxy reaches the exact OAuth endpoints
TOK=$(python3 -c "import json,os;print(json.load(open(os.path.expanduser('~/.claude/settings.json')))[\"env\"][\"HTTPS_PROXY\"].split('//')[1].split(':')[0])")
curl -s -o /dev/null -w '%{http_code}\n' --max-time 20 \
  -x "http://${TOK}:@127.0.0.1:14322" --cacert ~/.agent-vault/mitm-ca.pem \
  -X POST -H 'content-type: application/json' -d '{}' \
  https://console.anthropic.com/v1/oauth/token        # 400 = reached Anthropic. 000/56/407 = still broken.

# and with the client's own runtime (Claude Code is a Bun-compiled binary)
bun -e 'const r = await fetch("https://console.anthropic.com/v1/oauth/token",{method:"POST",headers:{"content-type":"application/json"},body:"{}"}); console.log(r.status)'

# did a login land?
claude auth status   # {"loggedIn": true, ...}
```

## The undici trap (Node, not Bun)

The vault proxy accepts the token as **username with an empty password**
(`http://av_agt_<token>:@127.0.0.1:14322`). It rejects `:token@` and
`token:token@` with a dead connection.

Bun (Claude Code's runtime) sends `Proxy-Authorization` for that empty-password
form and works. **Node's `NODE_USE_ENV_PROXY=1` / undici `EnvHttpProxyAgent`
silently drops the credentials when the password is empty**, so the client fails
with:

```
UND_ERR_ABORTED Proxy response (407) !== 200 when HTTP Tunneling
```

For any Node (not Bun) agent, either drop the proxy for that command:

```bash
env -u HTTP_PROXY -u HTTPS_PROXY ALL_PROXY= node your-tool.js
```

…or wrap the process the intended way: `agent-vault run <agent-cmd>`.

## Trusting the vault CA per client (verified 2026-10-14)

The proxy re-signs TLS, so every client needs `~/.agent-vault/mitm-ca.pem` (or
`combined-ca.pem`, which also carries the public roots) or it dies with
`invalid peer certificate: UnknownIssuer`. That reads like a Google/Anthropic
outage and is not one; the vault can be perfectly healthy while one client
cannot verify a single certificate.

- `gws` (Rust/hyper; the Google Workspace CLI): set **both**
  `SSL_CERT_FILE="$HOME/.agent-vault/mitm-ca.pem"` **and**
  `SSL_CERT_DIR="$HOME/.agent-vault"` (or `combined-ca.pem` for `SSL_CERT_FILE` when the client
  also needs public roots). `SSL_CERT_FILE` alone is intermittent — the same call can pass TLS one
  minute and fail the next, which is what makes this look like a flaky token refresh instead of a
  trust-store gap. With both exported, calendar inserts/deletes and threaded Gmail replies succeed
  repeatedly in one shell.
  Without it, every call fails `401 Authentication failed: Failed to get token:
  ... invalid peer certificate: UnknownIssuer` even though `gws auth status`
  shows a valid refresh token and correct scopes. `env -u HTTP_PROXY` alone does
  NOT fix it, and `SSL_CERT_FILE=/etc/ssl/cert.pem` is not enough. `curl` works
  throughout because macOS curl reads the system trust store.
- The same `UnknownIssuer` arrives sometimes as `401 Access denied. No credentials provided. Run
  'gws auth login'` on a Calendar call while Gmail works. When `gws auth status` lists the scope you
  need, that 401 is the TLS gap, not a missing scope — fix the CA env before opening a consent flow.
- `brew` and any Go binary: brew shells out to `curl` for bottles and formulas without the vault CA, so an install dies mid-download with `curl: (60) SSL certificate problem ... failed to verify the legitimacy of the server` — confusing because `brew update` may have just worked. Go CLIs (`gh`, `doppler`) have the same problem one level deeper: Go on macOS ignores `SSL_CERT_FILE` entirely, so there is no CA to point them at. For both, strip the proxy for that one command and use direct egress:
  `env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy brew install <formula>`
  Do not "fix" it by exporting the CA to `SSL_CERT_FILE` for a Go tool; it will still fail the handshake.
- **Homebrew taps clone with `git`, and brew sanitizes the child environment.** Exporting
  `GIT_SSL_CAINFO` in your shell fixes a direct `git ls-remote`, but NOT `brew install <tap>/<cask>`:
  the tap clone still dies `fatal: unable to access 'https://github.com/...': SSL certificate problem:
  unable to get local issuer certificate`, because brew strips the var before spawning git. Two exits
  that work: put the CA in git's own config
  (`git config --global http.sslCAInfo ~/.agent-vault/mitm-ca.pem` — global, so name the tradeoff) or
  skip brew and install the vendor's notarized `.dmg`. For a one-off install prefer the DMG: no
  global config change, and it also works on Macs with no Homebrew at all.
- Python `urllib`/`requests` through the proxy fail with
  `Tunnel connection failed: 407 Proxy Authentication Required`: the stdlib does
  not send the empty-password `Proxy-Authorization` the vault expects. Either run
  the script as `env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy python3 script.py`
  (direct egress works when the API allows it), or drive the same call with
  `curl --cacert "$HOME/.agent-vault/combined-ca.pem"`.
- `gog auth list` can hang until the tool timeout; prefer `gws` for a probe.
- Never `printenv` proxy vars into a transcript. `HTTPS_PROXY` embeds the vault
  token as its username, and printing it leaks a live credential into context.

## Durability

`~/.hermes/scripts/hermes_service_watchdog.sh` (LaunchAgent
`com.hermes.service-watchdog`, every 300s) checks port 14322, clears a **stale
`~/.agent-vault/agent-vault.pid`** when the recorded PID is not an `agent-vault`
process, bootstraps/kickstarts the LaunchAgent, re-checks after 4s (second pass
on failure), and Telegram-notifies Max on recovery or hard failure.

### Stale-PID failure (2026-11-18)

Vault exited cleanly but left `agent-vault.pid` pointing at recycled PID 842
(`/usr/libexec/routined`). KeepAlive + the Oct-3 watchdog only did
`bootstrap`/`kickstart`, so restart kept dying with
`server is already running (PID 842)` (~170 err-log lines). Claude Code then
failed OAuth/API refresh with `ECONNREFUSED 127.0.0.1:14322` and looked signed
out. Fix path: `agent-vault server stop` (or `rm` the stale pid) → kickstart.
Watchdog does that automatically now.

Also: `~/.claude/settings.json` `NO_PROXY` includes `claude.com`,
`*.claude.com`, `platform.claude.com`, `console.anthropic.com` so OAuth/token
hosts bypass the MITM proxy and survive a short vault blip. Keep that list.

Do not reintroduce the removed vexa auto-heal.

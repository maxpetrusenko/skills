---
name: mini-always-on-service-hosting
description: Use for always-on services on Max's Mac mini via Tailscale.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, mini, maxiclaw, tailscale, launchd, webui, fleet, hosting]
    related_skills: [multi-host-hermes-orchestration, hermes-agent]
---

# Mini Always-On Service Hosting

Use when Max wants a service (Hermes WebUI, dashboards, dev tools) reachable from his phone or LAN **at all times**, or asks "server not on why?" / "it should be always on (can use mini)".

## Core principle

The Mac mini (ssh alias `maxiclaw`, tailnet `100.121.158.120`, user `maxsmacmini`, uid 501) is the always-on box: desktop, launchd-managed, survives reboot. The MacBook Pro is a laptop — Tailscale stops, manual processes die with the shell, and nothing auto-starts unless launchd was bootstrapped. Host the always-on service on the mini by default (matches Max's standing posture that mini does the heavy work).

## Triage: "host unreachable" vs local Tailscale logged out

Before declaring the mini down, check the LOCAL side: a logged-out/stopped Tailscale on the MacBook produces the exact same symptom as a dead remote (ssh timeout to the 100.x IP, no ICMP). On 2026-08-11 the `ssh-mini-hourly-updates` watchdog false-alarmed for ~24h while the mini was fine — the MacBook's Tailscale had dropped to `Logged out.`, and every alias in `~/.ssh/config` (`mini`, `maxiclaw`, `max-mini`) maps to the tailnet IP `100.121.158.120`, so all of them failed at once.

Triage ladder (fastest first):

1. Local tailscale state: `tailscale status`. `Logged out.` (with a `login.tailscale.com/a/<code>` URL) or `stopped` = local routing gone — do not blame the remote.
2. LAN fallback probe (bypasses tailnet): `dscacheutil -q host -a name maxiclaw.local` → LAN IPv4, then `ssh maxsmacmini@<lan-ip> 'uptime'`. mDNS resolving + ssh OK = remote is alive; tailnet is the broken layer.
3. Check the remote's OWN tailnet view over LAN: `ssh maxsmacmini@<lan-ip> '/Applications/Tailscale.app/Contents/MacOS/Tailscale status'` — if it lists peers (contabo, iphone, macbook-pro-2), remote tailscale is healthy; the failure is local.
4. Re-auth the local client (user's action — it's their Tailscale identity): `tailscale up` prints an auth URL the user must click; the agent cannot complete the login.

Notes:
- MacBook tailscale CLI is `/usr/local/bin/tailscale`; GUI app binary `/Applications/Tailscale.app/Contents/MacOS/Tailscale` — same daemon state.
- On the mini, the tailscale CLI is NOT on the default non-login SSH PATH (`command not found: tailscale`); use the full app path over SSH.
- LAN IP is DHCP-assigned; resolve `maxiclaw.local` fresh each time.

## "Server not on" diagnosis ladder

The server is usually fine — check in this order before touching anything:

1. Local health on the expected host: `curl -s -m 3 http://127.0.0.1:8787/health`.
2. **Tailscale state**: `tailscale status`. "Tailscale is stopped" = the 100.x tailnet IP no longer exists; the phone can't reach the box even though the server runs. Restart via `open -a Tailscale` (GUI app exists at /Applications/Tailscale.app) or `sudo brew services start tailscale`. This was the real root cause on 2026-08-04 — server up, Tailscale down.
3. launchd bootstrap: `launchctl list | grep <label>`. Plist exists but not in launchctl = previous session wrote the plist but never bootstrapped; nothing survives reboot. **Before bootstrapping, check whether the label is DISABLED** — a disabled label makes `launchctl bootstrap` fail with a misleading `Bootstrap failed: 5: Input/output error` (and `launchctl print gui/501/<label>` says `Could not find service "<label>" in domain for user gui: 501`), which reads like a plist/permissions problem and is not. See "launchd label disabled" below. Bootstrap: `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/<label>.plist`.
4. Remote mini: `ssh maxiclaw 'launchctl list | grep webui; lsof -nP -iTCP:8787 -sTCP:LISTEN'`.

## launchd label disabled — bootstrap fails with exit 5

A label can exist in `~/Library/LaunchAgents`, pass `plutil -lint`, and still be **disabled** in the GUI domain; `launchctl bootstrap` then fails with exit 5 (`Input/output error`), which looks like a broken plist or a permissions problem but is neither. Diagnose in this order:

```bash
launchctl print-disabled gui/$(id -u) | grep -i <label>     # "<label>" => disabled  <- the cause
launchctl print gui/$(id -u)/<label> 2>&1 | head -3         # "Could not find service ... in domain for user gui: <uid>"
plutil -lint ~/Library/LaunchAgents/<label>.plist          # usually reports OK
```

Fix: enable the label, then let the service's own CLI rebase it onto launchd — `hermes gateway start` prints `↻ launchd job was unloaded; reloading service definition` and starts the supervised job:

```bash
launchctl enable gui/$(id -u)/ai.hermes.gateway
HERMES_HOME=$HOME/.hermes $HOME/.hermes/hermes-agent/venv/bin/hermes gateway start
hermes gateway status     # expect: ✓ Gateway is supervised by launchd (PID ...) + auto-start/auto-restart available
launchctl print gui/$(id -u)/ai.hermes.gateway | grep -E 'state = |pid = |last exit'
```

Rules that follow from this:

- **A detached fallback process is not an acceptable end state.** When bootstrap fails, `hermes gateway start` falls back to a background process (`gateway run --replace`); it runs, but survives neither reboot nor crash. Fix the label, then rebase onto launchd.
- **Never start a second gateway to "try" the label.** Stop the detached process first (graceful `hermes gateway stop`, then give it a few seconds), then start the supervised one — two gateways on the same host fight over the same platform tokens (see the Telegram conflict reference under `multi-host-hermes-orchestration`).
- **Interrogate the disabled list on every "why is it not running / why won't it bootstrap" mini question** before editing any plist; agents have silently disabled labels during earlier experiments.
- After a supervised restart, verify platform state from `gateway_state.json` (`platforms.<name>.state`) — a running gateway with a `retrying` platform is a different (and reportable) condition than a healthy one.

## Making a mini-hosted service reachable from the phone

The mini's WebUI was bound to `127.0.0.1` only — unreachable over the tailnet. Fix `.env` on the mini (`~/.hermes/hermes-webui/.env`):

1. **Bind all interfaces**: `HERMES_WEBUI_HOST=0.0.0.0` (was `127.0.0.1`).
2. **Sync the password** to the one Max already saved (hosts drift apart). Never echo the secret — ship the line via scp, then sed-swap:
   ```bash
   grep '^HERMES_WEBUI_PASSWORD=' ~/.hermes/hermes-webui/.env > /tmp/webui_pw_line
   scp /tmp/webui_pw_line maxiclaw:/tmp/webui_pw_line
   ssh maxiclaw 'cd ~/.hermes/hermes-webui && sed -i "" "/^HERMES_WEBUI_PASSWORD=/d" .env && cat /tmp/webui_pw_line >> .env && rm -f /tmp/webui_pw_line'
   ```
3. **Disable TLS** for plain HTTP over the tailnet private range (iOS allows HTTP to 100.64.0.0/10): remove `HERMES_WEBUI_TLS_CERT` / `HERMES_WEBUI_TLS_KEY` lines. Self-signed certs on the mini force https with phone cert warnings. `TLS_ENABLED = TLS_CERT is not None and TLS_KEY is not None` (`api/config.py`).
4. **Restart launchd + verify**:
   ```bash
   ssh maxiclaw 'launchctl kickstart -k gui/501/com.max.hermes-webui; sleep 8'
   ssh maxiclaw 'lsof -nP -iTCP:8787 -sTCP:LISTEN'    # expect *:8787, not 127.0.0.1
   curl -s http://100.121.158.120:8787/health
   ```
   Right after kickstart the process shows ~99% CPU while bootstrapping — wait a few seconds before checking lsof.

## Serving a statically generated view (no framework, no new dashboard)

When the thing to host is a read-only generated page (a fleet/session view built from a JSON
projection), the entire server is `python3 -m http.server` on the mini. Its DEFAULTS are wrong for
a tailnet-only service, so set each of these deliberately:

- `python3 -m http.server` binds **0.0.0.0** and serves its whole working directory. Started in
  `~/Desktop` that hands the entire Desktop to the LAN. Bind the tailnet interface explicitly and
  serve from a dedicated directory: `python3 -m http.server 8899 --bind 100.121.158.120` run from
  `~/system-map`.
- Serve a DIRECTORY, not a file: land the generated page as `index.html` so `http://<ip>:<port>/`
  is the entry point, and put sibling pages beside it (`/sessions.html`).
- Verify BOTH directions, in a separate call from the one that starts the server:
  `curl -s -o /dev/null -w '%{http_code}' http://100.121.158.120:8899/` → `200`, and the same
  against the LAN IP → refused (`000`). A `200` on the LAN IP means the bind did not take effect.
- Give the phone the tailnet **IP**, never `<host>.local`. mDNS does not resolve on iOS, so a
  `maxiclaw.local` link works in a desktop browser and fails on the phone.
- Backgrounding the server over ssh (`nohup ... &`) HANGS the ssh call — the detached child keeps
  the channel open — even though the server did start. Do not chain verification into that same
  ssh command; check the listener and the URLs in a following call.
  `lsof -nP -iTCP:<port> -sTCP:LISTEN` is the honest starting point.
- Pick a free port instead of killing an unrelated running process (e.g. a user's Chrome) to free one.

## Hosting a vendor web app natively (no Docker)

When the thing to host is somebody else's app rather than a generated page, MINI can still be the
right box — but only if you keep the build OFF it. Two measured facts decide this: MINI is a 256 GB
M4 that also runs the gateway and media workloads, and the vendor's `npm run preview`-style dev path
usually does NOT proxy the app's own `/api` routes, so it is not a deployable serving story at all.

The shape that works, in order:

1. **Read the vendor's non-Docker path and its data directory** from primary docs/`README` before
   installing, and record where it persists state — that directory is the only thing worth backing up.
2. **Build on the workstation, ship the artifact.** Run the vendor's build on the control plane and a
   `next build`/`vite build` competes with the gateway and Home Assistant for RAM (same failure class as
   the Contabo co-tenant OOM above). Copy a self-contained `dist` over and run it; the runtime dependency
   set is then fixed and you never install a build toolchain as root on the always-on box.
3. **Front it with nginx and hand-WRITE the proxy config**, including the websocket paths. A vendor
   dev server config is not a serving config; route `/api` and the socket endpoint explicitly.
4. **Bind the app to the tailnet interface, never `0.0.0.0`**, and supervise it with a launchd plist so
   it survives reboot. Many self-hosted apps hardcode `127.0.0.1` in their source — check before assuming
   a reverse proxy is optional.
5. **Verify from the phone on the tailnet**, and separately confirm the LAN/broadcast interface refuses.

### The reverse-proxy cookie trap (looks like "login is broken", is not)

Do not let the proxy assert a scheme the client is not using. nginx sending
`X-Forwarded-Proto: https` to an app served over plain HTTP makes the backend issue `Secure` cookies:
the login POST returns **200** and every following request arrives unauthenticated — a perfect
impersonation of "authentication does not work". Reproduce the real client's scheme instead
(`X-Forwarded-Proto $scheme`), or put HTTPS on the front end. When a login "succeeds" and the session
still will not stick, read the response's `Set-Cookie` for `Secure=` BEFORE touching the app's auth
code.

### Non-login SSH produces FALSE NEGATIVES that read as facts

The recurring MINI trap (same root cause as the tailscale CLI note above and the runner `PATH` note
below) bites hardest when it makes a live thing look dead: over a non-login `ssh host '...'`,
homebrew binaries are not on `PATH`, so `command -v tmux` returns nothing and `tmux has-session -t X`
returns **false for a session that is running**. That is indistinguishable from "the session died" and
it is not — verify with an absolute path (`/opt/homebrew/bin/tmux ls`) or wrap in `zsh -lc` before
concluding anything about a process's existence. Treat any tool-presence or session-existence check over
non-login ssh as unproven until it runs with a known-good `PATH`.

Recipe, footprint, host registration, per-host plugin toggles and removal: `references/termix-native-deploy.md`.

## Verify auth without printing the password

```bash
PW=$(grep '^HERMES_WEBUI_PASSWORD=' ~/.hermes/hermes-webui/.env | cut -d= -f2-)
curl -s -o /dev/null -w "%{http_code} -> %{redirect_url}\n" http://<tailnet-ip>:8787/   # 302 -> /login
curl -s -c /tmp/cj -X POST http://<tailnet-ip>:8787/api/auth/login -H "Content-Type: application/json" -d "{\"password\":\"$PW\"}"
curl -s -b /tmp/cj http://<tailnet-ip>:8787/api/auth/status   # {"auth_enabled": true, "logged_in": true}
```

## Phone-side checklist

- iPhone must be ONLINE on the tailnet (`tailscale status` shows phone peers; `offline, last seen 12d ago` means open the Tailscale app and sign in as max.petrusenko@gmail.com).
- Hermex/service URL points at the MINI tailnet IP (e.g. `http://100.121.158.120:8787`), not the MacBook's.
- Same saved password after the sync step.

## Model missing from the phone app (Hermex) picker

The WebUI model list is built LIVE from provider config on the serving host (see `get_available_models` in `hermes-webui/api/config.py`, route `/api/models` in `api/routes.py`). A provider's models only appear if that host has the provider API key in `~/.hermes/.env` AND the model is referenced in `~/.hermes/config.yaml` (default, `fallback_providers`, or a configured badge). A model present on the MacBook does NOT appear on the phone unless the mini also has the key+config. "Not synced" here usually means config/key drift, not Tailscale.

Field-tested diagnosis ladder (2026-08-05, `deepseek-v4-flash` missing on mini):

1. Compare `.env` provider keys by NAME only: `grep -oE '^(DEEPSEEK|OPENROUTER|ANTHROPIC|GEMINI|GOOGLE)_[A-Z_]*' ~/.hermes/.env` on main vs mini.
2. Compare `fallback_providers` and `model.base_url` in `config.yaml`. Mini had drifted: MiniMax fallback instead of DeepSeek, plus a stale hardcoded `https://chatgpt.com/backend-api/codex` base_url vs main's `''`.
3. Sync the key line WITHOUT echoing the value (dedupe then append):
   ```bash
   grep '^DEEPSEEK_API_KEY=' ~/.hermes/.env > /tmp/k
   scp -q /tmp/k maxiclaw:/tmp/k
   ssh maxiclaw 'grep -q "^DEEPSEEK_API_KEY=" ~/.hermes/.env && sed -i "" "/^DEEPSEEK_API_KEY=/d" ~/.hermes/.env; cat /tmp/k >> ~/.hermes/.env && rm -f /tmp/k'
   rm -f /tmp/k
   ```
4. Patch mini config.yaml to match the control plane (yaml round-trip via `python3` on the remote; insert deepseek fallback, clear stale base_url).
5. Restart the WebUI: `launchctl kickstart -k gui/501/com.max.hermes-webui`. It takes ~15-20s to bootstrap (99% CPU phase) — wait before checking lsof/health; an immediate check falsely looks like a crash.
6. Verify the SERVING catalog (auth required): run `scripts/check_webui_models.sh` (or curl login + `/api/models`). Expect `@deepseek:deepseek-v4-flash` / "Deepseek V4 Flash" under a DeepSeek group.
7. Prove generation on the host itself: `hermes chat -q "Reply with exactly OK" --provider deepseek -m deepseek-v4-flash -Q`.

Pitfalls: a fresh `/api/models` fetch can take 5-8s per provider while the WebUI probes Z.AI-style endpoints (`detect_zai_endpoint`); slowness is not a hang. Stderr logs may show old `AttributeError: 'Handler' object has no attribute 'path'` noise — cosmetic, ignore. Phone picker may cache: pull-to-refresh or relaunch the app after the server-side catalog updates.

## DeepSeek + vision on Hermex (aux Gemini fallback)

DeepSeek models (`deepseek-v4-flash`, `deepseek-v4-pro`) have NO native vision — the API rejects `image_url` content types with HTTP 400 `unknown variant 'image_url', expected 'text'`. When the phone app attaches an image to a DeepSeek session, Hermes routes it through the auxiliary vision model (`vision_analyze` tool), which produces a text summary the DeepSeek model then answers from. This is by design; it works, but it is slower than native-vision models.

Performance facts (measured 2026-08-05 on mini):
- Aux vision model lives at `auxiliary.vision.model` in `~/.hermes/config.yaml`. Default on mini was `gemini-2.5-pro` (~45s/image through the Hermes path, with a real chance of empty-content responses).
- Switching to `gemini-3-flash-preview` cut `vision_analyze` to ~15s and produced a 2930-char analysis with no empty-retry. Direct API latency: 2.5-pro 12.1s, 3-flash-preview 8.1s, flash-latest 11.3s.
- Change: `hermes config set auxiliary.vision.model gemini-3-flash-preview` (or edit config.yaml), then `launchctl kickstart -k gui/501/com.max.hermes-webui` + wait ~25s, then verify with `hermes chat -q "Use vision_analyze on <img>..." --provider deepseek -m deepseek-v4-flash -Q --toolsets vision`.
- Known failure mode: transient Gemini empty-content responses ("Vision LLM returned empty content, retrying once"). The tool retries once, then reports failure. Just retry the attach; OCR fallback (macOS Vision framework) also works from terminal and was used successfully in the 2026-08-05 thread.
- For fast native image reading (seconds, no aux round-trip), pick a model with native vision: Gemini group, GPT-5.5/codex, or Claude.

## Adding a model provider to the Hermex phone picker

The WebUI model picker (`/api/models`) only seeds groups for a hardcoded env-key list (ANTHROPIC, OPENAI, OPENROUTER, GOOGLE, GEMINI, GLM, KIMI, MINIMAX, DEEPSEEK, XIAOMI, XAI, MISTRAL, OPENCODE_*, LM). Adding a key to `~/.hermes/.env` alone is NOT enough for providers outside that list (e.g. `DASHSCOPE_API_KEY` for Qwen/Alibaba).

To surface a custom/undetected provider in the phone app:

1. Copy key + base_url into mini `~/.hermes/.env` (scp the line, never echo it).
2. Add a dict-shaped `providers.<id>` block in mini `~/.hermes/config.yaml` — any dict entry seeds a picker group:
   ```yaml
   providers:
     dashscope:
       base_url: https://<host>.maas.aliyuncs.com/compatible-mode/v1
       models:
         - id: qwen3.8-max
           label: Qwen3.8-Max
   ```
   Explicit `models:` beats live /models fetch and avoids slow provider probing on chat start.
3. `launchctl kickstart -k gui/501/com.max.hermes-webui`, wait ~25-30s (slow bootstrap), then verify via authenticated `/api/models` and a real `hermes chat -q ... --provider <pid> -m <model>`.

Note: yaml round-trip gotcha — `d.setdefault("providers", {}) or {}` silently drops the block when `providers:` is `None` in config; assign `d["providers"] = {}` explicitly first.

## Mini cron scheduling (host-local watchdogs)

The mini Hermes has the full cron CLI — schedule recurring jobs ON the mini
(its gateway + scheduler run continuously) instead of the main Mac:

```bash
ssh maxiclaw 'zsh -lc "hermes cron create \"0 9 * * *\" --name <job> --script <script>.sh --no-agent --deliver whatsapp --repeat 30"'
```

- `--no-agent` + a script whose stdout is empty-when-silent = free watchdog
  (zero tokens). Non-empty stdout is delivered verbatim; empty = silent.
- Delivery target must be verified per host (see messaging-delivery):
  on the mini, `whatsapp` is the live adapter (`deliver` choices:
  origin/local/telegram/discord/signal/platform:chat_id).
- Scripts live under `~/.hermes/scripts/` on the mini (scp from main, chmod +x).
- The mini's Brave key helper `~/.hermes/scripts/brave-key export` (or
  `grep '^BRAVE_SEARCH_API_KEY=' ~/.hermes/.env`) powers zero-token search
  probes from cron scripts.
- Verify with `hermes cron list` / `hermes cron status` on the mini.

## Claude Code CLI auth on the mini

Mini's `claude` CLI (agent account `max.petrusenko.agent@gmail.com`, pro) expires its OAuth token roughly monthly. `claude auth status` lies — it can say `loggedIn: true` while the token is dead. Real test: `claude -p "reply with exactly: PONG"` → `401 OAuth access token has expired` means re-auth.

Re-auth flow (headed browser, NOT headless — Max's explicit preference):
1. Run the login ON the mini via `terminal(background=true, pty=true, command="ssh mini '...claude auth login --claudeai --email max.petrusenko.agent@gmail.com'")` — a local background terminal writes creds to the WRONG host.
2. Open the printed authorize URL in headed Chrome with the agent profile (`--profile-directory="Profile 5"` — carries a live claude.ai sessionKey + cf_clearance), then read `code#state` from the active tab URL via osascript.
3. Submit the FULL `code#state` to the waiting CLI (`process action=submit`) — bare code fails with "Invalid code".
4. Verify on the mini with a real `claude -p` call, not `auth status`.

Full transcript, gotchas, and the cookie-lookup recipe: `references/claude-code-oauth-reauth-mini.md`.

## GitHub Actions self-hosted runner on the mini

A self-hosted runner on the mini gives the private repos unlimited, **unbilled** CI — it
keeps working even when the account is blocked from GitHub-hosted runners (`recent account
payments have failed or your spending limit needs to be increased` refuses every hosted job,
but self-hosted jobs are not metered).

Register (token never touches a command line — it travels over stdin):

```bash
RT=$(gh api -X POST repos/<owner>/<repo>/actions/runners/registration-token -q .token)
printf '%s' "$RT" | ssh maxiclaw 'read -r T; cd ~/actions-runner && ./config.sh \
  --url https://github.com/<owner>/<repo> --token "$T" --name mini-<repo> \
  --labels mini --work _work --unattended --replace'
ssh maxiclaw 'cd ~/actions-runner && ./svc.sh install maxsmacmini && ./svc.sh start'
gh api repos/<owner>/<repo>/actions/runners -q '.runners[] | "\(.name) \(.status)"'
```

Labels become `self-hosted, macOS, ARM64, mini, …`; target jobs with
`runs-on: [self-hosted, mini]`. A runner is registered per repo (one dir per repo).

**The runner's `.env` is where the environment actually gets fixed** (`~/actions-runner/.env`,
then restart the service). Two settings that matter, both learned the hard way:

- `PATH=/usr/local/bin:/opt/homebrew/bin:…` — node, npm, pnpm, brew and python are **not** on
the non-login SSH PATH, so a job that `command -v node` fails while the binary is right there
(solution: same trap as the tailscale CLI above). Add `LANG`/`LC_ALL=en_US.UTF-8` too.
- `AGENT_TOOLSDIRECTORY` — does **not** rescue `actions/setup-*`.

**`actions/setup-python` (and the other `setup-*` actions) cannot work on a self-hosted
macOS runner.** It targets `/Users/runner/hostedtoolcache` — the GitHub-*hosted* macOS user —
and dies with `Creating Python hostedtoolcache folder... mkdir: /Users/runner: Permission
denied`. Setting `AGENT_TOOLSDIRECTORY` in `.env` does not change it (verified). Replace the
`setup-*` step with an assertion on the machine's own toolchain so a mismatched runner fails
loudly and early instead of deep inside the job:

```yaml
- name: Assert the runner's Python is usable (>=3.11 for tomllib)
  run: |
    python3 -c 'import sys, tomllib; assert sys.version_info >= (3, 11), sys.version; print("python", sys.version.split()[0], "ok")'
```

Rules that follow:

- **Keep Linux-only jobs hosted** (anything with docker buildx / containers). Only move jobs
  whose steps are portable — check for `apt`/`apt-get`/`setup-*`/`container:` before flipping.
  `sudo` inside an `ssh host '…'` command is fine (it runs on the remote).
- **Never attach a self-hosted runner to a public repo that takes outside PRs** — that
  executes strangers' code on Max's box. Public repos stay on hosted runners.
- **One runner = one job at a time.** A branch push that triggers five workflows queues every
  job behind the slowest one, so deploys can sit behind a 10-minute browser suite. Keep heavy
  suites off the push path and watch for a growing queue after multi-push sessions; cancel
  superseded runs on merged branches to drain it.
- **A busy box needs timeout headroom.** The mini also serves the Hermes gateway, Home
  Assistant and media jobs (measured load average 13-16), and Playwright's default 30s per-test
  ceiling produced failures on tests that were merely slow (635 passed, 1 "timed out"). Make
  the timeout overridable (`Number(process.env.PLAYWRIGHT_TIMEOUT_MS || 30_000)`) and set 60s
  on the self-hosted jobs; hosted runners keep the default.
- **Verify by `runner_name`, not by a green check**: `gh api repos/<owner>/<repo>/actions/runs/<id>/jobs`
  reports `runner_name=mini-<repo>` and the runner log lives on the mini.

## macOS runner shells are bash 3.2 — no `\${var,,}`, no `mapfile`

Self-hosted jobs on the mini run with `/bin/bash` **3.2** (the version macOS ships). Bash-4
syntax dies mid-job with unhelpful messages: `\${GITHUB_REPOSITORY,,}` fails with
`bad substitution`, `mapfile`/`readarray`/`declare -A` are missing, `&>>` is not supported.
This is a live trap because the same workflow runs fine on ubuntu runners - it only breaks
after the switch to self-hosted. Portable replacements:

```bash
lower=$(printf '%s' "$VAR" | tr '[:upper:]' '[:lower:]')   # not ${VAR,,}
while IFS= read -r line; do ...; done < file              # not mapfile
```

Audit before flipping a workflow to the mini:
`grep -nE '\$\{[A-Za-z_][A-Za-z0-9_]*,,|mapfile|readarray|declare -A|&>>' .github/workflows/*.yml`.

## Capping a build so a shared box's co-tenants survive it

When a job must build on a box that also serves other containers (the Contabo VPS runs ~8
co-tenants on 12GB, with swap ~93% used), never let the build compete for memory: an on-box
`next build` has already triggered a global OOM that killed co-tenant services there. Put the
whole build in one cgroup so the build is the only thing that can die:

```bash
sudo systemd-run --scope --quiet \
  -p MemoryMax=5G -p MemorySwapMax=512M --nice=10 \
  docker buildx build --push --tag <ref> .
```

Verify the cap actually binds before trusting it (read the cgroup the process is really in —
`/sys/fs/cgroup/memory.max` at the root does not exist on a v2 host and tells you nothing):

```bash
sudo systemd-run --scope --quiet -p MemoryMax=5G /bin/sh -c \
  'c=$(cat /proc/self/cgroup | cut -d: -f3); cat /sys/fs/cgroup$c/memory.max'
```

Pair the cap with a PREFLIGHT that refuses to start when the box is already tight, and print
the numbers (a job that fails with "MemAvailable=812MB, SwapFree=0MB" is a diagnosis; an OOM
that kills n8n is an incident). **`/proc/meminfo` reports kB** — convert before comparing to
MB floors, or the check is kB-vs-MB and can never fail.

## Pitfalls

- **Cloning repos on the mini via SSH fails**: the mini's `~/.ssh` key is a
  deploy key for ONE repo (`appDevelopment-tech/maxpetrusenko.com`) — any
  other `git clone git@github.com:<user>/<repo>.git` fails with "correct
  access rights". Use HTTPS + gh credential helper:
  `ssh maxiclaw 'zsh -lc "gh auth setup-git && git clone https://github.com/<user>/<repo>.git"'`.
  Verify push permission first: `gh api repos/<user>/<repo> --jq .permissions.push`
  (mini's gh account is `maxpetrusenkoagent`).
- `tailscale status` shows the local MacBook and mini both with `-`; a peer showing `active; direct 192.168.1.206:41641` is genuinely connected.
- Tailscale client/server version mismatch warning is harmless noise (GUI daemon newer than brew CLI client).
- Never trust memorized tailnet IPs — re-check `tailscale status` each session.
- The MacBook instance can stay as a fallback (different tailnet IP), but it is not the always-on host.
- **Hermes cron on the MacBook is not "always on"**: the mini is preferred for scheduled
  watchdogs because it never sleeps. A job registered on the control-plane laptop can miss its
  window if the lid is shut. Only host a cron job on the Mac when it needs something only the
  Mac has (e.g. the consumer repos on disk plus gh auth) and say so when reporting.
- Approval friction: `approvals.mode: smart` escalates remote-mutating ssh and even `curl`/`lsof` diagnostics to a 60s interactive prompt; in CLI that times out into `BLOCKED: Command timed out without user response` which reads like a denial but is just a missed prompt. Max's explicit preference (2026-08-04, "remove policy or fix"): `hermes config set approvals.mode off`. See `hermes-agent-operations/references/hermes-approval-friction-minimization.md` for the full field note.

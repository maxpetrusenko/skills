---
name: temporary-subdomain-hosting
description: Temporarily expose a local service to Max's phone via a protected public URL, preferably a short-lived Cloudflare Tunnel subdomain under maxpetrusenko.com, then auto-clean it when unused for 24-48h.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cloudflare, tunnel, preview, dashboard, mobile, cleanup, maxpetrusenko]
    related_skills: [hermes-agent, gstack, sketch]
---

# Temporary Subdomain Hosting

Use when Max says he cannot open `localhost` from mobile, asks for a phone-openable preview/dashboard URL, or asks to host something temporarily on a `*.maxpetrusenko.com` subdomain.

## Current Mac mini facts checked 2026-05-03

- Hermes dashboard is local-only at `127.0.0.1:9119` and `/api/status` returned `200`.
- A long-running `cloudflared tunnel run --token ...` process exists, but it is a remote-managed tunnel currently configured for:
  - `llm.maxpetrusenko.com -> http://localhost:8080`
  - `gemma4.maxpetrusenko.com -> http://localhost:8080`
- Do **not** hijack that existing tunnel for dashboard/previews.
- `wrangler whoami` is not authenticated on this Mac mini.
- `cloudflared tunnel list` fails locally because no origin cert exists at `~/.cloudflared/cert.pem`.
- Cloudflared logs are in `/private/tmp/cloudflared.err`; stdout file `/private/tmp/cloudflared.log` may be absent/empty.

## Safety rule

Never expose Hermes dashboard or agent-control surfaces raw to the public internet. Put an auth gate in front first:

1. Preferred: Cloudflare Access policy for the hostname.
2. Acceptable short-term: local Basic Auth reverse proxy with a random password, then tunnel the proxy port.
3. Bad: direct `https://something.maxpetrusenko.com -> http://127.0.0.1:9119` with no auth.

For simple static prototypes, auth may be optional if content is meant to be public-ish and temporary.

## Decision tree

### A. Need something immediately, custom subdomain not mandatory

Use a quick tunnel:

```bash
cloudflared tunnel --url http://127.0.0.1:$PORT
```

or, if cloudflared is unavailable:

```bash
ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 \
  -R 80:127.0.0.1:$PORT nokey@localhost.run
```

Verify the URL before sending it. For localhost.run, verify the exact artifact path, not just `/`. If Max reports “no tunnel” or cannot open a URL that was previously verified, immediately re-check both the local server and the public tunnel: a local `200` plus public `503` means the reverse tunnel rotted while the static server is still fine. Kill only the stale tunnel process, start a fresh tunnel, update `state.json`, and re-verify before replying. Avoid localtunnel unless necessary; it may show a `Tunnel website ahead!` interstitial on phones.

For committed static HTML artifacts in a public GitHub repo, prefer a stable static-render URL over a temporary tunnel when Max wants to review online and the content is safe to be public-ish:

```text
https://raw.githack.com/<owner>/<repo>/<branch>/<path/to/file.html>
```

Verify with `curl -fsSL` and a browser title/content check before sending. Use a tunnel instead when the artifact is uncommitted, private, dynamic, needs a local app/server, or the branch is ahead of origin so the committed artifact is not yet available from GitHub.

Static local artifact fast path when a file exists on disk but is not safely reachable via GitHub:

```bash
cd /path/to/artifact/dir
python3 -m http.server "$PORT" --bind 127.0.0.1
# in a second background process:
ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -o ExitOnForwardFailure=yes \
  -R 80:127.0.0.1:$PORT nokey@localhost.run
```

Read the localhost.run stdout for the `https://<id>.lhr.life` URL, then verify the exact artifact path before sending:

```bash
python3 - <<'PY'
import urllib.request
url='https://<id>.lhr.life/<artifact>.html'
with urllib.request.urlopen(url, timeout=20) as r:
    body=r.read().decode('utf-8','replace')
print('ok', r.status == 200 and '<expected title/text>' in body)
print('warning_interstitial', 'Tunnel website ahead' in body or 'localhost.run' in body[:2000])
PY
```

For one-off static previews, persist minimal cleanup state under `~/.hermes/tmp-hosts/<name>/state.json` with the static server PID, tunnel PID, URL, and `ttl_hours`, then schedule a one-shot cleanup job. This prevents forgotten localhost.run tunnels and local `http.server` processes.

If localhost.run later emits or re-emits the assigned `*.lhr.life` hostname from a background watch event, treat that as authoritative: verify the exact artifact path, then patch the relevant `state.json` host/url/tunnel PID/session fields. Do not leave cleanup state pointing at a placeholder or stale hostname. If the same local static server root hosts multiple artifacts, one verified tunnel can serve all of them, but verify each exact path with content-specific needles before announcing it.

When multiple localhost.run tunnel processes point at the same local port, expect noisy repeated hostname emissions. Do not create a new user-facing “update” for every duplicate watch event unless Max needs the fresh URL. Prefer: verify the emitted host, update the state file for the process that emitted it, keep the final reply terse, and let cleanup kill duplicate tunnel PIDs later. If URLs are flapping, pick one healthy verified hostname as canonical for the artifact and avoid bouncing state between unrelated tunnel sessions unless the old canonical URL fails.

### B. Need `*.maxpetrusenko.com`

Prerequisite: Cloudflare account auth must exist via one of these:

```bash
wrangler whoami
cloudflared tunnel list
# or explicit env from Doppler/shell:
printenv CLOUDFLARE_ACCOUNT_ID CF_ZONE_ID CF_API_TOKEN CLOUDFLARE_API_TOKEN
```

If none works, stop and report: custom subdomain is blocked by missing Cloudflare auth, but quick tunnel fallback can still work.

Once authenticated, create a named ephemeral tunnel:

```bash
NAME="hermes-${USER:-max}-$(date +%Y%m%d-%H%M%S)"
HOST="${NAME}.maxpetrusenko.com"
PORT=9119

cloudflared tunnel create "$NAME"
cloudflared tunnel route dns "$NAME" "$HOST"
mkdir -p ~/.hermes/tmp-hosts/$NAME
cat > ~/.hermes/tmp-hosts/$NAME/config.yml <<YAML
tunnel: $NAME
credentials-file: $HOME/.cloudflared/$NAME.json
ingress:
  - hostname: $HOST
    service: http://127.0.0.1:$PORT
  - service: http_status:404
YAML
cloudflared tunnel --config ~/.hermes/tmp-hosts/$NAME/config.yml run "$NAME"
```

If using Cloudflare Zero Trust remote-managed tunnels/API instead of local certs, create/update the tunnel public hostname in the dashboard/API, but still record local state under `~/.hermes/tmp-hosts/$NAME/`.

## Basic-auth proxy pattern for dashboard

Use `scripts/basic_auth_touch_proxy.py` from this skill to put a tiny local auth/touch proxy in front of dashboard:

```bash
mkdir -p ~/.hermes/tmp-hosts/dashboard
PASS=$(python3 - <<'PY'
import secrets
print(secrets.token_urlsafe(18))
PY
)
python3 ~/.hermes/skills/devops/temporary-subdomain-hosting/scripts/basic_auth_touch_proxy.py \
  --listen 127.0.0.1:9120 \
  --target http://127.0.0.1:9119 \
  --user max \
  --password "$PASS" \
  --touch-file ~/.hermes/tmp-hosts/dashboard/last_hit_at \
  --log-file ~/.hermes/tmp-hosts/dashboard/access.log
```

Then tunnel port `9120`, not raw `9119`. Send Max:

```text
https://<host>/
user: max
pass: <generated>
```

## Auto-clean after 24-48h unused

Persist state:

```bash
cat > ~/.hermes/tmp-hosts/$NAME/state.json <<JSON
{
  "name": "$NAME",
  "host": "$HOST",
  "service_port": $PORT,
  "proxy_port": 9120,
  "created_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "ttl_hours": 48,
  "last_hit_file": "$HOME/.hermes/tmp-hosts/$NAME/last_hit_at",
  "cloudflared_pid": null,
  "proxy_pid": null
}
JSON
```

Schedule a Hermes cron cleanup job or a local cron/launchd job that:

1. Reads each `~/.hermes/tmp-hosts/*/state.json`.
2. Uses `last_hit_file` mtime if present, else `created_at`.
3. If age > `ttl_hours`, kills recorded proxy/cloudflared PIDs if still alive.
4. If Cloudflare auth is available, deletes DNS record/public hostname and deletes the named tunnel.
5. Moves logs/state to `~/.hermes/tmp-hosts/archive/`.

Hermes cron prompt template:

```text
Clean temporary hosts under ~/.hermes/tmp-hosts. For each state.json, if last_hit_at or created_at is older than ttl_hours, kill recorded local PIDs, remove the Cloudflare DNS/tunnel only if authenticated credentials are available, archive logs, and report what was removed. Do not remove unrelated Cloudflare tunnels, especially llm.maxpetrusenko.com/gemma4.maxpetrusenko.com.
```

## Verification checklist before sending a URL

```bash
curl -I -L --max-time 20 "https://$HOST/"
curl -sS -L --max-time 20 "https://$HOST/api/status" | head -c 500
```

For prototypes, verify page title/content and check it is not a tunnel warning. For dashboard, verify auth blocks without credentials and succeeds with credentials.

## Log locations to inspect

- Hermes dashboard process: `ps -axo pid,ppid,etime,stat,command | grep 'hermes dashboard'`
- Dashboard logs: `~/.hermes/logs/agent.log`, `~/.hermes/logs/errors.log`
- Current cloudflared token tunnel logs: `/private/tmp/cloudflared.err`
- Temp host state/logs: `~/.hermes/tmp-hosts/<name>/`

## Pitfalls

- `localhost` and `127.0.0.1` from Telegram/mobile mean the phone itself, not the Mac mini.
- A Cloudflare tunnel token can run a remote-managed tunnel without local `cert.pem`; that does not mean local `cloudflared tunnel create/list/route dns` works.
- Quick tunnels are fine for demos but do not give `*.maxpetrusenko.com` hostnames.
- Anonymous localhost.run tunnels can rot into public `503 Service Unavailable` while the local `http.server` is still healthy. The fix is not to debug the artifact: verify local first, then recreate the tunnel and replace the public URL.
- Do not use broad watch patterns like `https://` for long-running tunnel processes; they fire on documentation/banner URLs. Prefer `tunneled with tls termination` or parse stdout once for the assigned host.
- Do not confuse Cloudflare Pages hosting for `www.maxpetrusenko.com` with Cloudflare Tunnel hosting for local services.

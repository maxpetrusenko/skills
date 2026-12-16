# HealthBuddy ShizhenGPT Direct Mini Route

Session: 2026-05-01

Use this as the field-tested pattern when a production service on Contabo needs to call a long-running model gateway on Mac mini without going through Cloudflare's synchronous timeout path.

## Problem

HealthBuddy image analysis called ShizhenGPT through `https://llm.maxpetrusenko.com`, which was Cloudflare-proxied. Long image-analysis requests hit HTTP 524 and HealthBuddy persisted fallback extraction rows such as `fallback-shizhen`, confidence `0.20`, `provider unavailable`.

The important product distinction: `0.20` was fallback confidence, not actual Shizhen model confidence.

## Proven route

```text
HealthBuddy container
  -> http://10.0.1.1:18080/v1/chat/completions
  -> Contabo host bridge service /opt/healthbuddy-shizhen-tunnel/bridge.py
  -> 127.0.0.1:18081 on Contabo
  -> SSH reverse tunnel from mini
  -> 127.0.0.1:8080 on mini
  -> /Users/maxsmacmini/ollama-proxy/gateway.py
  -> local Shizhen MLX server on 127.0.0.1:8000
```

## Discovery findings

- Mini/maxiclaw had Shizhen gateway listening on `*:8080` and `GET /health` returned `{"status":"ok"}`.
- Mini did not have Tailscale active, so Contabo's Tailscale IP was not useful by itself.
- Contabo had Docker bridge network `coolify`, with HealthBuddy at `10.0.1.22` and bridge gateway `10.0.1.1`.
- Contabo sshd had `GatewayPorts no`, so direct reverse binding to a Docker bridge address was not available. Use `-R 127.0.0.1:18081:127.0.0.1:8080` plus a local bridge listener instead.
- Contabo host could reach the tunnel before containers could; UFW/nft INPUT policy dropped Docker bridge traffic to host port `18080` until a narrow allow rule was added.

## Implementation outline

1. Create a dedicated key on mini:

```bash
ssh-keygen -t ed25519 -N '' -C 'healthbuddy-shizhen-mini-to-contabo' -f ~/.ssh/healthbuddy_shizhen_tunnel_ed25519
```

2. Add a restricted Contabo `authorized_keys` entry:

```text
restrict,port-forwarding,permitlisten="127.0.0.1:18081" ssh-ed25519 ... healthbuddy-shizhen-mini-to-contabo
```

3. On mini, install a LaunchAgent that runs:

```bash
ssh -i ~/.ssh/healthbuddy_shizhen_tunnel_ed25519 \
  -N -T \
  -o ExitOnForwardFailure=yes \
  -o ServerAliveInterval=20 \
  -o ServerAliveCountMax=3 \
  -o StrictHostKeyChecking=yes \
  -R 127.0.0.1:18081:127.0.0.1:8080 \
  root@173.249.52.27
```

Known path from the session:

- `~/Library/LaunchAgents/com.healthbuddy.shizhen.reverse-tunnel.plist`
- `~/.hermes/scripts/healthbuddy_shizhen_reverse_tunnel.sh`

4. On Contabo, install a small systemd bridge service bound only to the Docker bridge address:

- Service: `/etc/systemd/system/healthbuddy-shizhen-bridge.service`
- Script: `/opt/healthbuddy-shizhen-tunnel/bridge.py`
- Listener: `10.0.1.1:18080 -> 127.0.0.1:18081`

5. Add a narrow persistent firewall rule:

```bash
iptables -C INPUT -i br-d3017918fb01 -s 10.0.1.0/24 -d 10.0.1.1 -p tcp --dport 18080 -j ACCEPT 2>/dev/null || \
  iptables -I INPUT 1 -i br-d3017918fb01 -s 10.0.1.0/24 -d 10.0.1.1 -p tcp --dport 18080 -j ACCEPT
```

Known path from the session:

- Script: `/usr/local/sbin/healthbuddy-shizhen-firewall.sh`
- Service: `/etc/systemd/system/healthbuddy-shizhen-firewall.service`

6. Persist HealthBuddy environment in both live Coolify app `.env` and Coolify DB:

```text
SHIZHEN_ENDPOINT_URL='http://10.0.1.1:18080/v1/chat/completions'
```

Known app details:

- Coolify app dir: `/data/coolify/applications/c9xoled2law7ochreuf0ezkx`
- Coolify application id: `19`
- Add `environment_variables` rows for both `is_preview=false` and `is_preview=true`
- Set runtime/buildtime/literal true

## Verification commands

Mini:

```bash
curl -fsS http://127.0.0.1:8080/health
launchctl print gui/$(id -u)/com.healthbuddy.shizhen.reverse-tunnel | egrep 'state =|pid =|last exit|runs ='
```

Contabo host:

```bash
systemctl is-enabled healthbuddy-shizhen-bridge.service healthbuddy-shizhen-firewall.service
systemctl is-active healthbuddy-shizhen-bridge.service healthbuddy-shizhen-firewall.service
ss -ltnp | grep -E ':18080|:18081'
curl -fsS http://127.0.0.1:18081/health
curl -fsS http://10.0.1.1:18080/health
```

HealthBuddy container:

```bash
app=$(docker ps --format '{{.ID}} {{.Names}} {{.Image}}' | awk 'tolower($0) ~ /healthbuddy|healthkin|buddy/ {print $1; exit}')
docker exec "$app" sh -lc 'test "$SHIZHEN_ENDPOINT_URL" = "http://10.0.1.1:18080/v1/chat/completions" && echo ENDPOINT_OK'
docker exec "$app" sh -lc 'node -e "fetch(\"http://10.0.1.1:18080/v1/models\",{headers:{authorization:\"Bearer \"+process.env.LLM_GATEWAY_AUTH_TOKEN},signal:AbortSignal.timeout(10000)}).then(async r=>console.log(r.status,(await r.text()).slice(0,500))).catch(e=>{console.error(e); process.exit(1)})"'
```

For Shizhen, the gateway requires an image content block. Text-only chat POSTs return `400 {"detail":"one image content block is required"}`; that is a useful endpoint behavior check, not a route failure. Use a tiny data-URI PNG for a true smoke test.

Known-good smoke from the session:

- POST from inside the live HealthBuddy container returned HTTP 200 in ~5.2s.
- Body contained `"content":"OK"`.
- Backend: `mlx`.
- Upstream model: `FreedomIntelligence/ShizhenGPT-7B-VL`.

## Pitfalls

- Do not assume Tailscale is available on mini; verify live.
- Do not bind the reverse tunnel publicly. Use `127.0.0.1` on Contabo plus a bridge listener scoped to Docker.
- `GatewayPorts no` means `ssh -R 10.0.1.1:...` will not solve container reachability.
- If host health works but container fetch times out, inspect INPUT/UFW/nft rules for Docker bridge traffic to the host.
- Coolify can regenerate app `.env`; persist the variable in Coolify's DB/environment store, not just the current file.
- Keep `LLM_GATEWAY_BASE_URL` for fallback/docs, but HealthBuddy analysis should prefer explicit `SHIZHEN_ENDPOINT_URL`.

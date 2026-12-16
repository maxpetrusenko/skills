# Headscale (or any self-hosted coordination plane) on a VPS that already runs hosted Tailscale

Worked example from the 2026-06-08 install on `max-vps` (`173.249.52.27`, Contabo `vmi3203669`, 11 GiB RAM, 50+ containers). Captures the things that bit during install that won't be obvious from upstream docs.

## The shape this class covers

Replace "headscale" with any of:

- headscale / headplane / headscale-ui (coordination plane for Tailscale clients)
- Vaultwarden / Bitwarden (already in this fleet)
- Plunk, n8n, Coolify itself, Netdata, Uptime Kuma
- Anything systemd-managed on a rented VPS

The install pattern is the same: prod host + system service + reverse proxy + DNS + secrets + traffic. The traps are the same too: tailscaled IP-hold, Caddy port collision, container with port 80 already on the host, CF API gating, Doppler write gating.

## Before you start

```sh
# What's the host actually doing right now?
ssh max-vps 'hostname; uname -a; uptime; free -h; df -h /; docker ps --format "{{.Names}}\t{{.Status}}\t{{.Ports}}" | wc -l'

# What tailnet IPs are bound? This is the answer to "is Tailscale holding the IP I want to use?"
ssh max-vps 'ss -tlnp 2>/dev/null | grep -E "100\.|:80|:443"'

# What user/host is the SSH alias? Is it public-IP (safe to flip tailnet) or tailnet-IP (will lose SSH if you flip)?
grep -E "Host (max-vps|max-vps-tailnet)" ~/.ssh/config

# What's the catalog shape for this kind of thing?
ls /Users/maxpetrusenko/Desktop/Projects/manager/catalog/
```

## Headscale install recipe (verified 2026-06-08)

### 1. Install the binary

```sh
ssh max-vps
useradd --system --home /var/lib/headscale --shell /usr/sbin/nologin headscale
mkdir -p /etc/headscale /var/lib/headscale /run/headscale
chown -R headscale:headscale /etc/headscale /var/lib/headscale /run/headscale
chmod 0750 /etc/headscale /var/lib/headscale

# Pin a version. 0.23.0 verified working. Newer 0.29-beta may have config schema changes.
arch=$(uname -m)
[ "$arch" = "x86_64" ] && hs_arch="amd64" || hs_arch="arm64"
url="https://github.com/juanfont/headscale/releases/download/v0.23.0/headscale_0.23.0_linux_${hs_arch}"
curl -fsSL -o /usr/local/bin/headscale "$url"
chmod +x /usr/local/bin/headscale
headscale version   # verify
```

### 2. Config (`/etc/headscale/config.yaml`)

**Gotcha:** the `ip_prefixes` (v0.23) vs `prefixes.v4`/`prefixes.v6` (newer) key shape. 0.23 uses:

```yaml
server_url: http://173.249.52.27:50443
listen_addr: 0.0.0.0:50443
metrics_listen_addr: 127.0.0.1:9090

private_key_path: /var/lib/headscale/private.key
noise:
  private_key_path: /var/lib/headscale/noise_private.key

prefixes:
  v4: 100.64.0.0/10
  v6: fd7a:115c:a1e0::/48

base_domain: headscale.local
magic_dns: true
dns:
  base_domain: headscale.local
  nameservers:
    global: [1.1.1.1, 1.0.0.1]

unix_socket: /run/headscale/headscale.sock
unix_socket_permission: "0770"

database:
  type: sqlite
  sqlite:
    path: /var/lib/headscale/db.sqlite

log:
  level: info

derp:
  urls: [https://controlplane.tailscale.com/derpmap/default]
  auto_update_enabled: true
  update_frequency: 24h
```

Validate *before* systemd-starting it:

```sh
headscale configtest
```

If configtest fails with "no IPv4 or IPv6 prefix configured", you have the wrong key shape. The error is a string-match; it doesn't tell you which key was expected.

### 3. systemd unit

`/etc/systemd/system/headscale.service` with `ProtectSystem=strict`, `RuntimeDirectory=headscale`, `StateDirectory=headscale`. The unit fails on first start if the `/var/lib/headscale` perms don't match the `ConfigurationDirectory` mode systemd expects. `chmod 0750 /var/lib/headscale` first.

### 4. Users + preauth keys (the secret-leak trap)

```sh
# Users
headscale users create max
headscale users create dad

# Preauth keys — these are secrets. Generate to file, retrieve out-of-band.
# (see secret-handling-in-terminal-pipelines SKILL for the full safe pattern)
ssh max-vps "headscale --user max preauthkeys create --reusable=false --expiration 168h > /tmp/k-max 2>/dev/null"
scp max-vps:/tmp/k-max /tmp/k-max
ssh max-vps 'rm /tmp/k-max'
doppler secrets set HEADSCALE_PREAUTH_MAX --project api_keys --config dev --value "$(cat /tmp/k-max)"
rm -f /tmp/k-max
echo "saved as HEADSCALE_PREAUTH_MAX"
```

### 5. Verify before declaring done

```sh
curl -sS -o /dev/null -w "headscale HTTP %{http_code}\n" http://127.0.0.1:50443/health
ss -tlnp 2>/dev/null | grep -E ":50443|:9090"
headscale nodes list --user max   # empty is fine
```

## The tailscaled IP-hold collision

**The single most important gotcha for this install on a VPS that already runs hosted Tailscale:**

```sh
ssh max-vps 'ss -tlnp 2>/dev/null | grep 100\.'
# LISTEN 0  4096  100.109.220.85:44553  ...  tailscaled
```

`tailscaled` claims the entire `100.x.y.z` IP (the host's tailnet IP) for its own use. You cannot bind a Caddy reverse-proxy on `100.109.220.85:80` while `tailscaled` is still alive on that machine. The error is:

```text
bind: address already in use
```

This is the case even though `tailscaled` only listens on 44553, not 80. The `tailscaled` listener reserves the whole address for outgoing traffic; another socket on the same address is rejected.

**The fix is not to fight `tailscaled`.** It is to:

1. Decide: are you migrating the VPS to headscale (Tailscale off) or running both (Tailscale on, headscale on)?
2. If **migrating**: `systemctl stop tailscaled` first, then bind Caddy. After migration, the tailnet IP changes from the hosted Tailscale `100.109.220.85` to a new headscale-assigned `100.64.x.y` and Caddy binds that fresh address.
3. If **coexisting**: don't try to bind Caddy on the tailnet IP. Bind Caddy on a public hostname (`ts.maxpetrusenko.com` A-record) and route users through the public IP. Tailnet-only access for vaultwarden requires the migration.

## The hosted-Tailscale → headscale migration sequencing

Order matters. Doing it wrong leaves your phone, the minis, and any other Tailscale device unable to reach the VPS for a window.

1. **Inventory first**: list every device on the current Tailscale. From your Mac:

   ```sh
   tailscale status
   ```

   Write down the device count and the names. You will need to re-login each.

2. **Stand up headscale on a public hostname** (or bare IP) BEFORE you flip `tailscaled` off. Headscale is reachable on `0.0.0.0:50443` and the Tailscale clients can be pointed at it.

3. **Create a preauth key for yourself and store it in Doppler** (using the safe pattern above).

4. **Pick a maintenance window**. Tell the user the device list, ask which ones to migrate first, do it on a day they can re-login devices.

5. **Flip the VPS**:

   ```sh
   ssh max-vps
   systemctl stop tailscaled
   # Tailscale login state preserved on disk; restart brings it back if you need to bail.
   tailscale up --login-server http://127.0.0.1:50443 --authkey=<KEY>
   tailscale ip -4    # note the new headscale-assigned IP
   ```

6. **Update Caddy** to bind the new tailnet IP. `caddy reload` or `systemctl restart caddy`.

7. **Re-login each device**. macOS / iOS / Android Tailscale app → settings → "Use custom coordination server" → `http://173.249.52.27:50443` (or hostname). Paste preauth key. New device gets a fresh `100.64.x.y`.

8. **Verify** each device from the VPS:

   ```sh
   headscale nodes list --user <name>
   ```

9. **Retire the old Tailscale devices** in the hosted Tailscale admin (manual UI step).

**Rollback if step 5 breaks SSH:** the public IP is unaffected. SSH in on the public IP, `systemctl start tailscaled`, the old tailnet comes back, all old devices reconnect. Nothing is lost.

## headscale-ui: do not trust version strings in older skill corpus

The 2026-06-08 install attempt referenced `headscale-ui v2.3.0` from a stale model memory. The actual release is **`gurucomputing/headscale-ui` `2026.03.17`** (date-based tag, not semver), shipped as a Node.js zip, not a Go binary. The install path is `unzip headscale-ui.zip && cd headscale-ui && node server.js` under a systemd unit pointing at `headscale:50443` over gRPC (or HTTP, depending on fork).

**Always web-verify the latest release tag from `api.github.com/repos/<owner>/<repo>/releases/latest` before scripting an install.** Models and old skill corpus disagree on version strings; GitHub doesn't.

## DNS A record path

You (not the agent) create the A records in Cloudflare when the policy gate is in play:

```text
ts.maxpetrusenko.com   A   173.249.52.27   unproxied   TTL Auto
vault.maxpetrusenko.com A   173.249.52.27   unproxied   TTL Auto
```

The `unproxied` (grey cloud) is important. Proxied traffic goes through Cloudflare and breaks the `tailscale cert` flow on the headscale side. Once the A record exists, edit `/etc/headscale/config.yaml` `server_url:` to use the hostname and `systemctl restart headscale`.

## Catalog entries this install produces

Three new entries, no edits to existing ones:

- `catalog/deployments.yml` — `headscale` (systemd) and `vaultwarden-headscale-tailnet` (Caddy reverse proxy)
- `catalog/monitors.yml` — `headscale-health` (HTTP `/health`), `headscale-systemd` (systemd active), `vaultwarden-container` (docker healthy)
- `catalog/secrets.yml` — `HEADSCALE_PREAUTH_MAX`, `HEADSCALE_PREAUTH_DAD` (with explicit "burned during install" notes until a fresh value is set)

## Runbook to copy from

`manager/docs/headscale-and-vaultwarden-on-tailnet.md` (created 2026-06-08, status draft). Update its `server_url` and the `Known gaps` section as the migration lands.

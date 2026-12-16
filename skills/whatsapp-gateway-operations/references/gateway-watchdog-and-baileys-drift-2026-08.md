# Gateway watchdog + Baileys drift — 2026-08-07 field notes

Replay of re-enabling the Hermes WhatsApp gateway on the mini (maxiclaw) for
+1 (954) 275-9666 (Tello), after months of `WHATSAPP_ENABLED=false` hardening.

## Sequence that worked

1. Diagnosed the session: `creds.json` dated Jun 1 = stale. Bridge run
   (`node bridge.js` without flags) printed `❌ Logged out. Delete session and
   restart to re-authenticate.` → archive + fresh session dir.
2. **Baileys version drift**: `node_modules` had `7.0.0-rc.9`, `package.json`
   pins `7.0.0-rc13`. Every pairing attempt (phone-code AND QR) died with
   `close (405) Connection Failure` + `not logged in, attempting registration...`.
   `cd scripts/whatsapp-bridge && npm install` → rc13 → QR pairing immediately
   emitted a QR and connected. **Check version pin before blaming the number.**
3. Killed the native WhatsApp.app on the mini (it held the linked-device slot
   and its socket conflicted with the bridge). `ps aux | grep WhatsApp.app`,
   `kill <pid>`, confirm gone.
4. Config for open DMs (any number can text):
   - `~/.hermes/config.yaml` → `platforms.whatsapp.extra.dm_policy: open`,
     `enabled: true`, clear `allow_from` block.
   - `~/.hermes/.env` → `WHATSAPP_DM_POLICY=open`, `WHATSAPP_ENABLED=true`
     (single line — a stale duplicate `=false` later in the file wins in most
     parsers), clear `WHATSAPP_ALLOWED_USERS`.
   - **Allow-all opt-in**: gateway refused to start with `open policy without
     allow-all opt-in` until `GATEWAY_ALLOW_ALL_USERS=true` AND
     `WHATSAPP_ALLOW_ALL_USERS=true` were added to `.env`.
5. Gateway run: launchd `ai.hermes.gateway` was hard-wedged (bootstrap
   `Input/output error` that survives `install --force`) — needs logout/login.
   Durable fallback that works: tmux session + cron watchdog.
6. Watchdog (`manager/scripts/gateway-watchdog.sh`, cron `*/5`):
   - v1 bug: restarted when the tmux session NAME was missing, even though the
     bridge was healthy → killed a healthy bridge, created an orphan-gateway
     collision ("Another gateway instance is already running").
   - v2 rule: only act when BOTH `curl localhost:3000/health` fails AND no
     `gateway run` process exists; then `tmux kill-session`, `pkill -f
     "gateway run"`, `pkill -f "bridge.js --port 3000"`, restart with
     `hermes gateway run --accept-hooks --replace`, re-check /health ~25s later.
   - Always run the watchdog by hand once after installing to confirm it no-ops.

## QR render path (mini has the bridge's node_modules; local machine may not)

```bash
# On the gateway host (mini), after --pair-json emits {"event":"qr","qr":"..."}:
LATEST=$(ls -t ~/.hermes/logs/whatsapp-pair-*.log | head -1)
grep -oE '"qr":"[^"]+"' "$LATEST" | tail -1 | sed -E 's/"qr":"//; s/"$//' > ~/.hermes/whatsapp/qr.txt
# render-qr.mjs lives IN scripts/whatsapp-bridge/ (ESM resolution needs the
# script beside node_modules):
cat > scripts/whatsapp-bridge/render-qr.mjs <<'EOF'
import fs from "node:fs";
import QRCode from "qrcode";
const qr = fs.readFileSync("/Users/<user>/.hermes/whatsapp/qr.txt", "utf8").trim();
await QRCode.toFile("/tmp/whatsapp-pair-qr.png", qr, { width: 480, margin: 2 });
console.log("QR PNG written");
EOF
cd scripts/whatsapp-bridge && node render-qr.mjs
scp <host>:/tmp/whatsapp-pair-qr.png /tmp/whatsapp-pair-qr.png
# Present via MEDIA: path; QR rotates ~20-60s, re-render before user scans.
```

## Verification signals

- Pairing landed: `event: "connected", "user":{"id":"19542759666:4@s.whatsapp.net"}`
  in the pair log + fresh `creds.json` mtime.
- Bridge up: `curl -s localhost:3000/health` → `{"status":"connected",...}`.
- Native app killed BEFORE pairing; reopen only when bridge stopped.

## Recurring cost

`hermes gateway status` reporting "detached fallback process" while launchd is
wedged is normal on this host; the tmux+watchdog pair is the operating pattern
until a logout/login clears launchd.

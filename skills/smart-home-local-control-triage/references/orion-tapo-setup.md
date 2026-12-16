# Orion/Tapo L535E Setup — Session 2026-05-24

## Current Device Inventory

| Dashboard Alias | IP | Location | Status |
|---|---|---|---|
| `tapo-l535-227` | `192.168.1.227` | 3-bulb lamp (behind couch), member of `orion-lights` | ✅ controllable |
| `tapo-l535-228` | `192.168.1.228` | 3-bulb lamp (behind couch), member of `orion-lights` | ✅ controllable |
| `tapo-l535-229` | `192.168.1.229` | 3-bulb lamp (behind couch), member of `orion-lights` | ✅ controllable |
| `tapo-l535-230` | `192.168.1.230` | Tall corner light (separate, not in group) | ⏳ not found in 2026-05-23 scan — may be off/VLAN |

## Group

- `orion-lights` — `id: "orion-lights"`, `type: "user-group"`, members: `["tapo-l535-227", "tapo-l535-228", "tapo-l535-229"]`
- Stored in `~/.openclaw/workspace/light-dashboard/data/house-light-config.json` under `groups`

## Setup Codes (Bluetooth pairing, NOT network credentials)

- Code `12810439155` — 3-bulb lamp (used with Tapo app BLE commissioning)
- Code `04374126965` — 3-bulb lamp 
- Code `10788939761` — tall corner bulb
- **None of these work with `kasa` CLI** — use TP-Link/Tapo cloud account credentials instead

## Authenticated via

- TP-Link/Tapo cloud account: email + password from Tapo app
- Cached in `~/.config/python-kasa/credentials.yaml` on maxiclaw
- Also set as env vars `TAPO_USERNAME` / `TAPO_PASSWORD` in shell profile on maxiclaw

## Control Script

- Path: `~/.hermes/scripts/tapo_control.sh` on maxiclaw
- Usage: `tapo_control.sh <light-id> <on|off>`
- Light ID to IP mapping is at the top of the script
- Calls `uvx --from python-kasa kasa --host <IP> <on|off>` with `--encrypt-type aes --login-version 2`

## Discovery Command

```bash
ssh maxsmacmini@maxiclaw.local 'uvx --from python-kasa kasa --target 192.168.1.255 discover list'
```

## If 403/handshake1 errors appear

Device session has expired. Fix:
1. Verify credentials in `~/.config/python-kasa/credentials.yaml` are correct
2. Test directly: `ssh maxsmacmini@maxiclaw.local 'TAPO_USERNAME="..." TAPO_PASSWORD="..." /Users/maxsmacmini/Library/Python/3.14/bin/kasa --host 192.168.1.227 --encrypt-type aes --login-version 2 on'`
3. If still failing after credentials confirmed correct, power-cycle the bulb or factory-reset and re-pair to Tapo app

## Adding the 4th bulb when it comes online

1. Re-run discovery when tall corner bulb is powered on
2. Add IP to `tapo_control.sh` mapping
3. Add to `house-light-config.json` as `controllable: true` with `controlDriver: "tapo"` — note it is NOT part of `orion-lights` group
4. Restart dashboard: `kill $(lsof -ti:3037) 2>/dev/null; sleep 2; PORT=3037 nohup /usr/local/bin/node ~/.openclaw/workspace/light-dashboard/src/server.js >> ~/.hermes/logs/dashboard-restart.log 2>&1 &`
5. Verify: `curl -s -X POST "http://localhost:3037/api/house-lights/tapo-l535-230/action" -H "Content-Type: application/json" -d '{"action":"off"}'`
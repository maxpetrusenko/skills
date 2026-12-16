---
name: smart-home-local-control-triage
description: "Use when the user asks to control lights, lamps, switches, or rooms but the vendor ecosystem is unknown or a previous local dashboard/prototype may exist. Triage local apps, credentials, native home platforms, LAN discovery, and safe control paths before claiming success."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [smart-home, lights, iot, local-discovery, troubleshooting, macos]
    related_skills: [openhue, systematic-debugging]
---

# Smart Home Local Control Triage

## Overview

Use this for real-world smart-home control requests when the device ecosystem is not known: "turn off kitchen light", "find my lamps", "control the lights", "OpenClaw made an app for this", etc.

Do not assume Hue. Most consumer lamps are behind vendor ecosystems such as HomeKit, Tuya/Smart Life, Govee, Wiz, Kasa/Tapo, Nanoleaf, Shelly, Tasmota, Home Assistant, or cloud-only apps. The job is to identify the control bridge first, then issue the smallest safe command and verify it.

## When to Use

- User asks to turn on/off lights, lamps, rooms, switches, plugs, scenes, or other home devices.
- User mentions native apps, voice control, Siri/Home app, Alexa/Google Home, Home Assistant, OpenClaw, or an existing local dashboard.
- `openhue` is missing, fails, or the user says they do not have Hue lights.
- LAN/device discovery finds nothing even though the user says devices exist.
- You need to distinguish a real device-control API from a placeholder dashboard.

Prefer `openhue` only when Hue/OpenHue is clearly configured or Hue is confirmed.

## Fast Path

1. State the class internally: smart-home control requires a verified control bridge.
2. Check known local control tools and credentials:
   ```bash
   command -v openhue hue homeassistant hass-cli ha tuya-cli govee kasa tapo wiz || true
   python3 - <<'PY'
   import os
   for k in ['HASS_URL','HASS_TOKEN','HOMEASSISTANT_URL','HOMEASSISTANT_TOKEN','TUYA_ACCESS_ID','TUYA_ACCESS_KEY','GOVEE_API_KEY','KASA_USERNAME','TAPO_USERNAME']:
       print(k, 'set' if os.getenv(k) else 'unset')
   PY
   ```
3. Search for existing local dashboards or scripts before building/guessing:
   ```bash
   ps aux | grep -Ei 'light|lamp|kitchen|home|tuya|govee|kasa|tapo|wiz|shelly|tasmota|homeassistant|node|python' | grep -v grep
   lsof -Pan -iTCP -sTCP:LISTEN
   find ~/.openclaw ~/Desktop/Projects ~/.hermes -iname '*light*' -o -iname '*lamp*' -o -iname '*home*' 2>/dev/null | head -100
   ```
4. If a local app is found, inspect endpoints and README before using it:
   ```bash
   grep -RniE 'api|device|power|turn|off|kitchen|lamp|hue|tuya|govee|kasa|tapo|wiz|shelly|tasmota|homeassistant' <app-dir> | head -120
   curl -sS http://127.0.0.1:<port>/api/status | jq .
   curl -sS -X POST http://127.0.0.1:<port>/api/scan | jq .
   ```
5. Determine whether the app has real control or placeholder state. If README/code says placeholders or scan returns no devices, do not present it as control.
6. Run local discovery only as evidence, not as a guarantee:
   ```bash
   ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null
   netstat -rn -f inet | head -80
   dns-sd -B _services._dns-sd._udp local.
   dns-sd -B _hap._tcp local.
   dns-sd -B _matter._tcp local.
   dns-sd -B _ewelink._tcp local.
   dns-sd -B _yeelight._tcp local.
   dns-sd -B _nanoleafapi._tcp local.
   ```
   Kill long-running `dns-sd` after a few seconds if using scripts.
7. If HomeKit may be the bridge, try the least invasive macOS paths:
   - `shortcuts list | grep -Ei 'kitchen|light|lamp|home|off|turn'`
   - AppleScript can activate Home, but System Events keystrokes may be blocked by TCC.
   - `say 'Hey Siri, turn off the kitchen light.'` is a fallback attempt, but it is not reliable verification.
8. Execute only when a real control target exists:
   - Home Assistant: call REST `/api/services/<domain>/turn_off` with token.
   - Hue: use `openhue` or Hue local API with username.
   - Vendor CLI/API: use installed/configured CLI or authenticated API.
   - Local dashboard: call its real power endpoint only for devices from its current scan.
9. Verify after command:
   - Query device state through the same API if possible.
   - If only voice/Siri was used, report that verification is unavailable unless user confirms.

## Known Household Lights Reference

This umbrella also absorbs the previous `house-lights` skill. For this user's known household BLE lights, device names, protocol notes, dashboard map overlays, discovery snapshots, and active schedules, consult `references/house-lights.md` before rediscovering from scratch. Treat those notes as machine/user-specific evidence, then still verify current reachable state before claiming physical control.

**TP-Link Tapo L535E — LAN Control Path (maxiclaw/maxsmacmini)**

> ⚠️ **BEFORE using `python-kasa` / `tap o_control.sh`: determine if the bulb is Matter-paired.**
> Tapo L535E bulbs shipped with AiDot/Matter packaging (like the Orion/Oreïn bulbs Max has) are commissioned via Matter into Apple Home. Matter commissioning **disables the legacy TP-Link LAN API** — the device will respond to `kasa discover` on the network but every control command fails with:
> ```
> Raised error: Device 192.168.x.x responded with 403 to handshake1
> Unable to create device for 192.168.1.x ... type SMART.TAPOBULB with encrypt_type TPAP
> ```
> If you see 403/handshake1 errors, **do not keep retrying `kasa` with different credentials** — the device is in Matter mode and the legacy API is disabled. Go to the Matter/HomeBridge path below.

**Discovery:** `uvx --from python-kasa kasa --target 192.168.1.255 discover list` from maxiclaw. Found 3 bulbs at `.227`, `.228`, `.229` on 2026-05-23. `.230` not found (may be off/VLAN). These are **Tapo L535E** (Orion-branded packaging), **Matter-paired to Apple Home**.

**⚠️ Setup codes ≠ network credentials — common mistake:**
`server.js`'s `executeLightAction()` did NOT have a `tapo` branch when first added. Without it, tapo bulbs fell through to `houseLightFastScript` (BLE) which would timeout. The fix required TWO changes in `server.js`:

1. Add constant (after line 22 / after `uvxBin` line):
   ```js
   const tapoControlScript = process.env.TAPO_CONTROL_SCRIPT || '/Users/maxsmacmini/.hermes/scripts/tapo_control.sh';
   ```
2. Add driver branch in `executeLightAction()` — insert AFTER the `istrip-sunset` block and BEFORE the `user-group` block:
   ```js
   if (light.controlDriver === 'tapo') {
     return execFileAsync(tapoControlScript, [light.id, action], {
       timeout: 60000,
       maxBuffer: 1024 * 1024
     });
   }
   ```
   Without this branch, `controlDriver: 'tapo'` is silently ignored and the light falls through to the BLE script, causing 60-90s timeouts on every action.

**Full setup sequence:**
1. Discovery: `uvx --from python-kasa kasa --target 192.168.1.255 discover list` from maxiclaw. Found 3 bulbs at `.227`, `.228`, `.229` on 2026-05-23.
2. Control script: `/Users/maxsmacmini/.hermes/scripts/tapo_control.sh` — wraps `kasa` CLI, takes `light-id on|off` as args, maps light ID to IP, calls `uvx --from python-kasa kasa --host <IP> on|off`. Already created and tested.
3. Dashboard aliases in `houseLightAliases`: `tapo-l535-227`, `-228`, `-229`, `-230` (placeholder — .230 not found on 2026-05-23). Each needs `controlDriver: 'tapo'` and `host: <IP>`.
4. Server restart on maxiclaw (EADDRINUSE is common after kill — always use `sleep 2` before restart):
   ```bash
   kill $(lsof -ti:3037) 2>/dev/null; sleep 2; PORT=3037 nohup /usr/local/bin/node ~/.openclaw/workspace/light-dashboard/src/server.js >> ~/.hermes/logs/dashboard-restart.log 2>&1 &
   ```
5. Verify: `curl -s -X POST "http://localhost:3037/api/house-lights/tapo-l535-227/action" -H "Content-Type: application/json" -d '{"action":"on"}'` should return within ~12s with `{"ok": true}`.
6. 4th bulb (192.168.1.230): not found in 2026-05-23 scan — may be powered off or on a different VLAN. Re-scan with `kasa discover` when bulb is powered on, then update `device_id` and unlock in config.

**Tapo 403 / Session Expiration — CRITICAL:**

On first run, `kasa` establishes an authentication session with the device (handshake1 → handshake2). This session can expire — causes:
```
Raised error: Device 192.168.1.227 responded with 403 to handshake1
Unable to create device for 192.168.1.227 ... type SMART.TAPOBULB with encrypt_type TPAP
```

When this happens, `kasa` needs TP-Link cloud credentials to re-authenticate. The device caches sessions — after power cycle or time-based expiry, a fresh login is required.

**⚠️ Setup codes ≠ network credentials — common mistake:**

The short numeric codes printed on Tapo bulbs (e.g. `12810439155`, `04374126965`) are **Bluetooth pairing codes** for the Tapo app setup flow. They do NOT work with `python-kasa` for LAN control. Using a setup code as `--username` for `kasa` CLI produces:

```
kasa.exceptions.AuthenticationError: Unable to complete handshake: TRANSPORT_UNKNOWN_CREDENTIALS_ERROR(1003)
```

**Fix: you must use your TP-Link/Tapo cloud account credentials** — the email address and password you use to log into the Tapo app on your phone. Without these, `kasa` cannot re-authenticate after a session expires, and all commands return `403 to handshake1`.

If the bulb was previously controlled via `kasa` and now returns `403`, the device session has expired. The only fix is to supply cloud credentials so `kasa` can perform a fresh login.

**Tapo Authentication — step-by-step to get working:**

1. Get your TP-Link Tapo account email + password (same as Tapo app login).
2. On maxiclaw, test directly with credentials:
   ```bash
   ssh maxsmacmini@maxiclaw.local '
     /Users/maxsmacmini/Library/Python/3.14/bin/kasa \
       --host 192.168.1.227 \
       --username "your@email.com" \
       --password "your-tapo-password" \
       --encrypt-type aes \
       --login-version 2 \
       on
   '
   ```
   - If `TRANSPORT_UNKNOWN_CREDENTIALS_ERROR`: wrong credentials or the account is not linked to this device in TP-Link cloud.
   - If `403 to handshake1`: session expired AND the `kasa` credentials cache is empty — this is the state Max was in.
   - If it works: cache credentials in `~/.config/python-kasa/credentials.yaml` (see below).
3. To cache credentials persistently on maxiclaw:
   ```bash
   ssh maxsmacmini@maxiclaw.local 'mkdir -p ~/.config/python-kasa'
   ssh maxsmacmini@maxiclaw.local "cat > ~/.config/python-kasa/credentials.yaml << '\''EOF'\''
   discovery:
     username: \"your@email.com\"
     password: \"your-tapo-password\"
   EOF"
   ```
   Some `kasa` versions also read `TAPO_USERNAME` / `TAPO_PASSWORD` env vars — set these in the shell profile on maxiclaw to be safe.
4. After caching, `kasa` can re-authenticate automatically after session expiry, and `tap o_control.sh` will work without manual credential passing.
5. **If credentials are correct but still 403**: the device may need to be factory-reset and re-paired to the Tapo app, or the device firmware may require a newer `kasa` version. Check `kasa --version` and `pip install --upgrade python-kasa` on maxiclaw.

**Re-authenticating after session expiry:**

Session expiry happens after: power cycle of the bulb, router reboot, or time-based token TTL. When expired:
- `kasa` returns `403 to handshake1` or `Unsupported device ... with encrypt_type TPAP`
- `kasa` returns `Unable to create device for 192.168.1.x ... type SMART.TAPOBULB`
- The fix is always the same: supply TP-Link cloud credentials to re-login. There is no way to bypass this with setup codes.

**Brightness and color control:**

The `tap o_control.sh` script currently only supports `on`/`off`. To add brightness/HSV support, extend the script:
```bash
# Brightness example (0-100)
ssh maxsmacmini@maxiclaw.local 'TAPO_USERNAME="..." TAPO_PASSWORD="..." /Users/maxsmacmini/Library/Python/3.14/bin/kasa --host 192.168.1.227 brightness 50'

# Color / HSV example
ssh maxsmacmini@maxiclaw.local 'TAPO_USERNAME="..." TAPO_PASSWORD="..." /Users/maxsmacmini/Library/Python/3.14/bin/kasa --host 192.168.1.227 hsv 0 100 80'  # hue sat val
```

The dashboard `isAllowedLightAction` and `executeLightAction` in `server.js` will also need updating to pass `brightness` and `hsv` actions through to the tapo driver branch rather than blocking them at the API layer.

## Kasa KL135 Outdoor Bulbs — Guest Network Isolation

Two KL135 bulbs (MAC `98:25:4A:70:28:29` and `98:25:4A:70:2B:7F`) on `mindfold guest` Wi-Fi. From maxiclaw's perspective, client isolation prevents LAN discovery/ARP reachability to that network segment.

To enable control: move bulbs from `mindfold guest` to main `mindfold` Wi-Fi. Then re-run `uvx --from python-kasa kasa --target 192.168.1.255 discover list` to find their IPs, add to `tapo_control.sh` / dashboard aliases, and unlock in `house-light-config.json`.

Dashboard currently has them as locked placeholders: `kasa-outdoor-light-1` and `kasa-outdoor-light-2`.

**Orion/Oreïn Smart Lights — Matter/Chip update**

AiDot/Matter-packaged Orion/Oreïn bulbs commissioned via Apple Home. Dashboard integration uses `~/.hermes/scripts/orein_matter_light.py` with `controlDriver: 'matter-orein'`. Matter Server runs in tmux session `matter-orion` on maxiclaw. Only `orion-light-1` was verified controllable as of 2026-05-22; `orion-light-2..4` remain locked until individually commissioned with manual pairing codes.

**For Tapo L535E in Matter mode (Max's current Orion bulbs) — two real control paths:**

1. **Shortcuts (fastest, no install):**
   - User creates a Personal Automation in Shortcuts app on maxiclaw (or iPhone and sync) that controls each light/group (e.g., "Turn on 3-bulb lamp", "Turn off all Orion lights", "Set Orion lights to purple").
   - Hermes triggers via: `ssh maxsmacmini@maxiclaw.local 'shortcuts run "Turn off 3-bulb lamp"'`
   - Verify shortcuts exist and are triggerable: `ssh maxsmacmini@maxiclaw.local 'shortcuts list'`
   - This is the path Max should set up first.

2. **HomeBridge (full API, more setup):**
   - Install: `brew install homebridge`
   - Add the Matter/Apple Home plugin, pair HomeBridge with the Apple Home fabric (this does NOT re-pair the bulbs — it joins the same Matter fabric).
   - HomeBridge exposes an HTTP API: `http://localhost:8581/api/accessories` or `POST /accessories/:aid/characteristics`
   - Update `server.js` with `homebridge` driver branch and `house-light-config.json` aliases.
   - This gives the Express dashboard full on/off/dim/color control but requires more setup.

**Getting Matter credentials for direct control:**
The `orein_matter_light.py` script uses `matter.js` with credentials from `~/.matter/admin.json` (created during Matter commissioning on maxiclaw). If Max wants full local control without HomeBridge, the path is: run `start_matter_orion_server.sh` on maxiclaw, ensure `~/.matter/admin.json` exists from a prior commissioning, and extend `orein_matter_light.py` to handle Tapo L535E Matter devices (same `matter.js` library, just different operational node IDs).

The 4 Orion bulbs need separate commissioning for full dashboard control — all 4 cannot be controlled until individually paired to the Matter fabric that maxiclaw's `matter-orion` server is on.

## Adding New Orion/Tapo L535E Bulbs to the Dashboard

When Max asks to "add" new Orion/Tapo bulbs to the smart home system, the bulbs are already physically on the network (found via `kasa discover`) but not yet in the dashboard. Complete these steps in order:

**Step 1 — Discover IPs on maxiclaw**

```bash
ssh maxsmacmini@maxiclaw.local 'uvx --from python-kasa kasa --target 192.168.1.255 discover list'
```

Note the IPs of newly found bulbs (format: `192.168.1.XXX`). Add each to `~/.hermes/scripts/tapo_control.sh` if not already present (IP → light-id mapping near the top of the script).

**Step 2 — Verify `tapo_control.sh` works for each bulb**

```bash
ssh maxsmacmini@maxiclaw.local '~/.hermes/scripts/tapo_control.sh tapo-l535-XXX on'
ssh maxsmacmini@maxiclaw.local '~/.hermes/scripts/tapo_control.sh tapo-l535-XXX off'
```

Replace `tapo-l535-XXX` with the intended dashboard alias. If the script doesn't recognize the alias, add it to the script's mapping section first. If `kasa` returns `403 to handshake1`, the device session has expired — see the Tapo Authentication section above for re-authentication with cloud credentials.

**Step 3 — Add to `house-light-config.json`**

On maxiclaw, edit `~/.openclaw/workspace/light-dashboard/data/house-light-config.json`. Add each bulb under `lights`:

```json
{
  "id": "tapo-l535-XXX",
  "label": "Orion bulb XXX",
  "controllable": true,
  "controlDriver": "tapo",
  "host": "192.168.1.XXX",
  "type": "tapo-l535e"
}
```

If the bulb is part of the 3-bulb lamp group behind the couch, also add it to the `orion-lights` group under `groups`, or create a new group via `POST /api/house-light-groups` on the dashboard.

**Step 4 — Verify the driver branch exists in `server.js`**

Check that `executeLightAction()` in `server.js` has a `tapo` branch (after `istrip-sunset`, before `user-group`):

```js
if (light.controlDriver === 'tapo') {
  return execFileAsync(tapoControlScript, [light.id, action], {
    timeout: 60000,
    maxBuffer: 1024 * 1024
  });
}
```

If the branch is missing, add it before proceeding. Without it, `controllable: true` lights silently fall through to the BLE script and timeout.

**Step 5 — Restart the dashboard server**

```bash
ssh maxsmacmini@maxiclaw.local 'kill $(lsof -ti:3037) 2>/dev/null; sleep 2; PORT=3037 nohup /usr/local/bin/node ~/.openclaw/workspace/light-dashboard/src/server.js >> ~/.hermes/logs/dashboard-restart.log 2>&1 &'
```

Always use `sleep 2` before restarting — EADDRINUSE is common without it.

**Step 6 — Verify via API**

```bash
curl -s -X POST "http://localhost:3037/api/house-lights/tapo-l535-XXX/action" \
  -H "Content-Type: application/json" \
  -d '{"action":"on"}'
# Expected: {"ok":true} within ~12s

curl -s "http://localhost:3037/api/house-lights" \
  | python3 -c "import json,sys; lights=json.load(sys.stdin)['lights']; [print(l['id'],l.get('controllable'),l.get('controlDriver')) for l in lights if 'tapo' in l.get('id','')]"
```

**If Max says "turn off the 3-bulb lamp" and nothing happens**: check that the group members are correctly pointing to `controllable: true` tapo aliases, and that the `orion-lights` group exists in config. Groups fan out to members — if members are locked or missing, the group action silently fails.

**Step 7 — Rescan for 4th bulb when powered on**

`tapo-l535-230` was not found in the 2026-05-23 scan. When the tall corner light is powered on, re-run discovery:

```bash
ssh maxsmacmini@maxiclaw.local 'uvx --from python-kasa kasa --target 192.168.1.255 discover list'
```

If `.230` appears, add to `tapo_control.sh` mapping, `house-light-config.json` as `controllable: true`, restart dashboard, verify API. If still not found, check whether the bulb is on a different VLAN or powered off.

**Step 8 — Verify or create the `orion-lights` group**

If Max wants "turn off 3-bulb lamp" to work, confirm the group exists in `house-light-config.json` under `groups`:

```json
{
  "id": "orion-lights",
  "label": "3-Bulb Lamp",
  "type": "user-group",
  "members": ["tapo-l535-227", "tapo-l535-228", "tapo-l535-229"]
}
```

If missing, create via dashboard API:
```bash
curl -s -X POST "http://localhost:3037/api/house-light-groups" \
  -H "Content-Type: application/json" \
  -d '{"id":"orion-lights","label":"3-Bulb Lamp","members":["tapo-l535-227","tapo-l535-228","tapo-l535-229"]}'
```

Then restart the dashboard server.

**Step 9 — Quick verify all 4 bulbs respond**

```bash
for ip in 227 228 229 230; do
  echo -n "tapo-l535-$ip: "
  ssh maxsmacmini@maxiclaw.local "~/.hermes/scripts/tapo_control.sh tapo-l535-$ip off" 2>&1 | tail -1
done
```

All should return within ~12s. Any that times out or 403s needs re-auth or VLAN investigation.

---

## Orion Lights — Two Separate Device Groups (naming collision)

⚠️ "Orion" refers to TWO different device sets — do not conflate them:

**1. Orion/Oreïn Matter bulbs** (Apple HomeKit/Matter, `orion-light-1..4` in house-lights.md):
- Physical brand: **OREIN** (AiDot packaging), not "Orion" electronics
- Control: Matter protocol via tmux session `matter-orion` on maxiclaw
- Script: `~/.hermes/scripts/orein_matter_light.py`
- Only `orion-light-1` verified controllable as of 2026-05-22; 2–4 locked until individually commissioned

**2. Orion-branded Tapo L535E bulbs** (Wi-Fi, TP-Link/Tapo ecosystem, user calls them "orion lights"):
- Physical brand: generic "Orion" naming on packaging, actual model **Tapo L535E**
- Control: `python-kasa` via `~/.hermes/scripts/tapo_control.sh` on maxiclaw
- IPs found: `192.168.1.227`, `192.168.1.228`, `192.168.1.229` (3 of 4 found 2026-05-23)
- Dashboard alias prefix: `tapo-l535-`
- 4th bulb `.230` — not found, may be powered off
- Kasa KL135 outdoor bulbs are a THIRD separate device (Wi-Fi, different ecosystem, currently on guest network with client isolation)

For the 4 Orion/Tapo bulbs just added: update `references/house-lights.md` with tapo-l535 alias mappings and 4th-bulb re-scan task.

## Additional Non-BLE Device Aliases (2026-05-23)

## Orion/Tapo L535E — 4-Bulb Inventory (updated 2026-05-24)

Max clarified the Orion lamp setup:
- **3-bulb lamp** (behind the couch): `tapo-l535-227`, `tapo-l535-228`, `tapo-l535-229` — group `orion-lights`
- **4th separate bulb** (tall corner light): `tapo-l535-230` — individual, not part of the 3-bulb group; not yet found in LAN scan, re-scan when powered on

Max's setup codes (`12810439155`, `04374126965`, `10788939761`) are Bluetooth pairing codes, not network credentials. See the TP-Link Tapo Authentication section for the correct credential requirement.

The `orion-lights` group in `house-light-config.json` fans out to the 3-bulb lamp members. Max can ask "turn off 3-bulb lamp" or "turn off orion lights" and it will reach all three. "Turn on all lights" reaches BLE + Tapo members via the group fan-out.
- `kasa-outdoor-light-1` — TP-Link Kasa KL135 on `mindfold guest` Wi-Fi, MAC `98:25:4A:70:28:29`; locked/guest-isolated; move to main `mindfold` Wi-Fi to enable control.
- `kasa-outdoor-light-2` — TP-Link Kasa KL135 on `mindfold guest` Wi-Fi, MAC `98:25:4A:70:2B:7F`; same isolation constraint.

**Technical notes for Tapo L535E (kasa CLI on maxiclaw):**

- `kasa` binary path: `/Users/maxsmacmini/Library/Python/3.14/bin/kasa`
- Python version with kasa `0.10.2` installed: `/usr/local/bin/python3.14`
- Working encryption args (2026-05-24 test): `--encrypt-type aes --login-version 2`
- Correct credential type: TP-Link/Tapo cloud account email + password (NOT the Bluetooth setup codes printed on the bulb)
- Setup codes (e.g. `12810439155`) are for Bluetooth pairing in the Tapo app only — they authenticate with the device over BLE during initial setup, not with `kasa` over LAN
- If `kasa` returns `403 to handshake1` or `TRANSPORT_UNKNOWN_CREDENTIALS_ERROR`, the session has expired and needs cloud credentials to re-authenticate — there is no workaround without credentials
- Max's setup codes used this session: 3-bulb lamp (`12810439155`, `04374126965`) and 4th bulb (`10788939761`) — these do NOT work with `kasa` CLI

**⚠️ "Orion" naming collision — two separate ecosystems:**
- `orion-light-1..4` = **Oreïn** Matter/AiDot (Apple HomeKit, `orein_matter_light.py`, tmux `matter-orion`)
- `tapo-l535-227..230` = **Orion**-branded Tapo L535E (TP-Link Wi-Fi, `python-kasa` + `tap Control.sh`, NOT Matter)

---

## Legacy Wired Alarm / Security Panels

When Max asks whether an old alarm/security cabinet can be connected to Hermes, Home Assistant, or agent monitoring, consult `references/legacy-wired-alarm-panels.md`. Identify the actual panel from inside-cabinet board/door labels, not outside installer stickers; check for existing IP bridges before claiming connectivity; and preserve/reuse hardwired sensor zones even when the old alarm brain is obsolete or subscription-tied.

## Max/OpenClaw Note

On this machine, a known OpenClaw prototype may exist at:

```bash
/Users/maxsmacmini/.openclaw/workspace/light-dashboard
```

Treat it as a prototype until inspected. In one observed state it ran on port 3000, scanned the LAN, but returned zero devices and had placeholder/generic control code. Do not assume it can actually turn off lights.

## Useful LAN Checks

Port probes can reveal local dashboards or Home Assistant, but smart lights often do not expose HTTP control directly:

```bash
python3 - <<'PY'
import socket, concurrent.futures
ports=[80,443,8080,8000,8123,1883,55443,9999,6668,6669,38899,3000,3210]
ips=[f'192.168.1.{i}' for i in range(1,255)]
def check(ip, port):
    s=socket.socket(); s.settimeout(0.25)
    try:
        s.connect((ip,port)); return ip, port
    except Exception:
        return None
    finally:
        s.close()
with concurrent.futures.ThreadPoolExecutor(max_workers=256) as ex:
    found=[r for r in ex.map(lambda x: check(*x), [(ip,p) for ip in ips for p in ports]) if r]
by={}
for ip,p in found: by.setdefault(ip,[]).append(p)
for ip in sorted(by): print(ip, sorted(by[ip]))
PY
```

## Visual Confirmation / "Do You See It?"

When Max asks whether you can *see* a light/state, treat that as a visual-confirmation question, not a control question.

Fast sequence:

1. Use the default execution topology: orchestrate from the main Mac, inspect/control from `mini` unless Max explicitly says otherwise.
2. Check whether a real camera or dashboard is available before claiming sight:
   ```bash
   ssh mini "zsh -lc 'ffmpeg -hide_banner -f avfoundation -list_devices true -i \"\" 2>&1 | sed -n \"1,120p\"'"
   ssh mini "zsh -lc 'curl -fsS --max-time 3 http://127.0.0.1:3000/api/house-lights 2>/dev/null || true'"
   ```
   If AVFoundation lists only `Capture screen 0`, there is no usable physical camera view.
3. If direct SSH BLE scan or dashboard-triggered BLE control fails with `BleakBluetoothNotAvailableError` / Bluetooth privacy denial, do not treat that as a device absence or bad protocol. macOS CoreBluetooth may deny non-GUI SSH/Node processes while allowing the same command from GUI Terminal. Retry through a GUI-authorized path (`open -a Terminal <script.command>` is preferred on this setup; `osascript ... do script` has hung from SSH/LaunchAgent contexts), LaunchAgent/app wrapper, or dashboard running in logged-in GUI context before declaring the control path broken. If even `open -a Terminal` fails with `OSLaunchdErrorDomain Code=125` ("Domain does not support specified action"), the Mac has **no logged-in GUI session at all** (check `launchctl managername` = `Background`, console owner root — typical after a reboot). No CLI retry can fix that: one desktop login (plus a Bluetooth approval in System Settings → Privacy & Security → Bluetooth if prompted; TCC cannot be re-requested programmatically) restores the launcher path and this host's other GUI-session services (e.g. the daily BLE scan cron). Until then, record scheduled BLE failures as a GUI-session blocker, not a device/alias failure.
4. If Max sends a phone screenshot of a lighting app, analyze it as app-state evidence only. Preferred fallback when `vision_analyze` is unavailable/503 on a local image: open the local image with the browser (`file:///...`) and use browser vision. Distinguish: "I see the screenshot shows X" vs "I can see the physical light".
5. For screenshots, report visible app/page, selected device/group, power state, selected tab/mode, and whether a dynamic/rainbow effect is actually selected. Do not infer physical lighting effects that are not visible in the UI.

## Dashboard Binding Quirk

On maxiclaw, the light dashboard can bind to the LAN address only (`192.168.1.206:3037`) instead of loopback. If `curl http://127.0.0.1:3037/...` fails but `lsof -nP -iTCP:3037 -sTCP:LISTEN` shows Node listening on `192.168.1.206:3037`, use `http://192.168.1.206:3037` for dashboard API checks and watchdog configuration.

## Common Pitfalls

1. Assuming Hue because the task says "light". Load `openhue` if potentially useful, but pivot immediately if Hue/OpenHue is absent or user says it is not Hue.
2. Treating LAN scan failure as "no lights exist". It usually means devices are behind a vendor/native ecosystem.
3. Calling a placeholder dashboard endpoint and claiming physical success. Inspect code/README and verify device state.
4. Treating dashboard HTTP errors/timeouts as definitive device-control failure. On this setup, local HTTP endpoints may timeout while the underlying GUI-authorized Terminal BLE helper succeeds. For urgent commands, retry the proven helper directly and inspect its exact per-run log before reporting failure.
5. Voice/Siri/Alexa fallback without verification. For Max's house lights, do **not** use Alexa/voice-bridge fallbacks unless Max explicitly asks; it is too loud in the house and currently unreliable. If explicitly requested, say it was attempted, not that it succeeded. Never use voice for locks/gates/security devices.
6. Ignoring TCC/permissions on macOS. AppleScript keystrokes or Home UI automation may fail with "not allowed to send keystrokes".
7. Asking the user for vendor names before local discovery. First inspect obvious local tools, env vars, running apps, Shortcuts, and known project folders.
7. Adding a new `controlDriver` to `houseLightAliases` without ALSO adding its branch to `executeLightAction()` in `server.js`. The driver switch only checks Matter/orein, istrip-sunset, and user-group — all other drivers fall through to the BLE script (`houseLightFastScript`) which will timeout. This is the most common reason newly added lights silently fail from the dashboard API. Always verify the branch exists before reporting success.
8. **`osascript` AppleScript to Home app fails** on this macOS setup. Syntax error `-2741` ("Expected class name but found identifier") means macOS TCC/sandbox blocks Home app scripting from non-GUI SSH contexts. `shortcuts run` is the working fallback for triggering HomeKit automations from CLI. Never use raw `osascript -e 'tell application "Home"...'` on this setup — it will always fail.
9. **Matter/Tapo bulbs give 403 to `kasa`** — these bulbs are Matter-commissioned and the legacy TP-Link LAN protocol is disabled. Do not keep retrying with different credentials or encryption flags. The fix is Shortcuts or HomeBridge, not `kasa`.
9. **Tapo/kasa 403 session expiration**: If `kasa` CLI worked once but now returns `403 to handshake1`, the device session has expired. This happens after power cycle, router reboot, or time-based expiry. The fix requires TP-Link Tapo cloud credentials (email + password from the Tapo app). Without credentials cached, `kasa` cannot re-authenticate and all commands fail silently with 403. See the credentials setup section above. Do not treat this as a network or device failure — it is an authentication gap.
10. Server restart failures from EADDRINUSE — the port is still held by the old process. Always use `kill $(lsof -ti:3037)` followed by `sleep 2` before restarting the node process.

## Scheduled Lights + Watchdogs

When Max reports scheduled lights did not turn on, or asks for monitoring that checks if lights are actually on, use `references/light-schedule-watchdog-pattern.md`. Key points: inspect real schedule times (`06:30` vs `18:30`), check whether the mini GUI launchd domain exists before relying on user LaunchAgents, pair dashboard schedules with a main-Mac SSH/Hermes fallback, and alert only from verified state sources. BLE `write_ok` is not physical proof.

## Away Mode — Keeping Lights Off for Extended Absence

When Max says "keep lights off while I'm away for N weeks," there are **four independent layers** that can turn lights back on. Check ALL of them — missing one means the lights come on at 18:30 while he's gone.

**Layer 1 — Hermes cron jobs (main Mac):**
```bash
hermes cron list | grep -i "light\|house"
# Pause any that are enabled: hermes cron pause <job_id>
```
Key jobs to check: `house-lights-1830-on`, `house-lights-2330-off`, `house-lights-watchdog`.

**Layer 2 — Mini launchd plists (maxiclaw):**
```bash
ssh maxsmacmini@<ip> 'launchctl list | grep -i light'
```
Look for `com.hermes.house-lights-watchdog` and `com.hermes.light-dashboard`. The watchdog can auto-restart light control. Unload it AND rename the plist:
```bash
ssh maxsmacmini@<ip> 'launchctl bootout gui/$(id -u)/com.hermes.house-lights-watchdog'
ssh maxsmacmini@<ip> 'mv ~/Library/LaunchAgents/com.hermes.house-lights-watchdog.plist ~/Library/LaunchAgents/com.hermes.house-lights-watchdog.plist.disabled'
```
The light dashboard itself is fine to leave running — it's just a web UI, not an auto-trigger.

**Layer 3 — Dashboard schedules (maxiclaw, the silent killer):**
The dashboard at `:3037` evaluates schedules stored in `~/.openclaw/workspace/light-dashboard/data/house-light-config.json`. These are **independent of Hermes cron** — even with all Hermes jobs paused, the dashboard will fire `on` actions at 18:30 daily. Query active on-schedules:
```bash
ssh maxsmacmini@<ip> 'curl -s http://127.0.0.1:3037/api/house-lights | python3 -c "
import json,sys
for light in json.load(sys.stdin).get(\"lights\",[]):
    for s in light.get(\"schedules\",[]):
        if s.get(\"enabled\") and \"on\" in s.get(\"action\",\"\").lower():
            print(light[\"id\"],s[\"id\"],s[\"time\"])
"'
```
Disable all active on-schedules by editing the config JSON directly — set `"enabled": false` on every schedule with `"action": "on"`. The dashboard reads this file at refresh, so changes take effect without a restart.

**Layer 4 — Govee/app-level cloud schedules:**
Govee/Tapo/Kasa devices may have schedules set in their vendor cloud/app that Hermes cannot see or control. Tell Max to check the Govee app for the H617C schedule (was set to 18:30 ON / 23:59 OFF) and the Tapo app for any L535 schedules. You cannot disable these from the CLI.

**Verification after disabling:**
Re-query the dashboard schedules to confirm zero active on-schedules, and verify the crontab on both the main Mac and maxiclaw have no light entries. Report which layers were secured and which still need manual action.

**Pitfall:** The most common cause of lights turning on during "away mode" is Layer 3 — the dashboard schedules. They're easy to miss because they're not visible in `hermes cron list` or `crontab -l`. Always check the dashboard API + config file explicitly.

## Verification Checklist

- [ ] Relevant skill(s) loaded: this skill plus `openhue` if Hue is plausible.
- [ ] Existing apps/scripts/processes checked before building or guessing.
- [ ] Environment/tool availability checked for Home Assistant and common vendors.
- [ ] Local app endpoints inspected; placeholder vs real control determined.
- [ ] Discovery results recorded without overclaiming.
- [ ] Command executed only through a verified control bridge or clearly labeled as a best-effort voice attempt.
- [ ] State verified through API when possible, or verification limitation stated plainly.

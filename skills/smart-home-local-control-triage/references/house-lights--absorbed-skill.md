# Absorbed skill: house-lights

Original active skill package: `smart-home/house-lights`. Archived package will be under `.archive/umbrella-pass-20260604-163916/smart-home/house-lights`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `house-lights--` prefix when present.

Support files re-homed:
- `references/house-lights--sunset-lamp-fast-direct-control-20260512.md`
- `references/house-lights--discovery-2026-04-27.md`
- `scripts/house-lights--daily_ble_location_scan.py`
- `scripts/house-lights--smart_home_bridge.py`
- `scripts/house-lights--house_lights_ble.py`

---

---
name: house-lights
description: "Use when controlling this user's known household BLE lights from Hermes on the Mac: kitchen-sink iStrip/TY and tall-round-corner-lamp BR/MELK lights."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [smart-home, ble, lights, istrips, brmesh, melk, govee]
    related_skills: [smart-home-local-control-triage]
---

# House Lights

## Overview

This skill records the working BLE light mappings discovered on this Mac and the commands that have successfully reached them.

Aliases:

- `kitchen-sink-light` — iStrip / Govee-like BLE controller advertising as `TY`; address `CD0B933A-17B6-F3C3-B221-C92423C2C0CD`; service `00001910-0000-1000-8000-00805f9b34fb`, write characteristic `00002b11-0000-1000-8000-00805f9b34fb`.
- `tall-round-corner-lamp` — legacy hidden group alias for the two MELK lights; keep available for CLI/backward compatibility, but do not show it as a default dashboard item because Max wants lights separated and user-created groups instead.
- `unnamed-melk-2073` — individual outdoor MELK light at `2073D906-F9DB-2980-0360-A47CA71527A5`; same MELK protocol; default dashboard label `Outdoor MELK light 2073`.
- `unnamed-melk-9f5e` — individual outdoor MELK light at `9F5E3530-2D32-D6B5-710C-DFDCF8D064A0`; same MELK protocol; default dashboard label `Outdoor MELK light 9F5E`.
- `govee-h617c-0d38` — seen earlier as `Govee_H617C_0D38`; configured through the Govee-like BLE path, but may fail if not advertising or if its write characteristic differs.
- `sunset-lamp-tv` — Bavcieu/SSL iStrip+ sunset lamp next to the TV; aliases `sunset lamp`, `rainbow`, `tv lamp`; verified BLE fast helper on mini: `/Users/maxsmacmini/.hermes/legacy-missing-path(scripts/sunset_lamp_fast.sh) off` returns `connected: true` and `write_ok: true`. See `references/house-lights--sunset-lamp-fast-direct-control-20260512.md`.

macOS CoreBluetooth device UUIDs can change; match by BLE advertised names and write characteristics, not only by address.

## When to Use

- User asks to turn on/off/make purple/control the kitchen sink light.
- User asks to control the tall round corner lamp.
- User refers to iStrip, BR Mesh, MELK, backyard, or kitchen blinking red lights.

## Commands

Run the BLE helper with uvx so `bleak` is available:

```bash
uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--house_lights_ble.py scan
uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--house_lights_ble.py tall-round-corner-lamp purple
uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--house_lights_ble.py tall-round-corner-lamp off
uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--house_lights_ble.py unnamed-melk-2073 off
uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--house_lights_ble.py unnamed-melk-9f5e off
uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--house_lights_ble.py kitchen-sink-light off
uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--house_lights_ble.py govee-h617c-0d38 off
```

For sunset/rainbow/TV lamp commands, use the mini fast helper when available, especially if the dashboard API times out:

```bash
ssh -o BatchMode=yes -o ConnectTimeout=6 maxiclaw '/Users/maxsmacmini/.hermes/legacy-missing-path(scripts/sunset_lamp_fast.sh) off'
ssh -o BatchMode=yes -o ConnectTimeout=6 maxiclaw '/Users/maxsmacmini/.hermes/legacy-missing-path(scripts/sunset_lamp_fast.sh) on'
```

Treat output containing `connected: true` and `write_ok: true` as command-level verification. If the dashboard `POST /api/house-lights/sunset-lamp-tv/action` times out, retry with this helper before reporting failure.

For future non-BLE devices, use the conservative Home Assistant bridge helper after `HASS_URL`/`HASS_TOKEN` or `HOMEASSISTANT_URL`/`HOMEASSISTANT_TOKEN` are configured:

```bash
python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--smart_home_bridge.py status
python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--smart_home_bridge.py state climate.downstairs
python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--smart_home_bridge.py call climate.set_temperature '{"entity_id":"climate.downstairs","temperature":72}'
python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--smart_home_bridge.py call vacuum.return_to_base '{"entity_id":"vacuum.roborock"}'
python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--smart_home_bridge.py call lock.unlock '{"entity_id":"lock.front_door"}' --confirm-dangerous
```

The bridge intentionally blocks dangerous unlock/passcode/user-code actions unless explicitly confirmed.

## Location / Map Notes

- The dashboard at `/Users/maxsmacmini/.openclaw/workspace/light-dashboard` exposes an approximate room map from `/api/house-lights`.
- The two MELK lamps are BLE-only, not Wi-Fi mesh clients. Wi-Fi mesh location can help with Wi-Fi devices, but not these lamps directly.
- Current corrected physical fact from Max: the two MELK lamps should be treated as separate outdoor lights by default, not as one visible tall/corner lamp group.
- Default dashboard labels: `Outdoor MELK light 2073` and `Outdoor MELK light 9F5E`.
- Latest single-Mac BLE RSSI samples: `unnamed-melk-2073` [-72, -81, -76], avg -76.3 dBm; `unnamed-melk-9f5e` [-96, -78, -96], avg -90 dBm; `kitchen-sink-light` [-79, -78, -75], avg -77.3 dBm. Treat this only as near/far from the Mac, not a floor-plan location.
- On 2026-04-28 Max reported additional backyard lights visible/on in the BRMesh app. A 30s Mac BLE scan still saw only two named `MELK-OA10WCT` nodes (`2073`, `9F5E`), so the dashboard now includes locked placeholder `brmesh-backyard-app-lights` for the app-only backyard lights until their individual BLE IDs/group IDs are identified. BRmesh is controlled from Max's iOS iPhone app; Hermes on the Mac cannot drive that iOS app directly. BRmesh instructions from IMG_0251-0254 say Siri Shortcuts are supported but HomeKit is explicitly not supported. Supported Siri command shapes: `Set {scene name}`, `Turn on/off {group/device name}`, `Set {group/device name} to {color name}`, `Set {group/device name} to {brightness percentage}%`, and an interactive brightness prompt. macOS has `/usr/bin/shortcuts`, but `shortcuts list` currently shows no BRmesh/Kasa/Home shortcuts; if Max creates/syncs BRmesh shortcuts, Hermes can trigger them with `shortcuts run <shortcut-name>`. Best bridge names: `Outdoor lights off`, `Outdoor lights on`, `Backyard lights off`, plus Kasa-specific shortcuts if the Kasa app is iPhone-only.
- On 2026-04-28 Max reported a previously pinned outdoor Kasa smart lamp was missing / still on. `python-kasa` discovery and per-host probes on current ARP hosts found no Kasa responses, so the dashboard now includes locked placeholder `kasa-outdoor-lamp` on the outside map. Correct python-kasa syntax is global target before subcommand: `uvx --from python-kasa kasa --target 192.168.1.255 discover list`; to turn off after identifying IP: `uvx --from python-kasa kasa --host <ip> off`. Enable real control only after matching its Kasa app alias/IP, Home Assistant entity, Kasa/Tapo credentials, or an iOS Shortcut synced to the Mac.
- To visually identify which outdoor fixture is which, use dashboard buttons or CLI to set one individual lamp blue/red, then visually confirm and rename it:
  ```bash
  uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--house_lights_ble.py unnamed-melk-2073 blue
  uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--house_lights_ble.py unnamed-melk-9f5e red
  ```

## Protocol Notes

### MELK / BR Mesh

- Power packet: `7e 00 04 <01|00> 00 00 00 00 ef`
- Color packet: `7e 00 05 03 <r> <g> <b> 00 ef`
- Purple uses RGB `a0 00 ff`.

### iStrip / TY / Govee-like

- Power packet shape: 20 bytes, starts `33 01 <01|00>`, XOR checksum in byte 20.
- Known OFF packet sent successfully to `TY`: `3301000000000000000000000000000000000032`.

## Discovery Snapshots

- `references/house-lights--discovery-2026-04-27.md` records the current LAN/BLE discovery pass. Dashboard currently lists 22 house-device cards after removing MacBook/uniclaw/OpenClaw laptop cards: 5 controllable BLE aliases and 17 locked BLE/LAN/expected devices. Important expected capability maps: Resideo AC can set target temperature/mode/fan/hold via HA/Resideo; Roborock can start/pause/dock/room/zone/mop settings via HA Roborock/miio/Valetudo; U-Bolt can lock/unlock/status/battery and possibly passcodes/users via HA U-tec/Z-Wave/Keymaster/Matter; fan/light combos can fan on/off/speed/direction plus attached light on/off/dim/color via HA/Bond/Tuya/HomeKit/Matter/vendor bridge. Unknown or high-risk devices are visible for renaming/research but locked to avoid unsafe writes.

## Dashboard Map Overlay and Daily Location Scan

Dashboard project: `/Users/maxsmacmini/.openclaw/workspace/light-dashboard`.

Current behavior:

- `/api/house-lights` returns all 22 known dashboard items and a single `map.property` object.
- The UI now uses Max's original `/Users/maxsmacmini/Downloads/IMG_0243.PNG` Roborock-style sketch as the source map image layer (`public/legacy-missing-path(assets/house-map-reference.png)`) with clickable overlays. Do not replace it with speculative AI-redrawn SVG unless Max explicitly asks.
- Source-image orientation: FrontYard is top, Backyard is bottom. Right side of the house has the user-marked `U-lock` gate.
- Visible source-image zones include FrontYard, Bedroom1, Washroom, Living room, Bedroom, Kitchen/dining, Backyard, tree/X light cluster, and U-lock gate.
- Six black-circle backyard light markers from the sketch are highlighted. The X/tree cluster is marked as the likely outdoor multi-light cluster; `govee-h617c-0d38`, Tuya A553, and SSL A84D7D are currently placed as tree/backyard candidates pending visual/protocol confirmation.
- Only trusted/meaningful devices are placed on the floorplan overlay; unknown LAN/router devices are intentionally kept in an unplaced list so they are not guessed onto rooms.
- The `Location layer` panel sits below the source map (not beside it), and the app/map width cap is widened so the Roborock-style map can render around ~1040px wide instead of being squeezed by a side panel.
- Each placed dot opens a popup. Verified controllable BLE lamps show rename, On/Off/color controls, editable color palette, and editable schedules; Roborock shows bridge-gated Status/Start/Pause/Stop/Dock controls; U-lock shows status/connection only while jammed/security-sensitive; locked/unknown devices show safety status and an "Open full card" button. Popup closes via X, Escape, or clicking outside it.
- Pins are draggable on the source map. Dragging a pin saves `mapSite` to `/Users/maxsmacmini/.openclaw/workspace/light-dashboard/data/house-light-config.json` via `PUT /api/house-lights/:alias/config`, so slightly wrong item locations should be fixed in the UI instead of by editing coordinates in code.
- The dashboard auto-refreshes every 30 seconds while visible and no map popup is open. The manual Scan action also refreshes `/api/house-lights` afterward. Newly discovered scan devices are added as locked/unplaced auto-discovered items until identified.
- Color palettes and schedules are persisted in `data/house-light-config.json`. Custom palette colors use strict `hex:#rrggbb` actions; `house_lights_ble.py` accepts named colors and strict hex colors. Dashboard schedules run only while the dashboard server is running, and only for `controllable: true` aliases.
- Dashboard bridge endpoints now exist for non-light devices:
  - `GET /api/house-bridge/status` reports Home Assistant bridge env/config and Roborock/U-lock entity status.
  - `GET /api/house-devices/:alias/state` checks bridge state for supported non-light items.
  - `POST /api/house-devices/:alias/action` is allowlisted. Roborock supports `status`, `start`, `pause`, `stop`, `dock` through HA `vacuum.*` services once `HASS_URL`/`HASS_TOKEN` and a matching vacuum entity exist. U-lock supports `status` only while jammed/security-sensitive; `unlock`/`open`/code actions are blocked.
- Required bridge env for live Roborock/U-lock control: `HASS_URL` or `HOMEASSISTANT_URL`, `HASS_TOKEN` or `HOMEASSISTANT_TOKEN`; optional explicit entity env: `ROBOROCK_ENTITY_ID`, `ULOCK_ENTITY_ID` if HA discovery names are not obvious.
- Dashboard supports user-created light groups through `POST /api/house-light-groups`; groups are stored in `data/house-light-config.json` under `groups`, shown as `type: user-group`, and fan out control actions to their member lights. Default visible lights should remain separated; Max creates groups himself.
- `unnamed-melk-2073` and `unnamed-melk-9f5e` default to outdoor lights with schedules: on at computed local sunset for `917 SW 18th Ct, Fort Lauderdale` and off at `00:30`. Old Hermes cron jobs `6b71a8a93c25` (18:00 purple group) and `4a7ecc360319` (23:30 group off) were paused on 2026-04-28 because they controlled the hidden legacy group at fixed times, not sunset/12–1am separated outdoor lights.
- `u-bolt-dfe2` is labeled `U-Lock gate` and plotted at the right-side gate, but remains locked until a verified HA/Matter/Z-Wave/cloud bridge exists and explicit human confirmation is required for unlock/code changes.
- Indoor location guidance: BLE/Wi-Fi RSSI should be shown as room/proximity confidence, not exact dots. Real live coordinates need calibrated infrastructure such as ESPresense/room-assistant for room-level presence, Wi-Fi RTT-capable APs/devices, BLE AoA, or UWB anchors/tags.
- A `Quick light controls` panel appears near the top of the page with live On/Off/color buttons for the verified controllable BLE lights, plus a `Jump to map` link.
- Static assets are cache-busted and served with no-store headers because the user previously refreshed and still saw stale/missing UI.
- `govee-h617c-0d38` is currently the outdoor/exterior lamp-strip candidate on the property map; exact outdoor lamp identity still needs visual confirmation and/or bridge discovery.
- Real Roborock/indoor map support is still pending Home Assistant, Valetudo, or Xiaomi map integration. Until then, the indoor floor plan is approximate/manual.

Daily read-only BLE presence/RSSI scan:

```bash
uvx --with bleak python ~/.hermes/skills/smart-home/house-lights/scripts/house-lights--daily_ble_location_scan.py --timeout 12 --output /Users/maxsmacmini/.openclaw/workspace/light-dashboard/data/ble-location-history.json
```

- Script records known BLE visibility/RSSI without connecting or writing to devices.
- Output path is read by the dashboard and displayed under Home location as latest BLE scan status.
- Hermes cron job `59deff6f66e3` / `house-ble-location-daily-scan` runs daily at `20 7 * * *` local time.
- RSSI from one Mac is only presence/near-far evidence, not reliable indoor positioning.

## Roborock Map / Home Location Research

Best path to replace the manual dashboard map with the robot's real house map:

1. Home Assistant Roborock integration — stock-firmware path. Use HA as the broker, fetch the map camera/image server-side, read vacuum/room/segment state, and call HA services for room/zone cleaning. Sources: `https://www.home-assistant.io/integrations/roborock/`, `https://developers.home-assistant.io/docs/api/rest/`.
2. Valetudo — best true-local/no-cloud path if the exact robot model is supported/rooted. Dashboard can consume Valetudo REST/MQTT/map data directly or through HA/MQTT. Source: `https://valetudo.cloud/`.
3. Xiaomi Cloud Map Extractor / Xiaomi Vacuum Map Card — fallback/validation path when HA native map support is insufficient; useful for map calibration, rooms/segments, and Lovelace UI patterns. Sources: `https://github.com/PiotrMachowski/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor`, `https://github.com/PiotrMachowski/lovelace-xiaomi-vacuum-map-card`.

Safe home-location order:

1. Prefer Home Assistant configured location from `/api/config` or `zone.home` if HA credentials are configured. This is explicit user-configured lat/lon.
2. Browser Geolocation API on localhost is transparent and permissioned; dashboard can store coordinates locally in browser localStorage.
3. macOS Core Location is also permissioned but needs OS approval/app entitlement or a helper.
4. Public IP geolocation is coarse only; do not treat it as the address.
5. Wi-Fi/BSSID geolocation can be accurate but sends nearby router identifiers to a third party; only do it with explicit consent.

Current machine inspection after research: no `HASS_URL`/`HASS_TOKEN`, Roborock, Xiaomi, miio, or Valetudo env/CLI config was present, so the dashboard now shows map-source candidates rather than pretending it can fetch the robot map.

## Active Schedules

Current dashboard defaults for outdoor MELK lights:

- `unnamed-melk-2073` — `sunset` on, `00:30` off.
- `unnamed-melk-9f5e` — `sunset` on, `00:30` off.

Current indoor dashboard schedules, stored as config overrides in `/Users/maxsmacmini/.openclaw/workspace/light-dashboard/data/house-light-config.json`:

- `kitchen-sink-light` — `18:30` on, `23:59` off.
- `sunset-lamp-tv` — `18:30` on, `23:59` off.

When Max says "turn off scheduled lights", treat the obvious default as: immediately send `off` to every currently controllable light that has an active dashboard schedule. Do not silently disable recurring schedules unless he explicitly says "disable schedules", "stop the schedule", or similar. In the final, explicitly distinguish: "turned off now" vs "recurring schedule disabled/not disabled." This avoids accidentally changing future automation while still handling the immediate household request.

These schedules are dashboard-server schedules: defaults are in `/Users/maxsmacmini/.openclaw/workspace/light-dashboard/src/server.js`, and user overrides live in `data/house-light-config.json`. They run only while the light-dashboard server is up. The scheduler calls the same `/api/house-lights/:alias/action` execution path; verify that path directly when debugging. Current reliable BLE launch wrappers on `maxiclaw` are `/Users/maxsmacmini/.hermes/legacy-missing-path(scripts/house_light_fast.sh)` and `/Users/maxsmacmini/.hermes/legacy-missing-path(scripts/sunset_lamp_fast.sh)`; they must launch `.command` files with `open -a Terminal` and wait for an exact per-run log. Do not regress them to `osascript ... do script` or glob-only “latest log” checks. Verify with the live API; note the response key is `lights`, not `items`:

```bash
ssh maxiclaw 'python3 - <<'"'"'PY'"'"'
import json, urllib.request
items=json.load(urllib.request.urlopen("http://127.0.0.1:3037/api/house-lights")).get("lights", [])
for item in items:
    if item.get("id") in ["kitchen-sink-light","sunset-lamp-tv","unnamed-melk-2073","unnamed-melk-9f5e"]:
        print(item["id"], item.get("schedules"))
PY'
```

When Max asks to change house-light schedules, prefer editing the dashboard config overrides instead of creating new Hermes cron jobs. Back up the config first, update only the requested aliases, then verify through `/api/house-lights`:

```bash
ssh maxiclaw 'python3 - <<'"'"'PY'"'"'
import json, shutil, datetime
from pathlib import Path
p=Path("/Users/maxsmacmini/.openclaw/workspace/light-dashboard/data/house-light-config.json")
backup=p.with_name("house-light-config.json.before-schedule-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
shutil.copy2(p, backup)
data=json.load(open(p))
data.setdefault("devices", {})
schedules=[
  {"id":"inside-evening-on","time":"18:30","action":"on","enabled":True,"label":"On at 6:30 PM"},
  {"id":"inside-night-off","time":"23:59","action":"off","enabled":True,"label":"Off at 11:59 PM"},
]
for alias in ["kitchen-sink-light", "sunset-lamp-tv"]:
    data["devices"].setdefault(alias, {})["schedules"] = schedules
json.dump(data, open(p,"w"), indent=2)
print("backup", backup)
PY'
```

Paused legacy Hermes cron jobs:

- `6b71a8a93c25` / `house-lights-corner-lamps-on-purple` — was `0 18 * * *` on hidden legacy `tall-round-corner-lamp`; paused 2026-04-28.
- `4a7ecc360319` / `house-lights-corner-lamps-off-night` — was `30 23 * * *` on hidden legacy `tall-round-corner-lamp`; paused 2026-04-28.
- `59deff6f66e3` / `house-ble-location-daily-scan` — active read-only BLE presence/RSSI scan, not a control schedule.

List/update/remove Hermes cron schedules only when the user is asking about cron jobs themselves. Never guess job IDs; list first if changing them.

## Common Pitfalls

1. Do not rely on the old OpenClaw dashboard for these devices; it only had placeholder generic control.
2. If kitchen light blinks red, it may be pairing/reset mode, not a normal color state.
3. BLE scans may miss distant devices. Retry scans before deciding a light is gone.
4. Avoid renaming based on CoreBluetooth UUID alone; advertised names are more stable for this setup.
5. If Max says "jobs above" or asks where a light action/schedule is running from, treat it as a house-light operational audit, not an X/social audit. Check local cron plus `ssh maxiclaw ~/.hermes/cron/jobs.json`, then distinguish dashboard schedules from Hermes cron jobs.
6. Do not recreate paused legacy `tall-round-corner-lamp` cron jobs for routine schedules. The current preferred schedule surface is the mini light-dashboard config overrides, with separate indoor/outdoor aliases.
7. For the sunset/rainbow/TV lamp, dashboard API timeouts can hide a successful underlying BLE path. If `POST /api/house-lights/sunset-lamp-tv/action` hangs, run `/Users/maxsmacmini/.hermes/legacy-missing-path(scripts/sunset_lamp_fast.sh) <action>` on `maxiclaw` and check its log for `write_ok: true` before reporting failure.
8. If dashboard schedules log `Command failed: /Users/maxsmacmini/.hermes/legacy-missing-path(scripts/house_light_fast.sh) ...` with empty stdout/stderr, test `open -a Terminal` vs `osascript`. On 2026-05-12, `osascript` hung and created no logs while `open -a Terminal <script.command>` worked. Also ensure wrappers wait for an exact expected log path, not `ls latest`, to avoid stale-log false success.

## Verification Checklist

- [ ] Scan sees `TY` for kitchen-sink-light or `MELK-OA10WCT` for tall-round-corner-lamp.
- [ ] Command writes to the expected characteristic without exception.
- [ ] If physical state matters, ask user to visually confirm because these cheap BLE controllers do not expose reliable state reads.

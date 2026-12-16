# House discovery snapshot — 2026-04-27 / capability update

## Dashboard state

Dashboard path: `/Users/maxsmacmini/.openclaw/workspace/light-dashboard`
Dashboard URL: `http://127.0.0.1:3000`

The UI is now a House Device Dashboard, not just lights.

Current `/api/house-lights` state after user-requested cleanup:

- 22 total cards.
- 5 controllable BLE light entries.
- 17 locked entries for unknown BLE devices, expected smart-home categories, router, and unidentified LAN devices.
- Removed laptop/OpenClaw host cards from the house-device list:
  - `network-192-168-1-171` MacBook Pro / AirPlay / OpenClaw mDNS
  - `network-192-168-1-177` MacBook Air / AirPlay
  - `network-192-168-1-205` uniclaw / AirPlay / Express 3000
  - no `maxiclaw`/current-Mac card is present in the device list.

Verification performed:

- `node --check src/server.js` OK.
- `node --check public/app.js` OK.
- `python3 -m py_compile scripts/smart_home_bridge.py` OK.
- `uvx --with bleak python -m py_compile scripts/house_lights_ble.py` OK.
- Browser loaded `http://127.0.0.1:3000` with title `House Device Dashboard`.
- Browser console had no JS errors.
- `/api/house-lights` returned count 22, controllable 5, locked 17, with no MacBook/uniclaw/maxiclaw IDs.

## Controllable BLE light aliases

- `tall-round-corner-lamp`
  - Group for both MELK devices.
  - Capabilities: power, color.
  - Control: direct BLE MELK/BRMesh characteristic `0000fff3-0000-1000-8000-00805f9b34fb`.
- `unnamed-melk-2073`
  - Name: `MELK-OA10WCT`
  - Address: `2073D906-F9DB-2980-0360-A47CA71527A5`
  - Service: `0000fff0-0000-1000-8000-00805f9b34fb`
  - Write char: `0000fff3-0000-1000-8000-00805f9b34fb`
- `unnamed-melk-9f5e`
  - Name: `MELK-OA10WCT`
  - Address: `9F5E3530-2D32-D6B5-710C-DFDCF8D064A0`
  - Service: `0000fff0-0000-1000-8000-00805f9b34fb`
  - Write char: `0000fff3-0000-1000-8000-00805f9b34fb`
- `kitchen-sink-light`
  - Name: `TY`
  - Address: `CD0B933A-17B6-F3C3-B221-C92423C2C0CD`
  - Service: `00001910-0000-1000-8000-00805f9b34fb`
  - Write char: `00002b11-0000-1000-8000-00805f9b34fb`
- `govee-h617c-0d38`
  - Seen earlier as `Govee_H617C_0D38`; not visible in latest scan.
  - Configured through guarded Govee-like BLE path only if advertising/matching expected characteristic.

## Locked BLE/device cards

- `tuya-a553`
  - Name: `tuya`
  - Address: `A553D484-044A-FE6A-0C49-912C1117D404`
  - Service: `0000fd50-0000-1000-8000-00805f9b34fb`
  - Write char: `00000001-0000-1001-8001-00805f9b07d0`
  - Locked: Tuya BLE protocol/local key not known.
- `ssl-a84d7d`
  - Name: `SSL-A84D7D`
  - Address: `7DD39EDB-9E1E-39E7-D087-696678645396`
  - Services: `0000ac50-1212-efde-1523-785fedbeda25`, `0000ae00-0000-1000-8000-00805f9b34fb`
  - Locked: protocol not known.
- `se1c037daf86cb641c`
  - Latest name: `🔑 Arber&Nina`
  - Address: `7776158F-A300-7CA1-B018-F3F31D3EA39B`
  - Advertised UUID: `00001122-0000-1000-8000-00805f9b34fb`
  - Previously connected service: `00000211-b2d1-43f0-9b88-960cebf8b91e`
  - Locked: likely not a light.
- `u-bolt-dfe2`
  - Name: `U-Bolt`
  - Address: `DFE2CD4C-72C4-0E3F-7E3F-662F7ED9C2A5`
  - Advertised UUIDs: `0000ffc0-0000-1000-8000-00805f9b34fb`, `00007200-0000-1000-8000-00805f9b34fb`
  - Locked: house lock, no direct BLE writes.

## Researched expected capabilities and safe control paths

### Resideo AC / thermostat

Can usually do once integrated:

- read current temperature/humidity/state
- set target temperature
- change mode: heat/cool/off/auto when supported
- change fan mode: auto/on/circulate when supported
- set temporary/permanent hold
- resume/clear hold/schedule

Best control paths:

- Home Assistant climate entity via Honeywell Home/Resideo, Total Connect Comfort, or HomeKit Controller.
- Direct Resideo/Honeywell Home API with OAuth if Home Assistant is not used.

Safety:

- Read device capabilities dynamically.
- Enforce min/max setpoints and auto-mode deadband.
- Respect compressor protection; debounce commands.
- Prefer HA/Hermes automations over editing native thermostat schedules unless explicitly verified.

### Roborock cleaning robot

Can usually do once integrated:

- start/pause/stop cleaning
- return to dock
- locate robot
- set fan/suction speed
- clean rooms/segments
- clean zones
- set mop/water/scrub modes on supported models
- read battery, error, consumables, dock state

Best control paths:

- Home Assistant Roborock integration.
- Xiaomi miio for older/local-token models.
- Valetudo for supported rooted/local-only robots.

Safety:

- Expose only whitelisted HA scripts/zones.
- Do not let an LLM invent map coordinates.
- Check battery/errors/pets/cables/open doors/no-go/no-mop zones before cleaning.

### U-Bolt house lock

Can usually do once integrated:

- lock/unlock
- read lock state
- read battery
- view logs/events depending integration
- manage passcodes/users/invitations through official U-tec app; possibly through Z-Wave JS/Keymaster for Z-Wave models

Best control paths:

- Home Assistant Ultraloq/U-tec cloud integration for lock/unlock/status/battery.
- Home Assistant Z-Wave JS + Keymaster if this is a Z-Wave U-Bolt variant and code slots are exposed.
- Home Assistant Matter if this is a Matter-capable model.
- Official U-tec app for passcodes, invitations, users, fingerprints.

Safety:

- Do not use direct BLE writes for a door lock.
- Require explicit human confirmation for unlock and passcode/user changes.
- Keep dashboard off the public internet; use VPN/Tailscale for remote access.
- Audit-log all lock/unlock/code-change commands.

### Fans with attached lights

Can usually do once integrated:

- fan on/off
- set speed percentage or preset speed
- reverse direction
- oscillation/breeze mode if supported
- attached light on/off
- dim attached light
- set color temperature/color if supported

Likely control paths:

- Home Assistant fan + light entities via Bond, Tuya/Smart Life, HomeKit, Matter, Kasa/Tapo, Hunter, Modern Forms, or vendor bridge.
- Treat fan and attached light as separate controls once discovered.

Safety:

- Locked until vendor/entity is known.
- Avoid assuming fan direction/speed enum names; query entity supported features first.

## Tool/script updates

Added script:

`/Users/maxsmacmini/.hermes/skills/smart-home/house-lights/scripts/smart_home_bridge.py`

Purpose:

- conservative Home Assistant REST helper for future non-BLE devices.
- reads `HASS_URL`/`HOMEASSISTANT_URL` and `HASS_TOKEN`/`HOMEASSISTANT_TOKEN` from env.
- supports `status`, `state`, and `call`.
- blocks dangerous lock/passcode/user-code services unless `--confirm-dangerous` is supplied.

Example commands:

```bash
python ~/.hermes/skills/smart-home/house-lights/scripts/smart_home_bridge.py status
python ~/.hermes/skills/smart-home/house-lights/scripts/smart_home_bridge.py state climate.downstairs
python ~/.hermes/skills/smart-home/house-lights/scripts/smart_home_bridge.py call climate.set_temperature '{"entity_id":"climate.downstairs","temperature":72}'
python ~/.hermes/skills/smart-home/house-lights/scripts/smart_home_bridge.py call vacuum.return_to_base '{"entity_id":"vacuum.roborock"}'
python ~/.hermes/skills/smart-home/house-lights/scripts/smart_home_bridge.py call lock.unlock '{"entity_id":"lock.front_door"}' --confirm-dangerous
```

## Network/LAN discovery notes retained

Current LAN from this Mac:

- Host IP: `192.168.1.206/24` on `en1`.
- macOS reports default route through VPN `utun11`, but local LAN discovery on `192.168.1.0/24` works.
- `networksetup` reports not associated even when `en1` has LAN IP; System Profiler redacts SSID and shows 5GHz association.
- Previous attempts to join `mindfold guest` failed with macOS join errors; do not store Wi-Fi password in this skill.

Negative smart-home discovery from latest full scan:

- No visible HomeKit `_hap._tcp`.
- No visible Matter `_matter._tcp` / `_matterc._udp`.
- No Hue, Nanoleaf, Shelly, Tapo/Kasa, Wiz, WLED, Yeelight, Miio/Roborock, Resideo/HVAC, fan-specific service, SSDP/UPnP, or Tuya LAN response on current network.
- Doppler/env had no obvious Home Assistant, Resideo, Roborock, Tuya, Kasa/Tapo, Govee, Wiz credentials.
- Shortcuts had no relevant smart-home shortcuts beyond unrelated `Get Physical Activity`.

Remaining locked LAN cards:

- `network-192-168-1-141` — MAC `6a:c3:b9:c4:ac:43`, ping responds.
- `network-192-168-1-155` — MAC `c6:2a:f5:00:4b:c5`, ARP-only.
- `network-192-168-1-172` — MAC `fe:fe:8a:16:1e:af`, ping responds.
- `network-192-168-1-174` — MAC `98:29:a6:d2:41:66`, ARP-only.
- `network-192-168-1-175` — MAC `92:59:3f:fc:3f:6f`, ARP-only.
- `network-192-168-1-190` — MAC `ba:13:ec:44:c6:7e`, ping responds.
- `network-192-168-1-192` — MAC `9e:0a:6c:5b:28:36`, ping responds.
- `network-192-168-1-193` — MAC `1a:37:77:d7:7f:fc`, ARP-only.
- `network-192-168-1-204` — MAC `4a:95:f0:4a:82:5a`, ARP-only.
- `router-192-168-1-254` — router/gateway, DNS/HTTP/HTTPS.

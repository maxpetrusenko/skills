---
name: lights
description: Use when Max asks to control house lights, corner lights, WORLD WIN/MELK floor lamps, Tapo 3-bulb lamp, or sunset/rainbow TV lamp. Routes to the fastest verified path and avoids loading heavy house-light docs for common commands.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [smart-home, lights, fast-path, home-assistant, ble, matter]
    related_skills: [corner-lights-fast, house-lights, smart-home-local-control-triage]
---

# Lights Fast Path

## Use First

For normal commands, run the fast helper where it actually exists. On Max's current MBP profile the local `~/.hermes/scripts/light_fast.sh` may be absent; the working copy is usually on `maxiclaw`:

```bash
ssh -o BatchMode=yes -o ConnectTimeout=6 maxiclaw '/Users/maxsmacmini/.hermes/scripts/light_fast.sh <light> <action>'
```

If a local helper exists, this is also valid:

```bash
~/.hermes/scripts/light_fast.sh <light> <action>
```

Examples:

```bash
ssh maxiclaw '/Users/maxsmacmini/.hermes/scripts/light_fast.sh corner off'
ssh maxiclaw '/Users/maxsmacmini/.hermes/scripts/light_fast.sh corner purple'
ssh maxiclaw '/Users/maxsmacmini/.hermes/scripts/light_fast.sh tapo-1 off'
ssh maxiclaw '/Users/maxsmacmini/.hermes/scripts/light_fast.sh tapo-3 on'
ssh maxiclaw '/Users/maxsmacmini/.hermes/scripts/light_fast.sh sunset off'
```

## Routing

- `corner`, `corner-lights`, `world-win`, `melk` -> `corner_lights_fast.sh` -> two WORLD WIN / MELK-OA10WCT floor lamps.
- `melk-2073`, `melk-9f5e` -> individual WORLD WIN / MELK lamp via `house_light_fast.sh`.
- `tapo-1`, `tapo-3`, `3bulb`, `3-bulb`, `3_bulb_lamps` -> Home Assistant DIRECT on maxiclaw (NOT the dashboard — its tapo aliases are stale and 500). HA entities: `light.3bulb_lamp1`, `light.3bulb_lamp_2`, `light.3bulb_lamp3`, group `light.3_bulb_lamps`. Call `light.turn_on` / `light.turn_off` via HA REST with refresh-token auth from maxiclaw (env in dashboard pid: `HOME_ASSISTANT_URL` / `HOME_ASSISTANT_REFRESH_TOKEN`).
- `tapo-2` is locked until paired into HA.
- `sunset`, `rainbow`, `tv-lamp` -> local MBP `~/.hermes/scripts/sunset_lamp_local_fast.sh` first when available; fallback to maxiclaw sunset BLE wrapper. Currently on/off plus basic colors.

## 3-Bulb Lamp Schedules (HA automations)

HA instance on maxiclaw (`com.hermes.homeassistant` launchd agent, config `~/.homeassistant`, runs as venv `~/.homeassistant-core/venv/bin/hass`). Timezone fixed to `America/New_York` (was UTC). Automations live in `~/.homeassistant/automations.yaml` (included via configuration.yaml):

- `1723_bulb_lamp_on_1830` / `3 Bulb Lamp On 6:30 PM` — `light.turn_on light.3_bulb_lamps` at 18:30 daily.
- `1723_bulb_lamp_off_2330` / `3 Bulb Lamp Off 11:30 PM` — `light.turn_off light.3_bulb_lamps` at 23:30 daily.

Edit automations.yaml on maxiclaw then `launchctl kickstart -k gui/$(id -u)/com.hermes.homeassistant` (or `automation.reload` service via HA API) to apply. Verify via `api/states/automation.*`.

## Current Permission Caveat

WORLD WIN/MELK and sunset/rainbow are BLE devices. If the command fails with `BleakBluetoothNotAvailableError` or `DENIED_BY_UNKNOWN`, this is macOS Bluetooth privacy/TCC on max-mini, not the light protocol.

Fix path:

1. On max-mini, open System Settings -> Privacy & Security -> Bluetooth.
2. Enable Terminal.
3. If Python appears, enable it too.
4. If there is no prompt, run `~/.hermes/scripts/light_fast.sh corner off` from a visible Terminal on max-mini and click Allow.
5. Retry the Hermes command.

## Scheduled Lights / Watchdog Route

If Max says scheduled lights did not turn on, wants lights on at a specific time, or asks for monitoring that checks actual on/off state, escalate from this fast path to `smart-home-local-control-triage` and its `references/light-schedule-watchdog-pattern.md` reference. Do not merely add another BLE command. Verify real schedule times (`06:30` AM vs `18:30` PM), check whether mini GUI launchd services are alive, and use a main-Mac SSH/Hermes fallback when mini user LaunchAgents are down.

## Response Rule

Do not use Alexa/voice-bridge fallbacks for Max's lights unless he explicitly asks; it is too loud in the house and currently unreliable.

Only say the lights are physically off/on if Max confirms or a camera/sensor/API verifies it. BLE write logs prove command delivery, not physical state.

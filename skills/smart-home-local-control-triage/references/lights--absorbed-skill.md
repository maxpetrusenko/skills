# Absorbed skill: lights

Original active skill package: `smart-home/lights`. Archived package will be under `.archive/umbrella-pass-20260604-163916/smart-home/lights`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `lights--` prefix when present.

Support files re-homed:

---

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

For normal commands, run:

```bash
~/.hermes/legacy-missing-path(scripts/light_fast.sh) <light> <action>
```

Examples:

```bash
~/.hermes/legacy-missing-path(scripts/light_fast.sh) corner off
~/.hermes/legacy-missing-path(scripts/light_fast.sh) corner purple
~/.hermes/legacy-missing-path(scripts/light_fast.sh) tapo-1 off
~/.hermes/legacy-missing-path(scripts/light_fast.sh) tapo-3 on
~/.hermes/legacy-missing-path(scripts/light_fast.sh) sunset off
```

## Routing

- `corner`, `corner-lights`, `world-win`, `melk` -> `corner_lights_fast.sh` -> two WORLD WIN / MELK-OA10WCT floor lamps.
- `melk-2073`, `melk-9f5e` -> individual WORLD WIN / MELK lamp via `house_light_fast.sh`.
- `tapo-1`, `tapo-3` -> dashboard -> Home Assistant Matter entities.
- `tapo-2` is locked until paired into HA.
- `sunset`, `rainbow`, `tv-lamp` -> sunset BLE fast wrapper, currently on/off only.

## Current Permission Caveat

WORLD WIN/MELK and sunset/rainbow are BLE devices. If the command fails with `BleakBluetoothNotAvailableError` or `DENIED_BY_UNKNOWN`, this is macOS Bluetooth privacy/TCC on max-mini, not the light protocol.

Fix path:

1. On max-mini, open System Settings -> Privacy & Security -> Bluetooth.
2. Enable Terminal.
3. If Python appears, enable it too.
4. If there is no prompt, run `~/.hermes/legacy-missing-path(scripts/light_fast.sh) corner off` from a visible Terminal on max-mini and click Allow.
5. Retry the Hermes command.

## Response Rule

Only say the lights are physically off/on if Max confirms or a camera/sensor verifies it. BLE write logs prove command delivery, not physical state.

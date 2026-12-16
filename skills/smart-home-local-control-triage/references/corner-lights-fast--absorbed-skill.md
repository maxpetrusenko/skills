# Absorbed skill: corner-lights-fast

Original active skill package: `smart-home/corner-lights-fast`. Archived package will be under `.archive/umbrella-pass-20260604-163916/smart-home/corner-lights-fast`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `corner-lights-fast--` prefix when present.

Support files re-homed:
- `scripts/corner-lights-fast--corner_lights_fast.sh`

---

---
name: corner-lights-fast
description: Use when Max asks to turn corner lights/tall round corner lamp on, off, or set a simple color. Uses the mini GUI-authorized BLE fast path instead of loading the heavy house-light dashboard notes.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [smart-home, lights, ble, fast-path, mini]
    related_skills: [house-lights, smart-home-local-control-triage]
---

# Corner Lights Fast Path

## Overview

Use this for the common hot path: Max asks to control the corner lights / tall round corner lamp. Do not load or summarize the giant dashboard/map history unless the task is about discovery, renaming, schedules, map placement, or Home Assistant bridge work.

The corner lights are the two `MELK-OA10WCT` BLE lamps controlled through the `tall-round-corner-lamp` alias in `house_lights_ble.py`.

## When to Use

Use for:

- “turn on corner lights”
- “turn off corner lights”
- “turn on/off the corner of the living room lights”
- “turn off corner living room lights”
- “make corner lights purple/white/red/green/blue”
- “turn off tall round corner lamp”

Do not use for:

- unknown lights or room discovery — load `smart-home-local-control-triage`.
- dashboard/map/schedule edits — load `house-lights`.
- locks, robot vacuum, thermostat, or unsafe device actions.

## Fast Command

Run from the main Mac:

```bash
~/.hermes/scripts/corner-lights-fast--corner_lights_fast.sh on
~/.hermes/scripts/corner-lights-fast--corner_lights_fast.sh off
~/.hermes/scripts/corner-lights-fast--corner_lights_fast.sh purple
```

Supported actions: `on`, `off`, `purple`, `white`, `red`, `green`, `blue`, `#rrggbb`, `hex:#rrggbb`.

The wrapper:

1. Copies a tiny `.command` action script to `maxiclaw` by default (`CORNER_LIGHTS_HOST` can override).
2. Launches it in the logged-in GUI Terminal with `open -a Terminal <script>` so macOS Bluetooth privacy/TCC allows CoreBluetooth. Do **not** use `osascript` here; it has hung from SSH/LaunchAgent contexts on this machine.
3. Uses `~/.hermes/ble-venv/bin/python` with preinstalled `bleak` when available, falling back to `uvx --with bleak`.
4. Waits for the exact per-run `~/.hermes/logs/corner-lights-<action>-<timestamp>.log` and prints it for verification. Avoid “latest log” glob-only verification because stale logs can create false positives.

## Expected Success Output

```text
tall-round-corner-lamp: matched 2 device(s): MELK-OA10WCT ..., MELK-OA10WCT ...
tall-round-corner-lamp: sent off to MELK-OA10WCT ...
tall-round-corner-lamp: sent off to MELK-OA10WCT ...
done YYYY-MM-DDTHH:MM:SS-0400
```

## Speed Notes

- Direct SSH BLE on `maxiclaw` can fail with `BleakBluetoothNotAvailableError` because macOS denies Bluetooth to non-GUI/unauthorized processes.
- The GUI Terminal path is currently the reliable path, but launch it with `open -a Terminal <script.command>`; `osascript ... do script` can hang and fail to create logs.
- Preinstalled `~/.hermes/ble-venv` avoids repeated `uvx --with bleak` environment startup.
- Typical end-to-end time is ~7–10 seconds including verification sleep; the actual BLE writes finish faster.

## Common Pitfalls

1. Loading the giant `house-lights` skill for the common on/off command. Use this skill first.
2. Claiming physical success before reading the log. These BLE lights do not expose reliable state reads; command/write verification is only evidence that a packet was sent/accepted, not physical proof the lamp is dark.
3. If Max says the light is still on after a “successful” log, trust Max over the BLE log. Do not just resend the same command and claim success. Re-check mapping/protocol, run individual device actions if needed, inspect the dashboard schedule logs, and phrase the result as “off command sent / write verified” unless there is visual or sensor confirmation.
4. Running plain `ssh maxiclaw 'uvx --with bleak ...'`; macOS TCC may deny Bluetooth. A failure like `BleakBluetoothNotAvailableError: Bluetooth is not authorized` over SSH is a TCC/GUI-session problem, not proof the lamps are absent.
4. Using `osascript` to tell Terminal to run the script; on 2026-05-12 it hung from SSH/LaunchAgent contexts and the cron/dashboard path failed with empty `Command failed` errors. Use `open -a Terminal <script.command>` and verify the exact per-run log.
5. If the wrapper hangs or no log appears, check whether Terminal is logged in/unlocked on `maxiclaw` and whether the devices are advertising.
6. If Max asks whether you can *see* the light, do not answer from the BLE log. Check for a real camera/dashboard first, and if only command logs are available say that physical visual confirmation is unavailable.

## Response Style

For routine on/off requests after the wrapper verifies both writes, keep the user-facing reply one short sentence, e.g. “Corner lights are on/off.” Include verification detail only if there was a failure, ambiguity, or Max asks.

## Verification Checklist

- [ ] Wrapper printed a newest `corner-lights-<action>-*.log` path.
- [ ] Log says `matched 2 device(s)`.
- [ ] Log says `sent <action>` to both MELK addresses.
- [ ] If the user reports the lamp is still physically on, treat the log as insufficient: say that only BLE write verification is available, then debug mapping/protocol or run individual device tests instead of claiming the room state.
- [ ] If Max asks whether you can *see* the light, do not answer from the BLE log. Check for a real camera/dashboard first, and if only command logs are available say that physical visual confirmation is unavailable.
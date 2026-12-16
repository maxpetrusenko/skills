# Kasa/Tapo/Casa Bluetooth setup-mode triage

Use when Max says a Casa/Kasa/Tapo light is in Bluetooth mode and asks to connect it to the house light network.

## What to verify first

```bash
command -v kasa tapo shortcuts || true
python3 - <<'PY'
import os
for k in ['KASA_USERNAME','KASA_PASSWORD','TAPO_USERNAME','TAPO_PASSWORD','TPLINK_USERNAME','TPLINK_PASSWORD','HASS_URL','HASS_TOKEN','HOMEASSISTANT_URL','HOMEASSISTANT_TOKEN']:
    print(k, 'set' if os.getenv(k) else 'unset')
PY
shortcuts list 2>/dev/null | egrep -i 'casa|kasa|tapo|light|lamp|outdoor|backyard|pair' || true
uvx --from python-kasa kasa --target 192.168.1.255 discover list
networksetup -listallhardwareports
networksetup -getairportnetwork en0 2>/dev/null || true
```

Also run a read-only BLE scan, but do not write unless the protocol and target identity are verified.

## Key lesson

`python-kasa wifi join` exists, but it is for an already reachable Kasa device host. It does not solve BLE onboarding from a Mac that lacks Wi‑Fi/vendor credentials/Shortcut/HA bridge. A light in Bluetooth setup mode usually needs the vendor phone app first.

## Decision

- LAN device discovered: verify alias/model/IP, then use `python-kasa` or Home Assistant.
- No LAN device but synced Shortcut exists: use the Shortcut as bridge and label verification limits.
- No LAN/credentials/Shortcut/HA and Mac has no Wi‑Fi: blocked for onboarding; keep dashboard placeholder locked.
- Unknown BLE candidate only: read GATT for identity, but no random writes.

## Session evidence pattern

In the 2026-05-02 Casa/Kasa check, Kasa LAN discovery found none, no creds/Shortcuts were present, Mac mini reported no Wi‑Fi interface, and the only visible `SSL-A84D7D` BLE device was already the known sunset/rainbow TV lamp. The correct action was to update the dashboard placeholder as setup-pending, not attempt control.

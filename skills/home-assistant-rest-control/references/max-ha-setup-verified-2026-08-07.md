# Max's HA setup — verified 2026-08-07

Context for the 3-bulb lamp request ("enable 3bulb lamp via HA"). HA instance is native
core on maxiclaw, NOT docker.

## HA instance

- URL: `http://127.0.0.1:8123` (listening on `*:8123`)
- Process: `/Users/maxsmacmini/.homeassistant-core/venv/bin/hass --config /Users/maxsmacmini/.homeassistant`
- Version: 2026.5.4, location "Home"

## Credentials location

- Dashboard process (pid varies, look for `node src/server.js`) runs under
  `doppler run --project api_keys --config prd`, which injects:
  - `HOME_ASSISTANT_URL` (fallback `HOME_ASSISTANT_LAN_URL`) = `http://127.0.0.1:8123`
  - `HOME_ASSISTANT_REFRESH_TOKEN` (NOT `HASS_TOKEN` — `HASS_TOKEN`/`HASS_URL` are unset)
  - also `HOME_ASSISTANT_USERNAME`, `HOME_ASSISTANT_PASSWORD`, `HOME_ASSISTANT_CLIENT_ID`
- Extract with: `ps eww -p <pid> -o command= | tr " " "\n" | grep -E '^HOME_ASSISTANT_(URL|LAN_URL|REFRESH_TOKEN)='`
- Auth: POST `{base}auth/token` with `grant_type=refresh_token`, `refresh_token=<rt>`, `client_id=http://localhost/` → access token (verified, token len 183).

## 3-bulb lamp entities (LIVE — these work)

| Entity | Friendly | State |
|---|---|---|
| `light.3_bulb_lamps` | 3 Bulb Lamps (group) | on/off |
| `light.3bulb_lamp1` | 3bulb lamp1 | on/off |
| `light.3bulb_lamp_2` | 3bulb lamp 2 | on/off |
| `light.3bulb_lamp3` | 3bulb lamp3 | on/off |

Turning on: `POST api/services/light/turn_on` `{"entity_id":"light.3_bulb_lamps"}` → returns `[]`; verify all 4 read `on` after ~2s.

## STALE dashboard aliases (broken — do not use as-is)

Dashboard aliases `tapo-l535-227` / `tapo-l535-229` (config in
`~/.openclaw/workspace/light-dashboard/data/house-light-config.json` and `src/server.js`)
point at OLD Matter entities `light.smart_multicolor_bulb` / `light.smart_multicolor_bulb_2`,
which HA reports `unavailable`. `light_fast.sh tapo-3 on` → HTTP 500:
`{"ok":false,...,"message":"light.smart_multicolor_bulb_2: Home Assistant accepted on, but state is still unavailable."}`

- `tapo-l535-228` never commissioned into HA — still locked, not controllable.
- Also present: `light.corner_lights` (on), `light.corner_light_2073`, `light.corner_light_9f5e`,
  `light.smart_rgbtw_bulb` (unavailable), switches for Tapo P400M plugs (`switch.3bulb_lamp*_auto_update_enabled` etc.).
- No `matter.*` entities exist in HA (0) — Matter server on maxiclaw (`~/.matter_orion_controller`, port 5580)
  belongs to the separate `matter-orein` dashboard path, not to the HA bulbs.

Fix (offered to Max, not yet done): repoint dashboard aliases to `light.3bulb_lamp1/2/3` or group, unlock `.228` after commissioning.

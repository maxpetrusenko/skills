---
name: home-assistant-rest-control
description: "Use when controlling Home Assistant devices via REST API."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [smart-home, home-assistant, rest, auth, lights]
    related_skills: [smart-home-local-control-triage]
---

# Home Assistant REST Control

## When to Use

- User asks to turn a device on/off through Home Assistant ("via HA", "via Home Assistant").
- A dashboard/bridge wrapper around HA returns HTTP 500 or `state is still unavailable`.
- You need to read HA entity state or call HA services (`light.turn_on`, `switch.toggle`, etc.).

Home Assistant exposes a simple REST API on port 8123. Hermes can drive it directly — no dashboard needed. For this user's house-specific lamp setup (Tapo L535E 3-bulb lamp entity names, maxiclaw paths), the user-owned `smart-home-local-control-triage` skill holds the house map; this skill holds the general mechanism. Verified concrete state for Max's house (HA location, env var names, live vs stale entities, broken dashboard aliases) is in `references/max-ha-setup-verified-2026-08-07.md`.

## Discovery: Where Is HA and What Are the Credentials?

1. **Find HA**: it usually listens on `http://127.0.0.1:8123`. Confirm with:
   ```bash
   lsof -nP -iTCP:8123 -sTCP:LISTEN
   curl -s -m 5 -o /dev/null -w "%{http_code}" http://127.0.0.1:8123/   # 200 = up
   ```
2. **Find credentials in the environment of whatever process already talks to HA** (dashboard/server/bridge). Do NOT assume `HASS_URL`/`HASS_TOKEN` — common names seen in the wild:
   `HASS_URL`, `HASS_TOKEN`, `HOME_ASSISTANT_URL`, `HOME_ASSISTANT_LAN_URL`, `HOMEASSISTANT_URL`, `HOME_ASSISTANT_REFRESH_TOKEN`, `HASS_REFRESH_TOKEN`.
   Extract from a live process (works even when the process runs under a secret manager like Doppler):
   ```bash
   ps eww -p <pid> -o command= | tr " " "\n" | grep -E '^(HOME_ASSISTANT|HASS)_(URL|LAN_URL|REFRESH_TOKEN|TOKEN)=' | cut -d= -f1
   ```
3. If env vars are absent, a long-lived access token from HA's profile page (`http://<ha>/profile`, "Long-lived access tokens") is the simplest static credential: `Authorization: Bearer <token>` directly, no token exchange needed.

## Auth: Refresh Token → Access Token

If you only have a refresh token (common with HA OAuth long-lived apps):

```bash
TOKEN=$(curl -s -m 10 -X POST "${BASE}auth/token" \
  -d "grant_type=refresh_token&refresh_token=${RT}&client_id=http://localhost/" \
  | python3 -c "import json,sys; print(json.load(sys.stdin).get('access_token',''))")
```

Pitfalls (both seen live):
- **Trailing slash**: build `base` as `ha_url` + trailing `/` before concatenating `auth/token`. Concatenating without it yields `nonnumeric port: '8123auth'` — a URL join bug, NOT an HA failure. Prefer `urllib.parse.urljoin` or explicit `base = ha if ha.endswith('/') else ha + '/'`.
- `client_id` must match the client the refresh token was issued to (typically `http://localhost/` for local HA apps).

## Control + Verify

1. **Read state**: `GET {base}api/states/<entity_id>` → `{"state": "on|off|unavailable", "attributes": {...}}`.
2. **Call a service**: `POST {base}api/services/<domain>/<service>` with JSON body `{"entity_id": "<entity_id>"}` (add `brightness`, `rgb_color`, etc. for lights). Successful service calls return `[]`.
3. **Verify after, don't trust the call**: a 200/`[]` service response means HA *accepted* the command, not that the device changed. Re-`GET` the state after ~2s. Devices unreachable at the Matter/radio layer stay `unavailable` even after a successful service call.

## Debugging "Dashboard returned 500"

When a local dashboard wraps HA and returns 500:
- Capture the actual error body with `curl -s` (NOT `-f`/`-fsS`, which hides the body on 5xx).
- `{"ok":false,"message":"... Home Assistant accepted on, but state is still unavailable."}` means HA accepted the command but the underlying device/entity is unreachable — an integration/Matter problem, not a command problem. Check `api/states` for the entity.
- Stale aliases are common: a dashboard may point at old entity IDs (`light.smart_multicolor_bulb`) after devices were re-commissioned under new names. List all entities and pick the live one:
  ```python
  states = GET {base}api/states  # all entities
  lights = [e for e in states if e['entity_id'].startswith('light.')]
  ```

## Checklist

- [ ] HA port confirmed listening (8123 default).
- [ ] Credentials found via live process env or long-lived token.
- [ ] Auth tested: token length > 0.
- [ ] Service call issued and state re-read to verify actual change.

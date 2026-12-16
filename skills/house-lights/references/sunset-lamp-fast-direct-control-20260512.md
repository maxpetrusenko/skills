# Sunset lamp fast direct control — 2026-05-12

Context: Max asked “Turn off sunset lamp.” The live dashboard API identified `sunset-lamp-tv`, but `POST /api/house-lights/sunset-lamp-tv/action` timed out after 30s. The direct fast helper on `maxiclaw` succeeded immediately.

## Verified command

```bash
ssh -o BatchMode=yes -o ConnectTimeout=6 maxiclaw \
  '/Users/maxsmacmini/.hermes/scripts/sunset_lamp_fast.sh off'
```

Successful proof from output:

- `address`: `7DD39EDB-9E1E-39E7-D087-696678645396`
- `action`: `off`
- `char_uuid`: `0000ac52-1212-efde-1523-785fedbeda25`
- `connected`: `true`
- `write_ok`: `true`
- log path pattern: `/Users/maxsmacmini/.hermes/logs/sunset-lamp-off-YYYYMMDD-HHMMSS-*.log`

## Operational rule

For urgent sunset/rainbow/TV lamp commands, prefer the fast direct helper when the dashboard API is slow or times out. A dashboard HTTP timeout is not proof BLE failed; check the fast helper log/result. Report success only when `write_ok: true` is present.

## Discovery command

To identify the alias and schedules through dashboard state:

```bash
ssh maxiclaw 'python3 - <<'"'"'PY'"'"'
import json, urllib.request
items=json.load(urllib.request.urlopen("http://127.0.0.1:3037/api/house-lights")).get("lights", [])
for item in items:
    blob=(item.get("id","")+" "+item.get("label","")+" "+" ".join(item.get("aliases",[]))).lower()
    if "sunset" in blob or "rainbow" in blob or item.get("id")=="sunset-lamp-tv":
        print(item["id"], item.get("label"), item.get("controlDriver"), item.get("schedules"))
PY'
```

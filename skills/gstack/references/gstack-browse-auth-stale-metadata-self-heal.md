# GStack browse auth stale metadata self-heal

Observed on Max's Mac mini, 2026-05-08.

## Symptom

Every `browse` command fails before reaching the browser:

```text
[browse] Auth failed — server may have restarted. Retrying...
[browse] Authentication failed
```

`~/.gstack/browse.json` still points at a live-ish old server PID and token, but the CLI cannot authenticate. `browse restart` may also fail because it needs the same auth path.

## Safe bounded repair

Only do this when no active user/browser task is in progress, because it kills the GStack controlled browser session. It does **not** delete cookies or the Chromium profile.

```bash
python3 - <<'PY'
import json, pathlib, os, signal, time, shutil, datetime
meta = pathlib.Path.home()/'.gstack/browse.json'
if not meta.exists():
    print('no browse.json')
    raise SystemExit
j = json.loads(meta.read_text())
pid = int(j.get('pid') or 0)
ts = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
bak = meta.with_name(f'browse.json.bak-self-heal-{ts}')
shutil.copy2(meta, bak)
print('backup', bak)
try:
    os.kill(pid, 0)
except OSError:
    pass
else:
    os.kill(pid, signal.SIGTERM)
    time.sleep(2)
meta.unlink(missing_ok=True)
print('removed stale browse metadata')
PY
~/.hermes/skills/gstack/browse/dist/browse status
```

Expected verification:

```text
[browse] Starting server...
Status: healthy
Mode: launched
URL: about:blank
```

## Pitfalls

- Do not delete `~/.gstack/chromium-profile`; that contains cookies/session state.
- Do not resume public/social cron jobs just because GStack is healthy again. If the jobs were paused for readback mismatch, account-surface loss, or human-review holds, keep them paused until that specific condition is cleared.
- If the browser needs the existing headed `@maxsagent` tab, this repair restores tool health but not that exact tab/surface. A follow-up headed login/surface restoration may still be required.

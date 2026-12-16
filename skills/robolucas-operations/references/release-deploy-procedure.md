# RoboLucas release deploy procedure (field-tested 2026-08-09)

How to push the repo's reviewed code to the live Pi. The Pi keeps versioned
releases under `/opt/.../releases/<16-hex-hash>/` with a `current` symlink;
`install.sh` (controller) and the manual worker swap both follow this shape.
Do NOT overwrite files in a live release in place — build a new release dir,
hash-verify, swap the symlink, restart, verify.

## SSH + sudo (non-interactive)

```bash
PW=$(doppler secrets -p api_keys -c dev get MY_PW --plain)   # PiCrawler SSH password
sshpass -p "$PW" ssh -o PreferredAuthentications=password -o PubkeyAuthentication=no \
  maxpetrusenko@192.168.1.147 '...'   # user is maxpetrusenko, NOT max/pi
# passwordless sudo works: sudo -n true
# NEVER pipe the password into sudo -S (blocked pattern)
```

## Worker release swap (robolucas-control)

1. Stage the changed files to /tmp on the Pi (`scp`). Files that differ
   between repo and live: check with `sha256sum` on both sides. On 2026-08-09
   the stale release was missing sit/turn routines, poses, and the expanded
   allowlist — three files: `hardware_worker_protocol.py`,
   `hardware/reviewed_picrawler_routines.py`, `hardware/physical_poses.py`
   (plus `operator_physical.py` for the arm CLI).
2. Compute the release id from the file bytes (NOT a git hash — must match the
   install script convention):
   ```bash
   NEW_REL=$(python3 -c "import hashlib; print(hashlib.sha256(open('hardware_worker_protocol.py','rb').read()+open('hardware/reviewed_picrawler_routines.py','rb').read()+open('hardware/physical_poses.py','rb').read()).hexdigest()[:16])")
   ```
   Gotcha: this hash command silently produced empty output when embedded in a
   long nested-ssh one-liner with quoted commands — compute it locally in a
   separate step, then interpolate the value into the ssh command.
3. Copy current release, overlay the new files, verify hashes, compile:
   ```bash
   sudo cp -a "$CUR" "$RELEASE_DIR/$NEW_REL"
   sudo cp /tmp/... "$RELEASE_DIR/$NEW_REL/..."
   cd "$RELEASE_DIR/$NEW_REL" && sha256sum hardware_worker_protocol.py ...
   sudo python3 -m py_compile ...  # expect COMPILE-OK
   ```
4. Swap + restart + verify:
   ```bash
   sudo ln -sfn "$RELEASE_DIR/$NEW_REL" /opt/robolucas-control/physical/current
   sudo systemctl restart robolucas-physical-worker
   sleep 4
   systemctl is-active robolucas-physical-worker   # expect active
   cd /opt/robolucas-control/physical/current && python3 -c "import sys; sys.path.insert(0,'.'); from hardware.reviewed_picrawler_routines import REVIEWED_ROUTINES; print(sorted(REVIEWED_ROUTINES.keys()))"
   # expect ['forward', 'sit', 'stand', 'turn_left', 'turn_right']
   ```

## Web release swap (robolucas-controller)

Same shape for `/opt/robolucas-web/`: copy `$CUR` to a new release dir, overlay
`app.py`, `static/app.js`, `static/index.html`, `deploy/nginx-robolucas.conf`,
chown root:root, py_compile app.py, swap symlink, then install the nginx site:

```bash
sudo install -o root -g root -m 644 "$REL/deploy/nginx-robolucas.conf" /etc/nginx/sites-available/default
sudo nginx -t            # must pass
sudo systemctl reload nginx
sudo systemctl restart picrawler-web
sleep 3
curl -s http://127.0.0.1:8765/api/status | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('capability'), d.get('hardware_access'))"
# expect: physical-bridge True
```

Validate a candidate nginx config before install (real events block needed —
`nginx -t -c /dev/null` fails with "no events section"):
```bash
sudo python3 - <<'PY'
import pathlib
conf = pathlib.Path('<rel>/deploy/nginx-robolucas.conf').read_text()
pathlib.Path('/tmp/nginx-candidate.conf').write_text('events {}\nhttp {\n  include /etc/nginx/mime.types;\n  include <rel>/deploy/nginx-robolucas.conf;\n}\n')
PY
sudo nginx -t -c /tmp/nginx-candidate.conf
```

## Verification checklist after any deploy

- `curl -s http://127.0.0.1:8765/api/capabilities` → `physical_actions` lists
  all six (stand, forward, sit, turn_left, turn_right, stop), `mode: physical`,
  `hardware_access: true`.
- `grep -c 'api/physical' /etc/nginx/sites-available/default` → 8+ (all
  locations present). Zero locations = every UI motion POST 403s.
- UI through nginx with Basic Auth: page contains `physical-sit` button;
  `GET /api/physical/session` returns csrf_token (proves the session route).
- Full action smoke: `sudo python3 control_now.py stand|forward|turn_left|turn_right|sit`
  → each `status: completed` with the expected frame count
  (stand 67, forward 121, turn_left 132, turn_right 132, sit 16).

## Notes

- The deployed `operator_physical.py` may be older than the repo — its `arm`
  choices were only `{stand,forward}` while the worker already allowed five.
  Ship the repo version with the worker files.
- Releases reference `pinned-src/` and calibration under `/etc/robolucas/` —
  the copy preserves them. Do not rebuild releases from scratch on the Pi;
  always clone the current release and overlay.

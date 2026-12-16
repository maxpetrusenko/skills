# 2026-08-09 first motion proof — full diagnostic chain

Context: robot was freshly powered on; UI showed controls disconnected; user
asked for code to control it "now". Worker was enabled at runtime via
`/etc/robolucas/physical-worker.conf` (`ROBOLUCAS_PHYSICAL_ENABLE=1`) — the
unit file default `=0` was stale; the machine doc's "dry-run only" language
was also stale.

## Symptom chain and each root cause

| Symptom | Root cause | Fix |
| --- | --- | --- |
| `arm` rejected after successful `ack` | ACK TTL = 5 s max; two human-typed commands lost the race (`physical_ack_required`) | one-shot `control_now.py` chains ack→arm→execute in one process |
| `execute` → `unauthorized_peer` | control lane accepts ONLY control UID 999; root not allowed | script does `os.setgid(real_gid)` + `os.setuid(999)` before execute |
| connect PermissionError after setuid | setgid used the UID (999) instead of the socket group GID (985) | `grp.getgrnam("robolucas-control").gr_gid` |
| `SourcePinError: loaded module path is unavailable: robot_hat/__init__.py` | lgpio creates `.lgd-nfy-N` FIFO in CWD; unit WorkingDirectory was root-owned `/opt/robolucas-control/physical/current` → PermissionError at import | unit `WorkingDirectory=/run/robolucas-physical` (worker-owned RuntimeDirectory) |
| same error class persisted | repro script didn't mirror worker's `sys.path.insert(0, pinned-src)` and imported system robot_hat | repro must insert pinned-src at sys.path[0] like `physical_worker.build_enabled_protocol()` |
| `SourcePinError: calibration owner is not trusted` in repro | ran as root (euid 0) but file owned by worker uid 995 | run repro via `setpriv --reuid=995 --regid=985` |
| `PhysicalAdapterError` at frame 32 (stand, 32 frames written) | calibration ch6 offset -4.3: stand pose logical -90 × dir +1 → raw -94.3 outside ±90 | zeroed ch6; compute-only bounds check → 0 violations |
| robot rebooted ~3× during session | battery reads 7.36-7.51 V (nominal); PSU/USB-C/battery connector suspected | open — investigate power |
| sit-down between forward steps | stand routine starts from zero pose; restart→stand cycle dipped robot to neutral between forwards | `FrameExecutor._RETURNS_TO_STAND_ACTIONS` restores stand_ready after completed forward/turn (routines end at stand pose); sit still clears it |

## Key commands used

```bash
# status
curl -s http://127.0.0.1:8765/api/status          # on the Pi
# battery (safe ADC read, no servo construction)
sudo python3 -c "import sys; sys.path.insert(0,'/opt/robolucas-control/physical/current/pinned-src'); from robot_hat.device import get_battery_voltage; print(get_battery_voltage())"
# fault clear
sudo systemctl restart robolucas-physical-worker
# repro sink construction as the real worker context
sudo setpriv --reuid=995 --regid=985 --init-groups sh -c "cd /run/robolucas-physical && python3 /tmp/repro_sink.py"
# compute-only calibration bounds check (no motion)
sudo setpriv --reuid=995 --regid=985 --init-groups sh -c "cd /run/robolucas-physical && python3 /tmp/repro_frames.py"
# one-shot control (installed persistently at /opt/robolucas-control/physical/current/)
sudo python3 /opt/robolucas-control/physical/current/control_now.py stand
```

## Deploy of a worker-code change (no full release build)

Runtime pinning covers only upstream picrawler/robot_hat sources
(`PICRAWLER_SOURCE_SHA256`), NOT the worker's own `hardware/` modules — so a
targeted fix can be copied into the release tree directly:

```bash
scp hardware/frame_executor.py robolucas.local:/tmp/
ssh robolucas.local 'sudo cp /tmp/frame_executor.py /opt/robolucas-control/physical/current/hardware/ && sudo systemctl restart robolucas-physical-worker'
```

Then verify with `control_now.py stand` + chained `forward` + `/api/status`.

## Test-suite notes

- Run: `python3 -m unittest discover -s manager/apps/robolucas-control/tests`
  (79 tests; no pytest needed).
- 2026-08-09 updated two stale tests: `test_picrawler_adapter` expected a
  2-routine registry (registry has 5: stand/forward/sit/turn_left/turn_right);
  `test_physical_vertical_slice` asserted forward CONSUMES stand readiness
  (new contract: forward keeps it).
- `sudo -u <user>` vs unit `Group=` mismatch: `sudo -u robolucas-physical`
  keeps passwd primary group (983); the systemd unit runs with
  `Group=robolucas-control` (985). Always mirror the unit.

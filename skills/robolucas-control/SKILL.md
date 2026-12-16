---
name: robolucas-control
description: Use when controlling/troubleshooting RoboLucas PiCrawler.
version: 1.0.0
author: hermes-curator
license: private
metadata:
  hermes:
    tags: [robotics, raspberry-pi, picrawler, robot-control, hardware]
    related_skills: [apple-local-automation]
---

# RoboLucas PiCrawler operations

Operate, troubleshoot, and deploy the RoboLucas PiCrawler robot (Raspberry Pi 5
+ Robot HAT V4, 12 servos). Canonical record:
`manager/brain/shared/machines/robolucas.md` (GBrain). Code:
`manager/apps/robolucas-control/` (worker/protocol) and
`manager/apps/robolucas-controller/` (web UI + status backend).

## When to Use

Use this skill for ANY RoboLucas work: checking status or battery, moving the
robot (stand/forward/turns), diagnosing worker faults, calibrating servos,
reproducing `SourcePinError`/`PhysicalAdapterError`, deploying worker-code
changes, or answering "can I control the robot / why are controls not
connected". Also the reference pattern when debugging any systemd service that
runs a Python hardware worker with restricted devices/groups.

## Access

- SSH: `ssh robolucas.local` (user `maxpetrusenko`, default key, passwordless
  sudo). mDNS flakes — if `robolucas.local` won't resolve, ping-sweep
  `192.168.1.14x` (last seen `192.168.1.147`, DHCP so recheck) or re-ping.
- UI: `http://robolucas.local/` (HTTP Basic Auth, saved RoboLucas password) —
  tabs: Hermes, Direct Control, Commands, System. Status backend on loopback
  `127.0.0.1:8765` (`/api/status`).
- Services: `robolucas-physical-worker` (motion), `robolucas-camera`,
  `picrawler-web` (controller/UI), `nginx`, `bluetooth`.

## Control (proven path)

One-shot client installed at `/opt/robolucas-control/physical/current/control_now.py`
(repo copy: `manager/apps/robolucas-control/control_now.py`). Run as root on the Pi:

```bash
sudo python3 /opt/robolucas-control/physical/current/control_now.py stand
sudo python3 /opt/robolucas-control/physical/current/control_now.py forward
sudo python3 /opt/robolucas-control/physical/current/control_now.py turn_left|turn_right|sit
```

The script chains ack -> arm -> execute in ONE process because the ACK/ARM
TTL windows are 5 s and a human typing two commands loses the race
(`physical_ack_required`). It drops to control UID 999 for execute because
root is NOT allowed on the control lane (`unauthorized_peer`) — and setgid
must use the real group GID (`grp.getgrnam("robolucas-control")`), not the
numeric UID.

Motion rules (reviewed contract):
- `stand` first per worker lifetime. forward/turn/sit reject until completed
  stand (`stand_required`).
- forward = exactly one step, speed 5, fixed.
- Chained forward works WITHOUT restart since 2026-08-09: reviewed
  forward/turn routines end at the stand pose, so
  `FrameExecutor._RETURNS_TO_STAND_ACTIONS` restores `stand_ready` after
  completion. One stand, then N one-step forwards, no sit-dip between.
- `sit` leaves the stand pose and clears readiness — after sit, restart the
  worker before more motion.
- Any non-completed job latches a permanent in-memory fault; clear with
  `sudo systemctl restart robolucas-physical-worker`.

## Protocol / worker gotchas (all hit in production 2026-08-09)

1. lgpio creates its notification FIFO `.lgd-nfy-N` in the CWD at import. The
   unit `WorkingDirectory` MUST be `/run/robolucas-physical` (worker-owned
   runtime dir); a root-owned CWD makes `import robot_hat` fail with
   PermissionError, which the adapter wraps as SourcePinError
   (`loaded module path is unavailable: robot_hat/__init__.py`).
2. `/etc/robolucas` must be traversable by the worker's group
   (`0750 root:robolucas-control`); the worker user is `robolucas-physical`
   (uid 995) with unit `Group=robolucas-control` (gid 985). Calibration file
   must be owned by the WORKER user, mode 0400/0600.
3. Capabilities are single-use, action-bound, short-TTL. Execute requires the
   control UID (999); arm/ack require root. status/stop allow root or control.
4. When reproducing worker behavior, mirror the unit exactly with setpriv:
   `sudo setpriv --reuid=995 --regid=985 --init-groups ...` — plain
   `sudo -u robolucas-physical` keeps the passwd primary group and will
   falsely fail directory/socket permission checks.

## Calibration

- File: `/etc/robolucas/picrawler.config` (worker-owned 0400; 12 offsets in
  [-20,20], key `picrawler_servo_offset_list` exactly once). Backup exists at
  `picrawler.config.bak`.
- ch6 offset was zeroed 2026-08-09: the old -4.3 made the reviewed stand pose
  (logical -90, direction +1) require raw -94.3 -> `PhysicalAdapterError`
  fault at frame 32.
- Validate BEFORE motion with the compute-only bounds check (no servo writes):
  `manager/apps/robolucas-control/repro_frames.py` on the Pi
  (run as worker user, cwd `/run/robolucas-physical`). Output
  `total out-of-bounds: 0` across all routines required.
- Proper recalibration: SunFounder `examples/0_calibration.py` (interactive,
  keyboard, Max must watch the legs). Not yet done — recommended before long
  walks.

## Status contract

`GET /api/status` (loopback 8765 or via nginx):
- `physical_state`: disconnected (sink not built) / disarmed / armed / busy /
  faulted. `hardware_connected` true after first successful sink construction.
- `physical_ack.present` = power-cutoff attestation, TTL 5 s max.
- Healthy end-state after stand/forward: `physical_state=disarmed`,
  `hardware_connected=true`, ACK present, battery 7.3-7.5 V (~50%+ on 2S LiPo).

## Open items / known risks

- Intermittent robot reboots (~3 in one session; battery voltage nominal).
  Suspect PSU/USB-C/battery connector — investigate before long runs.
- Dance is locked (policy). Measured physical stop latency and independent
  power-cutoff proof still pending.
- Controller UI Direct Control works via capability files, but the one-shot
  script is the reliable path (no 5 s human race).

## Verification

```bash
cd manager/apps/robolucas-control && python3 -m unittest discover -s tests
# 79/79 pass incl. chained-forward regression (2026-08-09)
```

See `references/2026-08-09-first-motion-incident.md` for the full diagnostic
chain, exact commands, and deploy steps.

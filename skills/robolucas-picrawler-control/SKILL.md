---
name: robolucas-picrawler-control
description: Use when driving the SunFounder PiCrawler Hermes-robot.
version: 1.0.0
author: Hermes
license: MIT
metadata:
  hermes:
    tags: [robotics, hermes-robot, picrawler, sunfounder, gpio, i2c, af-unix]
    related_skills: []
---

# RoboLucas PiCrawler control

## When to use

Trigger this skill when the task is any of:

- Driving, walking, or recovering the SunFounder PiCrawler on `robolucas.local`
  (12 servos, Robot HAT V4, Pi 5, ultrasonic, camera, mic).
- Changing the physical worker, controller, lan web UI, deploy scripts,
  unit files, or nginx config under `apps/robolucas-*`.
- Debugging a `SourcePinError`, `PhysicalAdapterError`, `physical_ack_required`,
  `operator_arm_required`, `physical_bridge_disabled`, or 403 from
  `/api/physical/*`.
- Reading, calibrating, or moving the `picrawler.config` file.
- Updating the `control_now.py` one-shot CLI, or the unit drop-in
  `zzz-physical-bridge-enable.conf`.

Do NOT use this skill for: vacuum-robot code (Roborock, different stack), or
one-line edits to controller UI strings that don't touch the protocol, the
unit, or the calibration.

## Snapshot

Hermes owns a real SunFounder PiCrawler on a Raspberry Pi 5 (hostname
`robolucas`, `robolucas.local`). The robot has a hard-reviewed physical control
stack (worker + controller + web UI) plus a one-shot CLI that bypasses the GUI.

Most of the live code lives under `/Users/maxpetrusenko/Desktop/Projects/manager/apps/robolucas-*`
and is **gitignored** (the `apps/` directory is private ops). The brain record
at `manager/brain/shared/machines/robolucas.md` is the durable manifest of
state, calibration, and decisions. The physical worker is enabled in
production (as of 2026-08-09) and physically moves with a real chain.

## First move — read the canonical state, don't reload from scratch

Before doing anything to this robot:

1. Read `manager/brain/shared/machines/robolucas.md` for the live state contract
   (services, sockets, calibration, recent fixes).
2. SSH `robolucas.local` and check:
   - `systemctl is-active robolucas-physical-worker robolucas-camera picrawler-web nginx`
   - `curl -s http://127.0.0.1:8765/api/status` — physical state, ACK, arm
   - `curl -s http://127.0.0.1:8765/api/physical/status` — controller view
   - `ls -la /run/robolucas-physical/` — sockets + capability file
3. Read `apps/robolucas-control/README.md` for the live-operations section
   (the lgpio CWD gotcha, calibration, and `control_now.py` usage).

The unit files, installer scripts, and nginx config are in
`apps/robolucas-control/deploy/` and `apps/robolucas-controller/deploy/`. The
live versions live on the Pi at `/etc/systemd/system/` and `/etc/nginx/`.

## Three layers — what each does and what can break

| Layer | Runs as | Talks to | Lives in |
|---|---|---|---|
| Physical worker | `robolucas-physical` (uid 995) | I2C/GPIO, robot_hat, picrawler | `/opt/robolucas-control/physical/current/` |
| Controller (web UI) | `robolucas-control` (uid 999) | worker via Unix socket + nginx | `/opt/robolucas-web/current/` |
| One-shot CLI | root (drops to uid 999 for execute) | worker ARM + control sockets | `control_now.py` installed at `/opt/robolucas-control/physical/current/control_now.py` |

The worker exposes two AF_UNIX sockets: `/run/robolucas-physical/physical-arm.sock`
(mode 0600, **root-only ARM**) and `/run/robolucas-physical/control.sock`
(mode 0660, group `robolucas-control` for the control UID). The `/etc/robolucas/`
tree must be traversable by the worker group (`0750 root:robolucas-control`).

## Protocol quick-reference (executor + worker protocol)

Reviewed actions: `stand`, `forward`, `sit`, `turn_left`, `turn_right`. Speed
fixed at 5; `forward` is exactly one step. Every request needs:

- A fresh **physical ACK** (5 s TTL, server-held) — `supported_chassis` and
  `independent_power_cutoff` literals come from the operator.
- A fresh **ARM token** (5 s TTL, single-use, action-bound) — root-only.
- A live **physical_ack** on the worker, otherwise `physical_ack_required`.

Forward/turn routines **start and end at the stand pose**, so
`FrameExecutor._RETURNS_TO_STAND_ACTIONS` restores `stand_ready` after a
completed forward/turn. Chained one-step forwards need no restart-and-stand
cycle. `sit` still clears readiness.

Root **cannot** execute on the control lane — only the configured control UID
(999) can. Scripts must drop privileges (`os.setgid` then `os.setuid`) before
the execute step. Root can `arm` and `ack` on the ARM lane.

After a fault, the worker latches it in memory. `sudo systemctl restart
robolucas-physical-worker` clears the latch.

## The five live fixes that unblocked the worker (still applies 2026-08-09)

If you hit a `SourcePinError` or `physical_bridge_disabled`, walk this list:

1. **`/etc/robolucas` is `0750 root:robolucas-control`** — worker must be able
   to traverse it to read the calibration file. `chgrp robolucas-control /etc/robolucas`.
2. **Unit `WorkingDirectory=/run/robolucas-physical`** — `lgpio` creates
   `.lgd-nfy-N` notification FIFOs in the CWD. A root-owned CWD makes the worker
   fail `import robot_hat` with PermissionError, which the worker wraps as
   `SourcePinError("loaded module path is unavailable: robot_hat/__init__.py")`.
3. **Calibration `/etc/robolucas/picrawler.config`** — worker-owned 0400,
   12 channel offsets in `[-20, 20]`. The stand pose drives every channel to its
   bound; bad offsets trigger `PhysicalAdapterError` at the first frame that
   pushes raw outside `[-90, 90]`. Channel 6 offset was zeroed (`-4.3 → 0.0`)
   because the stand pose required raw `-94.3`. Backup: `picrawler.config.bak`.
   Proper fix: SunFounder `examples/0_calibration.py` (interactive, Max present).
4. **Robot HAT power cutoff** — `ROBOLUCAS_INDEPENDENT_POWER_CUTOFF=robot-hat-battery-cutoff`.
   Must be physically reachable during enabled work.
5. **Controller 403** — `/etc/nginx/robolucas-physical-proxy-token.d/token.conf`
   exists but is never included. The repo's `nginx-robolucas.conf` needs
   `include /etc/nginx/robolucas-physical-proxy-token.d/*.conf;` at the top of
   the `server { }` block. Without it, `$robolucas_proxy_token` is empty and
   the backend's `hmac.compare_digest("","real_token")` 403s every physical POST.

## Controller (web UI) on http://robolucas.local/

- The BigAuth user is `maxpetrusenko` (Basic Auth). `app.js` polls
  `/api/physical/status` and `/api/physical/session` for CSRF.
- The controller unit `picrawler-web.service` runs the UI:
  - **Default (status-only)** unit: `DynamicUser=true`, `Environment=ROBOLUCAS_PHYSICAL_BRIDGE_ENABLE=0`,
    `InaccessiblePaths=/run/robolucas-physical`. Direct Control buttons are
    permanently disabled.
  - **Physical-bridge** unit: drop-in
    `apps/robolucas-controller/deploy/zzz-physical-bridge-enable.conf` overrides
    to `User=robolucas-control`, `DynamicUser=false`, `BRIDGE_ENABLE=1`,
    `InaccessiblePaths=` (empty). Installed at
    `/etc/systemd/system/picrawler-web.service.d/zzz-physical-bridge-enable.conf`.
- The controller still CANNOT mint ARM tokens (root-only ARM socket). The UI's
  Stand button hits `operator_arm_required` until the operator
  (`control_now.py`) pre-arms and the operator_click happens within the 5s TTL.
- The `/api/physical/status` snapshot is the single source of truth — the UI
  shows "SERVICE DISCONNECTED" only when the controller can't reach the worker
  socket. After the 403 fix above, that disappears.

## One-shot CLI (`control_now.py`)

The reviewed protocols all chain 3 steps (ack → arm → execute) with 5 s TTLs.
A human typing can't beat the window. `control_now.py` runs all three in one
process:

```bash
scp apps/robolucas-control/control_now.py robolucas.local:/tmp/
ssh robolucas.local  # then run with sudo:
sudo python3 /opt/robolucas-control/physical/current/control_now.py stand
sudo python3 /opt/robolucas-control/physical/current/control_now.py forward
sudo python3 /opt/robolucas-control/physical/current/control_now.py turn_left
sudo python3 /opt/robolucas-control/physical/current/control_now.py turn_right
sudo python3 /opt/robolucas-control/physical/current/control_now.py sit
```

- Root runs ack+arm on the ARM socket.
- The script drops to uid 999 (`robolucas-control`) for the execute step.
- One stand, then as many one-step forwards as you want — no restart needed.
- Avoid `sit` — it leaves the stand pose and requires a restart to recover.

## Battery / power gotcha

The Pi rebooted ~3 times during the 2026-08-09 session. Battery reads nominal
(7.36–7.51 V) — the brownout is at the power supply / USB-C / HAT level, not
the battery cells. Worth checking after long sessions.

## Pointers

- `scripts/diag-arm-rejection.py` — repro the `SourcePinError` / `lgpio` CWD
  failure as the worker user. Surfaces the real exception instead of the
  worker's class-name-only logger output. Also performs an offline bounds
  check across every reviewed routine + calibration offset.
- `templates/robolucas-nginx-include.conf` — the `server { include ...; }`
  block that wires `$robolucas_proxy_token` from
  `/etc/nginx/robolucas-physical-proxy-token.d/token.conf`. Without it,
  every `/api/physical/*` POST returns 403 from the controller.

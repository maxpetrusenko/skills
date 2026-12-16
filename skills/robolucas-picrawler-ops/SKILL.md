---
name: robolucas-picrawler-ops
description: RoboLucas PiCrawler - stand, arm, forward, battery, faults.
version: 1.0.0
author: hermes-curator
license: MIT
metadata:
  hermes:
    tags: [robolucas, picrawler, robot, raspberry-pi, robot-hat, iot]
    related_skills: [home-assistant-rest-control, multi-host-hermes-orchestration]
---

# RoboLucas PiCrawler Ops

## When to Use

- Max asks to control, arm, stand, walk, or test the RoboLucas/PiCrawler robot
  (robolucas.local), or reports its controls "not connected".
- Diagnosing the physical worker: `SourcePinError`, `PhysicalAdapterError`,
  `unauthorized_peer`, `physical_ack_required`, latched `faulted` state.
- Any calibration change or first motion attempt on the PiCrawler.

RoboLucas is Max's SunFounder PiCrawler (Raspberry Pi 5, Robot HAT V4, 12 servos) at `robolucas.local` (DHCP — recheck; old IP 192.168.1.147). Canonical machine record: `manager/brain/shared/machines/robolucas.md` — it goes STALE; always verify live state before control. Source lives in `manager/apps/robolucas-control/` (control core + adapter) and `manager/apps/robolucas-controller/` (web UI + physical bridge).

## Control architecture (deployed 2026-08, verified live)

- `robolucas-physical-worker.service` is the ONLY path to servo motion. It runs as user `robolucas-physical` (uid 995, primary group robolucas-control gid 985), enabled via `ROBOLUCAS_PHYSICAL_ENABLE=1` in `/etc/robolucas/physical-worker.conf` — the unit file itself says `=0`. Check `/proc/<pid>/environ`, not the unit, for the real value.
- Two Unix sockets in `/run/robolucas-physical/`:
  - `physical-arm.sock` (0660 group robolucas-control in the ARM-lane widening release; was 0600 root-only): ops `ack`, `arm`. The widened release also admits `robolucas-control` (uid 999) peers for `arm`, not just root.
  - `control.sock` (0660, group robolucas-control): ops `status`, `execute`, `stop` — execute/status require peer uid = `ROBOLUCAS_CONTROL_UID` (999). **Root is NOT allowed to execute** (only `stop`).
- Per-action flow: `ack` (physical attestation: supported chassis + independent power cutoff reachable) → `arm <action>` (single-use capability, TTL ≤5000 ms) → `execute` (consumes capability; fixed speed 5; forward = exactly 1 step). Capabilities are single-use, action-bound, and consumed before hardware writes.
- ACK and ARM TTLs are 5 s. Never advise two separately typed commands — chain ack→arm→execute in ONE process (see `scripts/control_now.py`).
- Sequencing: `stand` must complete first (forward/sit/turn reject without stand readiness). Turns keep stand readiness and can be chained. `sit` leaves the stand pose → stand again before the next motion. Forward chaining changed with the 2026-08-09 full-control release: the NEW worker (release `387a52289135b62d`) keeps `stand_ready: True` across consecutive `forward` calls (4 chained forwards verified live); the OLD release reset stand readiness after each forward and needed a worker restart between steps. If you see `stand_required` after a completed forward, you're on the old release.
- Faults: any non-completed job latches `faulted` in memory; only `systemctl restart robolucas-physical-worker` clears it.
- Controller UI: `http://robolucas.local/` (Basic Auth, saved RoboLucas password), Direct Control tab. The UI consumes operator-issued capabilities via `capability.json`; arming still happens as root (script or operator_physical.py).

## Control now (on the Pi, root)

```bash
# SSH access (verified 2026-08-09): password is in Doppler api_keys/dev: MY_PW.
sshpass -p "$(doppler secrets -p api_keys -c dev get MY_PW --plain)" \
  ssh -o PreferredAuthentications=password -o PubkeyAuthentication=no maxpetrusenko@192.168.1.147
sudo /usr/bin/python3 /opt/robolucas-control/physical/current/control_now.py stand
sudo /usr/bin/python3 /opt/robolucas-control/physical/current/control_now.py turn_left
sudo /usr/bin/python3 /opt/robolucas-control/physical/current/control_now.py forward   # 1 step; new release chains, old needs restart
```

Status without motion: `curl -s http://127.0.0.1:8765/api/status` on the Pi — watch `physical_state` (disconnected/disarmed/armed/busy/faulted), `physical_ack.present`, `hardware_connected`.

Battery (safe ADC read, no servo motion): `python3 -c "import sys; sys.path.insert(0,'/opt/robolucas-control/physical/current/pinned-src'); from robot_hat.device import get_battery_voltage; print(get_battery_voltage())"` — 2S LiPo: ~8.4 V full, ~7.4 V nominal, below ~6.8 V = low.

## Pitfalls (all hit live 2026-08-09)

1. **ACK/ARM TTL race** — ack→arm must land within 5 s. Two human-typed commands always lose; use the chained script.
2. **`unauthorized_peer` on execute** — root passes `arm` but FAILS `execute`; control lane accepts only uid 999. When dropping privileges, `setgid` to the REAL group GID via `grp.getgrnam("robolucas-control").gr_gid` (985), NOT the UID — then `setuid(999)`. Socket is group-writable for gid 985.
3. **lgpio `.lgd-nfy-3` FIFO** — `import lgpio` creates its notification FIFO in the process CWD; if the unit's `WorkingDirectory` is root-owned, the worker import fails (PermissionError) which the adapter wraps as `SourcePinError: loaded module path is unavailable: robot_hat/__init__.py`. Fix: `WorkingDirectory=/run/robolucas-physical` (RuntimeDirectory, worker-owned).
4. **Calibration reachability** — `/etc/robolucas/` was `0750 root:root`, so the worker couldn't even traverse to its own 0400 calibration file. Fix: `chgrp robolucas-control /etc/robolucas`.
5. **Calibration vs reviewed poses** — sink computes raw = `direction * (logical + offset)` and rejects anything outside ±90°. One bad offset faults at runtime (`PhysicalAdapterError`, frames_written > 0, then faulted). ALWAYS run the compute-only bounds check (`scripts/repro_frames.py`) after any calibration change. Live case: ch6 offset −4.3 made stand frame 32 raw −91.4°; zeroed to 0.0 (backup at `/etc/robolucas/picrawler.config.bak`). Proper calibration = SunFounder interactive tool `/home/maxpetrusenko/picrawler/examples/0_calibration.py` (physical, Max at the keyboard).
6. **Sink construction resets the HAT** — first execute constructs `Picrawler()`, which resets the HAT MCU and sweeps servos ~1.8 s. Expected brief motion before the routine starts; not a failure.
7. **Worker env vs unit file** — enable flag lives in the EnvironmentFile; the unit says `=0`. Always read `/proc/<pid>/environ`.
8. **Reboots / Pi unreachable** — the Pi dropped off network repeatedly (mDNS flaky + possible power/battery sag under servo load). Re-resolve before every SSH; if it keeps dying, suspect PSU/USB-C supply, not the worker. **Battery-drained Pi looks like "off":** `arp -a` shows `(incomplete)` for the IP and `robolucas.local` won't resolve (mDNS dead). That's not a worker fault and no SSH/status check will work — charge/power the Pi first. Distinguish from flaky-mDNS-only: if `ping 192.168.1.147` works but `.local` doesn't resolve, the Pi is up and it's mDNS; if the raw IP ping also fails AND ARP is incomplete, the Pi is powered off.
   - **"Connected to power" ≠ Pi boots immediately (verified 2026-08-09).** The Robot HAT's independent power cutoff (`robot-hat-battery-cutoff`, the same condition the ACK attests) can hold the Pi OFF while the battery recharges — Max plugged in power and the Pi stayed dark >10 min (no ping, no mDNS, no RPi MAC in ARP at all). Don't loop forever: after ~2-3 min of full LAN probes failing, ask Max to check the physical state instead of re-pinging.
   - Physical checklist for a dark Pi: (a) red power LED on the board — solid = powered; (b) green activity LED — blinking = booting, dark 2+ min with power = Pi not getting juice; (c) Robot HAT / PiCrawler main power switch must be ON — USB-C alone may only charge the battery, not switch the Pi on.
   - While waiting, run a background ping watcher with `notify_on_complete=true` (`for i in $(seq 1 60); do ping -c1 -t2 <ip> && exit 0; sleep 10; done; exit 1`) so the deploy fires the instant it answers — do NOT block the turn on the loop.
9. **Gait: "no pressure on one leg" (Max-reported, 2026-08-09)** — DO NOT trust a quick read of `FORWARD_KEY_POSES` or a delegated subagent's "frozen leg" claim; verify with a per-channel sweep first. A subagent claimed front-right was frozen across all 7 poses; direct analysis showed ALL 12 channels move (ch3-5 deltas 40-63°). The gait is one-leg-at-a-time (not tripod), and the real 2026-08-09 finding was a **calibration outlier: ch8 = −11.43°** (back-left lower leg per PIN_LIST [9,10,11,3,4,5,0,1,2,6,7,8], ch6-8 = leg 3 = back-left) vs −4.3/−6.97/−4.02 on the other three lower-leg channels. Nudged to −5.0° and the robot walked 2 clean steps (backup: `picrawler.config.pre-gait-fix.<ts>`). Diagnosis order: (a) run the per-channel max-delta/range sweep (`python3 -c` over `FORWARD_KEY_POSES` printing `ch: delta range vals` per channel) — a genuinely frozen channel shows delta ≈ 0; (b) check `/etc/robolucas/picrawler.config` per-channel offsets — one leg with an outlier (2-3x its siblings) = foot not reaching ground, pitfall 5 above; (c) mechanical check (stripped servo / loose linkage). Fixes: calibration offset correction (SunFounder `0_calibration.py`, Max at keyboard), pose data correction (raise/lower the hanging leg's lower-joint angles), or tripod-gait routine rework — a reviewed-routine change: run `scripts/repro_frames.py` bounds check before deploy.
10. **ARM-lane widening (Slice 5.0, code landed 2026-08-09, deploy pending Pi)** — to let the web UI (controller, uid 999) arm without root: (a) in `hardware_worker_protocol.py`, `_dispatch_arm` must accept `is_root(peer) or is_control(peer)` — root alone is too narrow; (b) the ARM socket chmod changes from `0o600 if lane == ARM_LANE else 0o660` to a flat `0o660` plus a best-effort `os.chown(path, -1, control_gid)` helper. The chown is belt-and-suspenders: the worker unit's `Group=robolucas-control` already makes 0660 sufficient (socket group = process group). The chown silently no-ops when the binder isn't root (only root may chown) — that's fine, don't treat it as failure. Tests: 79/79 after updating the socket-mode assertion (ARM now 0o660) AND switching the "unauthorized peer on ARM" case from the control peer (now allowed) to a genuinely unknown uid (9999). Verify the deploy with `ls -la /run/robolucas-physical/physical-arm.sock` → `0660 robolucas-physical robolucas-control`.

## Reproduce as the worker user

`sudo -u` does NOT apply the systemd `Group=` override (keeps passwd primary group); use setpriv with the real group:

```bash
sudo setpriv --reuid=995 --regid=985 --init-groups sh -c 'cd /run/robolucas-physical && python3 /tmp/repro_sink.py'
```

## Files

- `scripts/control_now.py` — one-shot ack→arm→execute (run as root on the Pi; install to `/opt/robolucas-control/physical/current/` so it survives reboots — /tmp does not)
- `scripts/repro_sink.py` — construct the physical sink as the worker user; surfaces the real pinning error message (worker logs only the exception class name)
- `scripts/repro_frames.py` — compute-only calibration-vs-routine bounds check (safe, no motion)
- `references/2026-08-09-first-motion-debug.md` — exact error chain from the first successful stand
- `references/2026-08-09-full-control-voice-lane.md` — full-control release deploy (worker 387a52289135b62d, web 7a39ab312c42e59a), nginx-403 root cause, per-channel gait sweep command, voice-lane recon (Deepgram/Cartesia reuse, camera pan/tilt gap)
- `references/2026-08-09-arm-lane-widening.md` — Slice 5.0 ARM-lane widening for UI arming: `_dispatch_arm` control-peer admission, ARM socket 0660 + group chown helper, the two test updates, deploy commands, and the battery-offline detection detail

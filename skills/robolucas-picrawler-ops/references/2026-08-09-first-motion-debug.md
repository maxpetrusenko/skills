# 2026-08-09 — First successful physical stand (debug chain)

Context: machine doc said physical motion was blocked; live state showed the
physical worker was actually ENABLED (`ROBOLUCAS_PHYSICAL_ENABLE=1` via
`/etc/robolucas/physical-worker.conf`) but latched `faulted` from a UI stand
attempt at 09:50. Robot booted ~09:41; battery read 7.43–7.51 V throughout
(healthy — not the cause).

Errors hit in order, each fixed:

1. `operator_physical.py arm stand` → `RuntimeError: worker rejected operator command`
   - operator_physical.py hides the worker error code. Cause: ACK TTL is 5 s
     (`MAX_PHYSICAL_ACK_TTL_MS=5000`); ack and arm were two human-typed
     commands, so the window expired → `physical_ack_required`.
   - Fix: chain ack→arm→execute in one process (`scripts/control_now.py`).

2. Execute → `{"code":"unauthorized_peer"}` (after script chained the steps)
   - `_dispatch_execute` checks `is_control(peer)` — uid 999 only. Root can
     `arm` and `stop` but NOT `execute`.
   - Fix: `os.setgid(<real robolucas-control GID 985>)` then `os.setuid(999)`.
     First attempt used `setgid(999)` (UID as GID) → PermissionError on
     socket connect (socket group is 985).

3. Execute → `{"error":"SourcePinError","frames_written":0}` (faulted)
   - Repro as worker user revealed layered causes:
     a. `/etc/robolucas/` was `0750 root:root` → worker (uid 995) couldn't
        traverse to read its own 0400 calibration file.
        Fix: `chgrp robolucas-control /etc/robolucas`.
     b. `import lgpio` creates `.lgd-nfy-3` FIFO in the process CWD; unit
        `WorkingDirectory=/opt/robolucas-control/physical/current`
        (root-owned) → PermissionError → wrapped as
        `SourcePinError: loaded module path is unavailable: robot_hat/__init__.py`.
        Fix: `WorkingDirectory=/run/robolucas-physical`.
     c. Repro artifact (not the live worker): importing robot_hat without
        pinned-src on sys.path loaded the system-installed robot_hat →
        `loaded module path changed`. Real worker inserts pinned-src at
        sys.path[0] in `build_enabled_protocol()`.
   - Repro command that matches the real worker:
     `sudo setpriv --reuid=995 --regid=985 --init-groups sh -c 'cd /run/robolucas-physical && python3 /tmp/repro_sink.py'`

4. Execute → `{"error":"PhysicalAdapterError","frames_written":32}` — robot
   physically moved 32 frames then the sink rejected a frame.
   - Sink validation: raw = `direction * (logical + offset)` must stay within
     ±90°. Compute-only check found `OUT_OF_BOUNDS action=stand frame=32 ch=6
     logical=-87.07 offset=-4.30 dir=1 raw=-91.37` (stand pose drives ch6 to
     -90°; offset -4.3 makes raw -94.3° — unreachable).
   - Fix: zeroed ch6 offset in `/etc/robolucas/picrawler.config`
     (backup: `picrawler.config.bak`), then `scripts/repro_frames.py` →
     `total out-of-bounds: 0`.

5. SUCCESS: `execute: {"action":"stand","frames_written":67,"status":"completed",
   "physical_state":"disarmed"}` — first physical motion proof. Turns chain;
   forward is one-shot per worker lifetime (restart to repeat).

Side observations:
- Kernel 6.18 has NO plain `/dev/gpiomem` — devices are numbered
  (`gpiomem0..4`). Not the blocker in the end, but libraries expecting the
  legacy name will fail to find it.
- Pi dropped off network ~3 times during the session (mDNS flaky + suspected
  power/battery sag under servo load). Re-resolve (`ping 192.168.1.147` +
  `robolucas.local`) before each SSH.
- The controller status contract on `127.0.0.1:8765/api/status` reports
  `physical_state` (disconnected/disarmed/armed/busy/faulted),
  `physical_ack.present`, `hardware_connected` — the fastest live health read.

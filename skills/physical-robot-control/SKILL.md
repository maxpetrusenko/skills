---
name: physical-robot-control
description: "Robot ARM/ACK/UID lanes. Catches 5s TTL race."
version: 1
author: Hermes
license: MIT
metadata:
  hermes:
    tags: [robot, robot-hat, picrawler, arm, ack, capability, unix-socket]
    related_skills: []
---

# Physical robot control via reviewed worker protocol

This skill captures what worked (and what bit) when driving a SunFounder
PiCrawler through a three-lane Unix-socket worker (ARM_LANE / CONTROL_LANE
/ capability file) running under a dedicated user account. The pattern is
generic — the same shape applies to any robot/steward agent whose physical
contract has:

- A short-lived ACK (operator evidence: power cutoff reachable, supported chassis)
- An ARM step that mints a one-shot capability tied to a specific action
- An EXECUTE step that consumes the capability
- A separate UID/peer check on each lane (ARM: root, optionally widened to a
  trusted control UID; execute: control UID only)
- An in-memory latch that blocks new commands after any ambiguous result

## When to Use

Load this skill when any of these triggers fires:

- Max asks to control a robot ("move forward", "stand up", "turn left")
- A locally-deployed worker with ARM/ACK/UID lanes talks to a hardware device
- A reviewing pattern requires ACK before ARM, ARM before execute
- After a fault: "the worker won't accept commands anymore"
- Building a one-shot arm/execute script for a SunFounder-style robot
- Probing calibration-vs-pose compatibility before the first live motion

## Pitfalls (the real ones)

### 1. The 5s ACK TTL kills human-typed command chains

The reviewed protocol accepts an operator ACK with a small TTL (typically
5s). Arming the next action must happen inside that window. Two
human-typed commands. **Always issue ACK + ARM + EXECUTE from one
process.** Even with a short script, the gap between `read` and `send`
is enough to miss the window.

### 2. Root cannot `execute` on the control lane

The control lane's `PeerPolicy.is_control(peer)` accepts only an explicit
control UID (e.g. `robolucas-control` uid 999). Root is allowed to ARM
and to STOP, but not to EXECUTE. A naive `sudo python3 ...` will be
rejected with `unauthorized_peer`. Drop privileges for the execute step:

```python
import os, grp
if os.geteuid() == 0 and control_uid != 0:
    os.setgid(grp.getgrnam("robolucas-control").gr_gid)
    os.setuid(control_uid)
```

The group GID must be the actual `robolucas-control` GID (e.g. 985), not
the UID. Use `grp.getgrnam(...)`, not a hardcoded number — the UID and
GID usually differ.

**Widening ARM to a trusted non-root peer (for a web UI / controller):**
the ARM lane defaults to root-only (`_dispatch_arm` checks `is_root`), and
the ARM socket defaults to chmod 0600. To let a controller service arm
without root (e.g. the UI Stand button): (a) accept `is_root(peer) or
is_control(peer)` in `_dispatch_arm`; (b) chmod the ARM socket 0660 and
best-effort `os.chown(path, -1, control_gid)`. If the worker unit already
runs `Group=<control-group>`, the socket is born with that group and 0660
alone suffices — the chown helper is belt-and-suspenders and silently
no-ops for a non-root binder (only root may chown; that's fine, not a
bug). Update BOTH tests when widening: the socket-mode assertion (ARM now
0660) AND the "unauthorized peer on ARM" case — the old control peer
becomes allowed, so switch the rejection case to a genuinely unknown UID
(e.g. 9999).

### 3. `lgpio` creates its FIFO in CWD

`lgpio` opens `.lgd-nfy-N` in the worker's current working directory. If
the worker's `WorkingDirectory` is root-owned, the worker account can't
create the FIFO and `import robot_hat` (or any other `lgpio`-using
module) fails with `PermissionError`. Symptom: a wrapped `SourcePinError`
with "loaded module path is unavailable: robot_hat/__init__.py" — the
real error is PermissionError, not a source-hash mismatch.

**Fix:** move `WorkingDirectory` to a worker-owned runtime directory
(e.g. `/run/<service>/`). The systemd `RuntimeDirectory=` is the natural
target. The `.lgd-nfy-*` files must be writable by the worker account.

### 4. `/dev/gpiomem` is numbered on modern kernels

On Raspberry Pi Bookworm/Trixie kernels (`raspberrypi-gpiomem` module),
the legacy `/dev/gpiomem` device node is replaced by numbered variants
`/dev/gpiomem0`, `/dev/gpiomem1`, etc. systemd unit `DeviceAllow=` lines
referring to the unnumbered name will fail. The worker doesn't need to
specify it — `/dev/gpiochip0` is sufficient for almost all uses.

### 5. Calibration offsets can push logical poses out of raw servo bounds

The reviewer's stand/forward/turn routines produce LOGICAL frame values
in `[-90, +90]`. The sink computes `raw = direction * (logical + offset)`
and re-validates against `[-90, +90]`. A non-zero calibration offset
chained with a key pose at the extreme of the logical range can produce
`raw = -94.3`, which the sink rejects as `PhysicalAdapterError`. This
isn't a wiring issue — it's a calibration-vs-pose compatibility gate.

**Diagnostic:** a repro script walks every frame of every routine and
flags any frame whose raw angle is out of bounds. Run it BEFORE the
first live motion.

**Quick unblock:** zero the offending channel offset. Backup the original
file. Proper fix: SunFounder's interactive `examples/0_calibration.py`
(Max present, watch the legs, adjust until level).

**Same-family symptom: "one leg has no ground pressure" during a walk
(2026-08-09).** Before touching pose data, sweep every channel across the
routine and compute max delta vs the stand pose (`for ch in range(12): ...
max(|pose[ch] - stand[ch])`). A genuinely frozen channel shows delta ≈ 0.
Do NOT trust a delegated subagent's "leg X is frozen" claim from a quick
read of `FORWARD_KEY_POSES` — a real case had a subagent claim a leg was
static while direct analysis showed all 12 channels moving (deltas
40-63°). The actual cause was a calibration OFFSET outlier on one
lower-leg channel (−11.43° vs −4.3/−6.97/−4.02 on its siblings), which
held that foot off the floor. Nudging the outlier toward the sibling
range fixed it (backup first: `cp picrawler.config picrawler.config.pre-gait-fix.$(date +%s)`).

### 6. The fault latch is in-memory

After any ambiguous job result the worker latches a fault and rejects
all new commands with `physical_state_unverified` / `physical_fault`. A
`systemctl restart <worker>` is the only remedy (the latch is in the
worker process, not in a file). On `/tmp` getting cleared (typical on
reboot), the controller's local capability file is gone — restart the
worker AFTER the reboot.

### 7. Forward/turn routines end at the stand pose — let them chain

The reviewed `forward` and `turn_left`/`turn_right` routines interpolate
back to the stand pose as their FINAL key frame. `FrameExecutor` had a
default policy that consumed `stand_ready` after every forward, forcing
a restart-and-stand cycle for each subsequent step — which dips the robot
to the neutral pose between commands. If the routine ends at stand, the
executor should restore `stand_ready` so a subsequent forward/turn can
proceed without an intervening stand. `sit` is the only reviewed action
that legitimately leaves stand.

## Process — first-motion checklist

1. **Verify the worker can read the calibration file's PARENT directory.**
   Worker account must be able to traverse `/etc/robolucas` (or wherever
   the calibration file lives). Worker-owned 0400 calibration is correct,
   but the parent directory must be traversable by the worker group.
2. **Confirm CWD is worker-writable.** Both `WorkingDirectory` in the
   systemd unit AND the runtime directory itself.
3. **Run the frames-out-of-bounds repro BEFORE any motion.** Find any
   out-of-bounds raw angles across all reviewed routines. Zero the
   offending offsets if needed; backup the original.
4. **Pick the script path.** `control_now.py` (one-shot) chains ACK ->
   ARM -> EXECUTE in one process. Use it from the Mac via SSH; the
   script drops to the control UID for execute.
5. **Stand first.** `forward` / `turn_*` / `sit` require a completed
   stand. After stand, chained one-step forwards are allowed without
   restart (see pitfall 7).
6. **Move to one choreographed regression test.** Run all your test
   poses in a single deterministic sequence before declaring success.

## Detection recipes

- `PermissionError` at startup, no crash -> missing CWD perms (pitfall 3)
- ARM rejected with `physical_ack_required` -> ACK expired (pitfall 1)
- ARM rejected with `unauthorized_peer` -> wrong UID on lane (pitfall 2)
- EXECUTE rejected with `unauthorized_peer` -> root tried to execute (pitfall 2)
- EXECUTE writes some frames then `PhysicalAdapterError` -> calibration bounds (pitfall 5)
- All commands rejected with `physical_state_unverified` -> fault latched (pitfall 6)

## Authority / pairing

- The robot's root password is the standard sudo password. The worker
  account is intentionally non-password and non-sudo.
- The `/etc/robolucas/physical-worker.conf` EnvironmentFile is the
  enable/explicit-opt-in surface. `ROBOLUCAS_PHYSICAL_ENABLE=1` turns the
  worker on; the default is 0.
- Capability JSON file is written root-only, mode 0640, by the operator
  binary. The controller reads it through the `FileCapabilityProvider`.
- One acknowledged execute consumes one capability; re-arming is required
  per action.

## Files

- `references/robolucas-physical-protocol.md` — full protocol details
  (ARM_LANE, CONTROL_LANE, CapabilityStore, PhysicalAckStore, PeerPolicy)
  with the actual token shapes and error codes observed in production.
- `scripts/physical-robot-control-now.py` — drop-in `control_now.py`
  for any robot on this contract. Reads socket paths from env with
  sensible defaults. Drops to control UID for execute.
- `scripts/physical-robot-repro-frames.py` — runs as the worker user
  via `setpriv`; prints any out-of-bounds raw angles across all
  reviewed routines so you can fix the calibration BEFORE the first
  live motion.

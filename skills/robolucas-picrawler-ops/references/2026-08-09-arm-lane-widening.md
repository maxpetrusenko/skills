# 2026-08-09 — ARM lane widening for UI arming (Slice 5.0)

## Problem

The web UI (controller, uid 999) could `status`/`execute`/`stop` on the control
lane but could NOT `arm`: `_dispatch_arm` required root only
(`self._peer_policy.is_root(peer)`), and the ARM socket was chmod 0600
(root-only). Result: controller POSTs to `/api/physical/*` came back
`unauthorized_peer` / 403 — the UI showed DISARMED but any arm attempt failed.

## Fix (code landed in `manager/apps/robolucas-control/hardware_worker_protocol.py`, deploy pending Pi connectivity)

### 1. Peer policy: admit control peers to `_dispatch_arm`

```python
def _dispatch_arm(self, payload, peer):
    if not (self._peer_policy.is_root(peer) or self._peer_policy.is_control(peer)):
        return _error("unauthorized_peer")
    ...
```

Root and control (uid 999) both arm; unknown peers (e.g. uid 9999) still
rejected. `PeerPolicy.is_control` already existed; no new method needed.

### 2. Socket mode + group (both `serve_once` and `serve_forever`)

Old:
```python
os.chmod(socket_path, 0o600 if lane == ARM_LANE else 0o660)
```

New:
```python
os.chmod(socket_path, 0o660)
if lane == ARM_LANE:
    _chown_to_control_group(socket_path)
```

Helper (best-effort; only root may chown, so it silently no-ops for the
uid-995 worker — that is EXPECTED, not a bug):

```python
CONTROL_GROUP_NAME = "robolucas-control"

def _chown_to_control_group(socket_path: str) -> None:
    try:
        group_id = grp.getgrnam(CONTROL_GROUP_NAME).gr_gid
    except KeyError:
        return  # group absent on host; keep default group
    try:
        os.chown(socket_path, -1, group_id)
    except (OSError, PermissionError):
        pass  # non-root binder cannot chown; 0660 still applies
```

Key insight: the worker unit runs `Group=robolucas-control` (gid 985), so the
socket is born with that group — chmod 0660 ALONE is sufficient. The chown
helper is only needed if the binder's primary group ever differs from the
control group.

### 3. Test updates (79/79 green)

- `test_hardware_worker_protocol.py` socket-mode assertion: ARM lane now
  expects `0o660` (was `0o600`).
- The "unauthorized peer on ARM" case must switch from `CONTROL_PEER` (uid
  1000, control_uids={1000} → now ALLOWED) to `OTHER_PEER` (uid 9999, still
  rejected). Keeping the control peer there would fail the new policy.

## Deploy (when Pi is back up)

1. Re-stage the release (previous: `da70df2cebe19dd2`), run
   `install-physical.sh --enable`.
2. `sudo systemctl restart robolucas-physical-worker`.
3. Verify: `ls -la /run/robolucas-physical/physical-arm.sock` →
   `0660 robolucas-physical robolucas-control`.

## Safety gates preserved

- Capability TTL unchanged (≤5000 ms, single-use, action-bound).
- ACK still required (operator evidence, not controller-generated).
- `require_stand_readiness`, `fixed_speed=5` unchanged.
- Execute still control-UID-only; root still cannot execute.

## Session context

- Pi was OFFLINE at session end: `arp -a` showed `192.168.1.147 (incomplete)`,
  `robolucas.local` unresolvable — battery-drained/off, not a worker fault.
  Deploy blocked until it powers back.
- **"Connected to power" ≠ Pi boots immediately (verified 2026-08-09).** After
  Max plugged in USB-C power the Pi stayed dark >10 min: no ping, no mDNS, no
  RPi MAC (dc:a6:32 / e4:5f:01 / b8:27:eb / d8:3a:dd / 28:cd:c1 / 2c:cf:67) in
  the ARP table at all. Likely cause: the Robot HAT's independent power cutoff
  (`robot-hat-battery-cutoff`, the same condition the ACK attests) holds the Pi
  OFF while the battery recharges. Physical checklist: red power LED solid?
  green activity LED blinking? Robot HAT main power switch ON (USB-C alone may
  only charge, not switch the Pi on)? Don't loop ping forever — after ~2-3 min
  of full LAN probes failing, ask Max to check the LEDs/switch; and run a
  background ping watcher (`notify_on_complete=true`, e.g.
  `for i in $(seq 1 60); do ping -c1 -t2 <ip> && exit 0; sleep 10; done; exit 1`)
  so the deploy can fire the instant it answers instead of blocking the turn.
- Battery was ~7.4 V nominal with 3 brownout reboots during earlier motion
  session; below ~6.8 V = low. Safe ADC read:
  `python3 -c "import sys; sys.path.insert(0,'/opt/robolucas-control/physical/current/pinned-src'); from robot_hat.device import get_battery_voltage; print(get_battery_voltage())"`

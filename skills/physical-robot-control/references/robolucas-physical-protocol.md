# RoboLucas physical control protocol — reference

Captured from the live deployed worker on robolucas.local, daemon
release `da70df2cebe19dd2`. The protocol is a JSON-over-Unix-socket
contract between three principals:

1. **Hermes / operator (root)** — uses ARM and ACK lanes.
2. **Controller (uid 999, `robolucas-control`)** — uses CONTROL lane.
3. **Worker (uid 995, `robolucas-physical`)** — runs the daemon and
   owns the sink.

All three communicate via `/run/robolucas-physical/` (mode 0750,
group `robolucas-control`):

- `physical-arm.sock` — mode 0600, root-only. ARM lane.
- `control.sock` — mode 0660, worker group. CONTROL lane.
- `capability.json` — mode 0640, owner root, group `robolucas-control`.

## Lane ops

### ARM lane (root only)

`op: ack` — operator evidence (short-lived):
```
{"op":"ack",
 "supported_chassis":"sunfounder-picrawler-robot-hat-v4",
 "independent_power_cutoff":"robot-hat-battery-cutoff",
 "ttl_ms": 5000}
```

`op: arm` — mint a one-shot capability:
```
{"op":"arm","action":"stand","ttl_ms":5000}
```
Response: `{"status":"ok","result":{"action":"stand","capability":"<opaque>"}}`.

`op: arm` rejects with `physical_ack_required` if the ACK has expired
(5s TTL). This is the most common failure mode for human-typed chains.

### CONTROL lane (control UID + root for stop)

`op: status` — read connection, hardware, and ack state.

`op: execute` — consume a capability:
```
{"op":"execute","action":"forward","capability":"<opaque>",
 "speed":5,"steps":1,"deadline_ms":5000}
```
Rejects with `unauthorized_peer` if the peer is root AND the protocol
didn't break the lane for raw root (depends on the reviewed build).
Drop privileges before this call.

`op: stop` — out-of-band cancellation. Allowed for root OR the
control UID.

## CapabilityStore

Capabilities are 32-byte URL-safe tokens. Mapping:
- `time.monotonic_ns` clock, 1-5000 ms TTL.
- Action-bound (the token for `stand` cannot be used for `forward`).
- Single-use (consumed before sink construction).
- Capped at 8 live entries.
- TTL ≥ 1 ms, ≤ 5000 ms (`MIN_ARM_TTL_MS`, `MAX_ARM_TTL_MS`).

## PhysicalAckStore

Short-lived operator evidence. Same TTL shape, but only one entry
at a time. Required when the protocol is built with
`require_physical_ack=True` (the live deployment).

## FrameExecutor

- Single writer thread, bounded reviewed routines, out-of-band cancel.
- `arm()` raises `arm_required` if no token, `arm_expired` if past TTL,
  `arm_replayed` if already used, `arm_action_mismatch` if wrong action.
- `submit()` may latch a permanent fault after any ambiguous result.
  Recovery: `systemctl restart robolucas-physical-worker`.
- `physical_state` is one of: `disconnected`, `disarmed`, `armed`,
  `busy`, `faulted`, `unverified` (only the first five are valid
  when hardware_access is enabled).

## Tested routines (Pinned upstream `14a54bc1...`)

| Action      | Routines end at stand? | Restores stand_ready after completion? |
| ----------- | ---------------------- | -------------------------------------- |
| stand       | n/a (it IS stand)      | yes                                    |
| forward     | yes (final key = stand) | yes (with `_RETURNS_TO_STAND_ACTIONS`) |
| turn_left   | yes                    | yes                                    |
| turn_right  | yes                    | yes                                    |
| sit         | no (sits down)         | no — forces restart-and-stand          |

Default executor policy consumed `stand_ready` after every action,
which forced a restart-and-stand cycle between actions. The fix
(see SKILL.md pitfall 7) is to allow chained forwards/turns without
restart.

## Error codes (exhaustive)

| Code                         | Lane        | Meaning                                     |
| ---------------------------- | ----------- | ------------------------------------------- |
| `request_too_large`          | any         | > 4096 byte request                         |
| `invalid_request`            | any         | Field shape mismatch                        |
| `wrong_lane`                 | any         | Op not allowed on this lane                 |
| `unknown_operation`          | any         | Unrecognized op                             |
| `peer_identity_unavailable`  | any         | SO_PEERCRED failed                          |
| `unauthorized_peer`          | any         | Lane UID check failed                       |
| `physical_ack_required`      | ARM/EXEC    | ACK missing or expired                      |
| `physical_ack_disabled`      | ACK         | Built with `require_physical_ack=False`     |
| `power_cutoff_required`      | ACK         | Wrong independent_power_cutoff value        |
| `unsupported_chassis`        | ACK         | Wrong supported_chassis value               |
| `invalid_ack_ttl`            | ACK         | ttl_ms outside 1-5000                       |
| `invalid_arm_ttl`            | ARM         | ttl_ms outside 1-5000                       |
| `invalid_action`             | ARM/EXEC    | Action not in `ALLOWED_*_ACTIONS`           |
| `invalid_capability`         | EXEC        | Capability string absent or invalid         |
| `capability_expired`         | EXEC        | TTL passed since `arm()`                    |
| `capability_capacity`        | ARM         | 8 live entries                              |
| `capability_action_mismatch` | EXEC        | Bound to a different action                 |
| `invalid_steps`              | EXEC        | forward requires steps=1, others 0          |
| `invalid_speed`              | EXEC        | Outside 5-20                                |
| `fixed_speed`                | EXEC        | Did not match `_fixed_speed` (5 for prod)   |
| `invalid_deadline`           | EXEC        | Outside 1-5000 ms                           |
| `arm_required`               | EXEC        | No token supplied                           |
| `invalid_command`            | EXEC        | Rejected by executor                        |
| `arm_unavailable`            | ARM         | Underlying error in `arm()`                 |
| `capacity`                   | EXEC        | Single command slot already taken           |
| `command_capacity`           | EXEC        | Same as capacity                            |
| `connection_capacity`        | any         | 8 concurrent connections                    |
| `socket_exists`              | server-side | Refusing to bind over an existing socket    |

## Known observed failure cascades

1. **`unauthorized_peer` on execute** — root tried to execute. Fix: drop
   to the control UID via `setgid`/`setuid` BEFORE sending execute.
2. **Wrapped `SourcePinError` at physical import** — root-owned
   `WorkingDirectory`; lgpio can't create `.lgd-nfy-N`. Fix: move
   `WorkingDirectory` to `/run/<service>/`.
3. **`physical_state_unverified` after one bad write** — fault
   latched. Fix: `systemctl restart robolucas-physical-worker`.
4. **`PhysicalAdapterError` mid-frame** — calibration-vs-pose
   incompatibility. Fix: `repro_frames.py` first, then either zero
   the offending channel or run SunFounder's interactive calibration.
5. **`physical_ack_required` after ARM** — the 5s TTL expired. Fix:
   one-shot script (see `scripts/physical-robot-control-now.py`).

## Reference documenting the actual review artifacts

- Calibrations: `/etc/robolucas/picrawler.config` (worker 0400, ch6
  zeroed 2026-08-09; backup `.bak`).
- Worker systemd unit: `robolucas-physical-worker.service` (ARM lane
  CWD = `/run/robolucas-physical`).
- Robot hostname: `robolucas.local`, observed LAN IP `192.168.1.147`
  (DHCP, not durable).
- mDNS resolution: announce only via Bonjour; if Mac can't resolve,
  fall back to the observed IP.
- Battery read: `python3 -c "import sys; sys.path.insert(0,'/opt/robolucas-control/physical/current/pinned-src'); from robot_hat.device import get_battery_voltage; print(get_battery_voltage())"`
  run as the worker via `setpriv`.

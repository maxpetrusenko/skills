# RoboLucas physical control protocol (verified 2026-08-09)

Ground truth for the deployed physical worker. All paths/sockets live on the Pi
(`robolucas.local`, SSH as `maxpetrusenko`). Source mirrors:
`manager/apps/robolucas-control/` — `physical_worker.py`, `operator_physical.py`,
`hardware_worker_protocol.py`, `hardware/frame_executor.py`, `hardware/contracts.py`,
`hardware/reviewed_picrawler_routines.py`. Controller side:
`manager/apps/robolucas-controller/robolucas/physical_bridge.py`.

## Sockets & permissions

| Path | Mode | Owner | Lane ops |
|---|---|---|---|
| `/run/robolucas-physical/physical-arm.sock` | 0600 | robolucas-physical | `ack`, `arm` (root uid 0 only) |
| `/run/robolucas-physical/control.sock` | 0660 | robolucas-physical:robolucas-control | `status`, `execute`, `stop` (uid 0 or 999) |
| `/run/robolucas-physical/capability.json` | 0640 | root:robolucas-control | operator-written ARM handoff |

Service: `robolucas-physical-worker.service` — `User=robolucas-physical`,
`Group=robolucas-control`, supplementary `i2c gpio`, `DeviceAllow=/dev/i2c-1,
/dev/gpiomem, /dev/gpiochip0`, `ROBOLUCAS_PHYSICAL_ENABLE=1` from
`/etc/robolucas/physical-worker.conf` (unit default is `=0`; conf overrides).
Worker source root: `/opt/robolucas-control/physical/current/` (pinned-src,
operator_physical.py, physical_worker.py). Dry-run-only release (device-free)
is the separate `/opt/robolucas-control/current` symlink.

Peer auth: `SO_PEERCRED` → `(pid, uid, gid)`. Control UID = 999
(`robolucas-control`); `hermes-robolucas` (uid 1001) is in group
robolucas-control but is NOT in the control_uids allowlist — only uid 999 (the
controller service account) and root may execute. Status on the control lane
also requires a control peer.

## Protocol

One JSON line per connection, newline-terminated, ≤4096 bytes. Field sets are
STRICT (`set(payload) != required` → `invalid_request`).

- `ack` (ARM lane, root):
  `{"op":"ack","supported_chassis":"sunfounder-picrawler-robot-hat-v4","independent_power_cutoff":"robot-hat-battery-cutoff","ttl_ms":N}`
  ttl_ms ∈ [1, 5000] (`MAX_PHYSICAL_ACK_TTL_MS`). Wrong strings → `unsupported_chassis` / `power_cutoff_required`.
- `arm` (ARM lane, root): `{"op":"arm","action":"stand|forward|sit|turn_left|turn_right","ttl_ms":N}`
  ttl ∈ [1, 5000] (`MIN/MAX_ARM_TTL_MS`). Requires ACK present when
  `require_physical_ack` → else `physical_ack_required`.
- `execute` (CONTROL lane, uid 999 or root):
  `{"op":"execute","action":...,"capability":<from arm>,"speed":5,"steps":1|0,"deadline_ms":≤5000}`
  - speed MUST be 5 (`fixed_speed` error otherwise; physical controls are speed-5-only)
  - steps = 1 for forward, 0 otherwise
  - capability is single-use, action-bound, TTL-bounded (expiry → `capability_expired`; replay → `invalid_capability`)
- `status` (CONTROL lane): `{"op":"status"}` → `{status, result:{armed, busy, hardware_access, hardware_constructed, physical_state, current_action, armed_action, stand_ready, pose_epoch, fault, physical_ack:{...}}}`
- `stop` (CONTROL lane, root or control): `{"op":"stop"}` → tokenless out-of-band cancel; never claims physical stop observed.

Error responses: `{"status":"error","code":"<code>"}`. Known codes:
`unauthorized_peer`, `wrong_lane`, `invalid_request`, `invalid_action`,
`invalid_arm_ttl`, `invalid_speed`, `invalid_steps`, `invalid_deadline`,
`physical_ack_required`, `fixed_speed`, `capability_capacity`,
`invalid_capability`, `capability_expired`, `capability_action_mismatch`,
`unknown_action`, `capacity` (busy), `stand_required`, `stand_already_initialized`,
`physical_fault` (latched fault — executor rejects arm+submit), `closed`.

## Capability handoff (UI path)

1. Root runs `operator_physical.py arm <action>` → worker issues capability →
   operator writes `/run/robolucas-physical/capability.json` (atomic, 0640,
   root:robolucas-control).
2. Controller (`picrawler-web`, DynamicUser uid 999) reads the file via
   `FileCapabilityProvider.take(action)` (validates regular file, nlink 1, uid 0,
   mode 0640, size ≤512, stable stat fields) then sends `execute` on the control
   socket. UI = Direct Control tab at `http://robolucas.local/` (Basic Auth).
3. Controller status endpoints (loopback only): `GET /api/status` and
   `GET /api/physical/status` on 127.0.0.1:8765.

## operator_physical.py

Root CLI: `ack [--ttl-ms N]` and `arm <action> [--ttl-ms N] [--capability-file]`.
**Pitfall:** it hides the worker's error code — `_request()` raises a generic
`RuntimeError("worker rejected operator command")` for any non-ok status, and
`main()` does not print the response body. To see the real code, send the raw
JSON yourself (small python socket one-liner, see SKILL.md). Also: the operator
ACCEPTs `forward` in its choices but the controller bridge fixed-speed contract
means direct execute must use speed 5; and `arm` returns a capability that is
consumed once — each UI press needs a fresh `arm`.

## Executor state machine (FrameExecutor, hardware/frame_executor.py)

- `physical_state`: `unverified` (no hardware) → `disconnected` (hardware, no
  sink yet) → `disarmed` (sink constructed, idle) → `armed` (capability live) →
  `busy` → `faulted` (latched).
- Any non-`completed` job result (cancel, deadline `physical_state_unverified`,
  `ambiguous_failure` from sink/construct exception) sets `_faulted=True`
  permanently — subsequent `arm`/`submit` → `physical_fault`. **Only a worker
  restart clears it** (in-memory).
- Sink is constructed lazily inside the first job's write gate (Slice 3c);
  construction failure → `ambiguous_failure` → fault.
- `require_stand_readiness=True` in the worker:
  - `stand` runs only once per worker lifetime (`stand_already_initialized` once
    pose_epoch > 0).
  - `forward`/`sit`/`turn_left`/`turn_right` require completed stand
    (`stand_required`).
  - `forward` and `sit` set `stand_ready=False` (leave-stand actions); `turn_*`
    keep it. After a completed `forward`, `stand_ready` stays False AND stand is
    one-shot → no further motion without worker restart. Turns can chain.
- `stop()` sets cancel event, takes the write gate (waits for frame boundary),
  returns `cancelled_holding`/`stop_requested` with `physical_stop_observed:false`.
  Cancel/deadline → job not completed → fault latched (see above).

## Routines (reviewed, immutable)

- `stand`: six key poses. `forward`: seven key poses, returns to reviewed stand
  boundary (Slice 3e). Max 3°/channel delta, ≤192 frames, ≤5 s total, delay
  ≤500 ms/frame. `reviewed_picrawler_routines.py` is the only source of frame
  data; clients can never supply angles. `dance` is explicitly denied (≈870
  poses); only a future fixed ≤5 s `dance_short_v1` after walking/stop proof.

## Battery

- Safe read (no servo construction, no `Picrawler()` — constructing resets the
  HAT MCU and commands all 12 servos ~1.8 s):
  `cd /opt/robolucas-control/physical/current && sudo python3 -c "import sys; sys.path.insert(0,'pinned-src'); from robot_hat.device import get_battery_voltage; print(round(float(get_battery_voltage()),2))"`
- 2S LiPo: 8.4 full, 7.4 nominal, ~6.4 empty. 7.51 V ≈ 60%. Low voltage →
  servo brownouts → stand fault + robot drops offline entirely.

## Camera / other services

- `robolucas-camera.service`: Unix socket `/run/robolucas-camera/camera.sock`,
  explicit POST start, 600 s session expiry, MJPEG/photo, no control imports.
  Recovery fix (2026-08-03): clears stale Vilib thread state before
  reconstruction, fails closed on dead backend.
- `picrawler-web.service` (controller) + `nginx` serve the console + status.

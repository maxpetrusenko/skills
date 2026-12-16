---
name: robolucas-operations
description: Use when operating or controlling RoboLucas PiCrawler robot.
version: 1.0.0
author: hermes-curator
license: private
metadata:
  hermes:
    tags: [robotics, raspberry-pi, picrawler, fleet-ops]
    related_skills: [prod-app-infra-triage, mini-always-on-service-hosting]
---

# RoboLucas PiCrawler Operations

## When to Use

Use whenever Max asks to operate, control, troubleshoot, enable, deploy, or check
the RoboLucas robot — status reads, motion commands, fault recovery, battery
checks, camera/voice services, or SSH into the Pi. Also load before editing any
`manager/apps/robolucas-*` code so the safety contract and live-state caveats are
in context.

Max's home-action robot: SunFounder PiCrawler (12 servos, ultrasonic, camera, mic,
Robot HAT V4) on a Raspberry Pi 5. Canonical non-secret machine record:
`manager/brain/shared/machines/robolucas.md`. Source apps live in
`manager/apps/robolucas-*` (controller, control, camera, ptt).

## Connectivity

- Host: `robolucas` / `robolucas.local` (LAN). SSH as `maxpetrusenko` (the OS
  account — NOT `max` or `pi`; both of those fail with publickey/password
  denied).
- **Auth 2026-08-09 (corrected):** default SSH keys from the Mac DO NOT work —
  `Permission denied (publickey,password)`. The working path is the saved
  password from Doppler (`doppler secrets -p api_keys -c dev get MY_PW --plain`,
  codex audit: "PiCrawler SSH password `my_pw`") with sshpass:
  `sshpass -p "$PW" ssh -o PreferredAuthentications=password -o PubkeyAuthentication=no maxpetrusenko@<ip> '...'`.
  `maxpetrusenko` also has passwordless sudo on the Pi (`sudo -n true` OK) for
  service restarts and `control_now.py`. Do NOT pipe the password into
  `sudo -S` (blocked pattern) — rely on `sudo -n` passwordless instead.
- **mDNS is flaky** (verified 2026-08-09): `robolucas.local` intermittently fails
  to resolve from the Mac. Fallbacks: retry, ping-sweep the subnet for a live Pi,
  or use the last known DHCP IP (`192.168.1.147` — recheck each time). The robot
  is NOT on Tailscale.
- If it stops responding entirely: battery likely died — it's battery-powered and
  drops hard (was up at 10:08, gone by 10:44 same morning). When the box is off
  the network, `robolucas.local` returns `ERR_NAME_NOT_RESOLVED` in the browser
  and ARP shows `(incomplete)` for its IP — that is a network/hardware state, not
  an app bug. Power-cycle the Pi before debugging app code.

## Live state — recheck, don't trust the machine doc

The machine doc is STALE as of 2026-08-09. It says physical enablement is blocked;
in reality the physical worker was deployed and ENABLED (Aug 3):
- `robolucas-physical-worker.service` runs with `ROBOLUCAS_PHYSICAL_ENABLE=1`
  via EnvironmentFile `/etc/robolucas/physical-worker.conf` (overrides the unit's
  `=0` default). Verify live with `/proc/<pid>/environ`.
- Controller status: `curl -s http://127.0.0.1:8765/api/status` on the Pi
  (loopback only; also proxied at `http://robolucas.local/` behind Basic Auth,
  owner `maxpetrusenko`, saved password — not in GBrain).
- Always read live status before claiming what the robot can do.

## Quick checks

```bash
ssh robolucas.local
curl -s http://127.0.0.1:8765/api/status | python3 -m json.tool
# battery (safe ADC read, no servo construction):
cd /opt/robolucas-control/physical/current && sudo python3 -c \
  "import sys; sys.path.insert(0,'pinned-src'); from robot_hat.device import get_battery_voltage; print(round(float(get_battery_voltage()),2))"
```

Status fields that matter: `physical_state` (disconnected/disarmed/armed/busy/
faulted), `physical_ack.present`, `armed`, `hardware_connected`, `service_connected`.

## Controlling motion — the safe flow

Physical control is a 3-step capability handoff, all TTL-bounded:
1. **ack** (root, ARM socket): attest supported chassis + independent power cutoff.
   **TTL max 5 s.** Confirms Max is present with the HAT power switch reachable.
2. **arm <action>** (root, ARM socket): issues single-use action-bound capability,
   written to `/run/robolucas-physical/capability.json` (root:robolucas-control 0640).
   **TTL max 5 s.**
3. **execute** (control socket, uid 0 or 999): controller/UI consumes the
   capability, worker runs the reviewed routine. Speed fixed 5, forward = 1 step.

**The 5 s TTL is the #1 failure mode.** Human-typed `ack` then `arm` as separate
commands blows the window → `physical_ack_required`. Use the one-shot script:
`manager/apps/robolucas-control/control_now.py` (chains ack→arm→execute in one
process, sends stop on failure). Usage: `sudo python3 control_now.py stand|forward|turn_left|turn_right`.

Motion rules (enforced by the reviewed contract):
- `stand` must be FIRST per worker lifetime; forward/turn/sit reject with
  `stand_required` until a completed stand.
- **Full control deployed 2026-08-09 (verified live):** worker release
  `387a52289135b62d` and web release `7a39ab312c42e59a` expose ALL five actions
  (stand, forward, sit, turn_left, turn_right) + stop from both CLI and UI.
  Verified frame counts: stand 67, forward 121, turn_left 132, turn_right 132,
  sit 16 — all `status: completed`, `hardware_access: true`, zero faults.
- Forward chaining: the NEW release keeps `stand_ready: True` across consecutive
  `forward` calls (chained 4 forwards in one run). The OLD (pre-2026-08-09)
  release reset stand readiness after each forward and needed a worker restart
  between steps — if you see `stand_required` after a completed forward, you
  are on the old release; redeploy or restart between steps.
- Turns keep stand readiness; `sit` leaves the stand pose (`stand_ready` drops
  to False) — stand again before the next motion command.
- **Gait observation (2026-08-09, Max-reported + pose-data confirmed):** the
  reviewed forward routine is a one-leg-at-a-time crawl, NOT a tripod gait.
  In `FORWARD_KEY_POSES` only leg 2 moves during poses 0-2 and only leg 4 during
  poses 3-5; the other two legs stay frozen at stand angles the whole cycle.
  Max reports "no pressure on one of the legs when trying to move forward".
  When diagnosing gait: (1) dump the 12-angle poses from
  `hardware/physical_poses.py` and compare each leg to its symmetric counterpart;
  (2) check `/etc/robolucas/picrawler.config` offsets per channel (one bad
  offset = leg not reaching ground, see `robolucas-picrawler-ops` pitfalls);
  (3) verify servo channel→leg mapping in the adapter before trusting pose
  indices. Likely fixes: calibration offset correction, pose data correction
  (raise/lower the hanging leg's lower-joint angles), or a proper tripod gait
  rework — that is a reviewed-routine change, deploy carefully.

## Camera

- `robolucas-camera.service` runs `/opt/robolucas-camera/current/camera_app.py`
  (bounded HTTP app). Loopback status at `http://127.0.0.1:8765/camera/api/status`
  (404 from loopback root proxy) — through nginx: `http://robolucas.local/camera/api/status`
  behind Basic Auth (owner `maxpetrusenko`, saved password).
- Endpoints (nginx-proxied): `POST /camera/api/start` (returns session_seconds,
  default 600 s), `POST /camera/api/photo`, `GET /camera/api/status`,
  `GET /camera/stream.mjpg` (MJPEG, verify with `curl -r 0-500` — returns
  `--frame` + `Content-Type: image/jpeg`).
- Photos land in `/var/lib/robolucas-camera/Pictures/RoboLucas/` (mode 0660,
  owner robolucas-camera:www-data). **scp fails on them** — fetch with
  `sudo cat <photo> > local.jpg` over SSH.
- **No pan/tilt as of 2026-08-09** — camera_app.py has no servo methods, no
  head/pan servo found on the HAT channels (12 servos all leg-mounted per the
  adapter). "View up and down" for live control needs hardware + code
  (add a tilt servo channel + camera_app tilt endpoint, or a separate servo
  controller). Verify before promising camera-aimed live control.

## Voice readiness (Pi side)

- Audio hardware present and working: USB mic (card 0, capture — verified
  `arecord -d 2 -f S16_LE -r 16000 -c 1` produces a clean WAV) + HifiBerry DAC
  (card 1, playback). 
- Users already provisioned: `hermes-robolucas` (uid 1001, has shell),
  `robolucas-voice` (uid 996, nologin). PTT stub:
  `/etc/robolucas-ptt/hermes-query.json` = `{"provider":"","model":"","allowlist":[]}`
  (empty — needs filling).
- **Reusable voice stack lives in Max's ai-math-tutor project**
  (`~/Desktop/Projects/ai-math-tutor`): `backend/stt/deepgram_client.py` +
  `provider.py`; `backend/tts/cartesia_client.py`, `minimax_speech_client.py`,
  `provider.py`, `audio_buffer.py`; `backend/turn_taking/`. Docs:
  `docs/TTS.md` (Cartesia Sonic-3 WebSocket = MVP TTS, MiniMax fallback).
  Minimal robot-voice bridge shape: arecord/pyaudio mic capture → STT → LLM →
  TTS → aplay. Check Doppler keys (DEEPGRAM_API_KEY, CARTESIA_API_KEY exist in
  api_keys/dev) before building.

## Faults & recovery

- Any non-completed executor job latches a PERMANENT in-memory fault
  (`physical_state=faulted`); all arm/submit are then rejected with
  `physical_fault`.
- Clear: `sudo systemctl restart robolucas-physical-worker` (safe — sink
  construction is lazy, restart moves no servos). Then re-ack + re-arm.
- **Contradictory worker state after a restart:** `stand` may return
  `stand_already_initialized` (pose epoch already nonzero — servos constructed
  at startup) while `forward` returns `stand_required` and status shows
  `stand_ready: false`. That means a prior non-stand job or the constructor
  advanced the pose epoch but the stand routine never completed. Fix: restart
  the worker, then run `stand` FIRST (fresh pose epoch 0), then the action.
- `operator_physical.py` hides the worker's error code (raises generic "worker
  rejected operator command"). To see the real code, send raw JSON over the
  socket yourself (see references/physical-control-protocol.md).

## Pitfalls

- Do NOT construct `Picrawler()` casually — it resets the HAT MCU and commands
  all 12 servos (~1.8 s). Battery reads must use `robot_hat.device.get_battery_voltage()`
  only.
- Battery healthy threshold: 7.51 V read = fine (~60% of 2S LiPo). Sub-6.4 V =
  dead; servo brownouts cause the stand fault + robot dropping offline.
- No remote/cloud control surface exists; everything is local AF_UNIX sockets
  behind nginx on the LAN. Since the 2026-08-09 full-control deploy, nginx
  proxies ALL six physical action locations (`/api/physical/{session,status,
  stand,forward,sit,turn_left,turn_right,stop}`) plus `/api/control/dry-run`
  behind Basic Auth. Before that deploy, live nginx had ZERO physical locations
  — UI POSTs to motion endpoints fell through to `location /` (GET/HEAD only)
  and returned 403. If the UI shows 403 on a physical action, first check the
  site config: `grep -c 'api/physical' /etc/nginx/sites-available/default`
  (expect 8+).
- **403 on `/api/control/dry-run` or physical endpoints = Origin allowlist
  mismatch, not auth.** The controller runs with `ROBOLUCAS_ORIGIN` pinned to one
  canonical origin (was `http://192.168.1.147`). Browsing via `robolucas.local`
  sends `Origin: http://robolucas.local`; the backend's
  `_check_control_authentication()` compares it to the allowlist and returns 403
  (`PermissionError` → FORBIDDEN) even with valid Basic Auth. Fixes: browse via
  the exact origin in `ROBOLUCAS_ORIGIN`, or change the env to the hostname
  (`http://robolucas.local`) and restart. Deploy files moved to the hostname
  origin on 2026-08-09 (bridge-default change), so any release deployed after
  that accepts `robolucas.local`; releases from before still pin the IP.
- **Physical bridge default changed 2026-08-09 (Max decision) AND deployed.**
  Deploy files in `manager/apps/robolucas-controller/deploy/` now default to the
  physical bridge: `picrawler-web.service` sets `ROBOLUCAS_PHYSICAL_BRIDGE_ENABLE=1`
  + socket and capability env, `install.sh` installs
  `zzz-physical-bridge-enable.conf` by default (sorts after
  `zz-status-only-hardening.conf` and wins), and the post-install assertion
  accepts `physical-bridge` capability. The live Pi was updated to this posture
  on 2026-08-09 (releases above). The physical worker unit still says
  `ROBOLUCAS_PHYSICAL_ENABLE=0` in the file but the EnvironmentFile
  `/etc/robolucas/physical-worker.conf` sets `=1` — verify via
  `/proc/<pid>/environ`, never the unit file.
- **UI control path (verified live 2026-08-09):** the browser can only exercise
  what an operator has ACKed+ARMed. Flow: GET `/api/physical/session` (returns
  csrf_token) → operator runs `operator_physical.py ack` + `arm <action>` on the
  Pi (writes capability.json, 5 s TTL) → UI/curl POSTs the action with
  `X-RoboLucas-CSRF`, `X-RoboLucas-Request-Nonce`, `Content-Type: application/json`
  headers → backend reads capability.json, sends execute over the socket. The
  ACK/ARM 5 s window is single-use by design; a capability that expires between
  arm and execute returns `physical_command_rejected` (or `physical_ack_required`
  if the ACK lapsed) — re-ack + re-arm and fire immediately.
- First physical motion per session should be Max-present + explicit approval —
  the ACK step is the human attestation, never fabricate it.

## References

- `references/physical-control-protocol.md` — sockets, JSON ops, exact field sets,
  TTL bounds, error codes, capability handoff, executor state machine.
- `references/release-deploy-procedure.md` — field-tested release swap for the
  worker + web apps (hash-id release dirs, symlink swap, nginx candidate
  validation, post-deploy verification checklist).
- `references/camera-voice-gait-notes.md` — camera endpoints + photo path,
  voice readiness (mic/DAC, hermes-robolucas + robolucas-voice users, PTT stub,
  ai-math-tutor voice stack), gait diagnosis for the one-leg-no-pressure issue,
  and the multi-lane subagent work pattern Max directed.

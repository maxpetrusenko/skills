# 2026-08-09 — Full control deployment + voice-lane recon

## What changed live on the Pi

- Worker release `387a52289135b62d` (replaces stale `da70df2cebe19dd2`):
  deployed from repo `manager/apps/robolucas-control/` — files
  `hardware_worker_protocol.py`, `hardware/reviewed_picrawler_routines.py`,
  `hardware/physical_poses.py`, plus `operator_physical.py`.
  Result: `ALLOWED_ARM_ACTIONS = ALLOWED_EXECUTE_ACTIONS = {stand, forward,
  sit, turn_left, turn_right}`; `REVIEWED_ROUTINES` keys = all five.
- Web release `7a39ab312c42e59a` (replaces stale `94e4bbe2eebd931b`):
  deployed `app.py`, `static/app.js`, `static/index.html`, and nginx config.
  `PHYSICAL_ACTION_ENDPOINTS` now = stand/forward/sit/turn_left/turn_right/stop.
  `action_availability` includes sit/turn_* (previously missing → UI buttons
  stayed disabled even when the worker allowed them).
- UI: `index.html` gained Sit / Turn left / Turn right buttons; `app.js`
  wire-up list extended to all six physical buttons.
- **nginx root cause of the original 403:** live `/etc/nginx/sites-available/
  default` had ZERO `api/physical` location blocks (only `/` and `/camera/`),
  so UI POSTs to `/api/physical/*` were denied. Deployed
  `deploy/nginx-robolucas.conf` with locations for all six physical endpoints
  (each POST-only, sets `X-RoboLucas-Authenticated-User $remote_user`,
  `Origin`, CSRF/nonce headers, proxy token).
- `operator_physical.py` on the Pi was also stale (arm choices only
  stand/forward) — replaced with repo version (arm choices include all five).

## Live verification chain (all passed)

- `curl http://127.0.0.1:8765/api/capabilities` → `physical_actions` lists all
  six, `mutations_enabled: true`.
- CLI walk: stand (67 frames), forward (121), turn_left (132), turn_right
  (132), sit (16) — all `status: completed`, `hardware_access: true`, no faults.
- UI path proof through nginx: session CSRF (`GET /api/physical/session`) →
  `POST /api/physical/turn_left` with CSRF + nonce + Origin → reached the
  backend auth gate (`physical_ack_required` when un-armed, which is correct
  security posture). Full ack+arm+UI-POST fired the actual servo motion.
- ACK/ARM TTL = 5 s single-use capability. `operator_physical.py ack` then
  `arm <action>` immediately before the browser click; `control_now.py`
  chains ack→arm→execute in one process.

## Gait: calibration outlier vs frozen-pose false alarm

- Subagent diagnosis "front-right leg frozen in all 7 FORWARD_KEY_POSES" was
  WRONG. Direct per-channel sweep showed every channel moves (ch3-5 delta up
  to 63°).
- Real finding: `/etc/robolucas/picrawler.config` offset ch8 = −11.43°
  (back-left lower leg; PIN_LIST [9,10,11,3,4,5,0,1,2,6,7,8] → ch6-8 = leg 3
  = back-left) vs −4.3/−6.97/−4.02 on the other lower-leg channels.
- Fix applied: ch8 → −5.0, backup `picrawler.config.pre-gait-fix.<ts>`,
  restarted worker, walked 2 clean forward steps.
- Verification command for future sessions:
  ```python
  python3 -c "
  import sys; sys.path.insert(0, '/opt/robolucas-control/physical/current/hardware')
  from physical_poses import FORWARD_KEY_POSES, STAND_KEY_POSES
  stand = STAND_KEY_POSES[-1]
  for ch in range(12):
      vals = [p[ch] for p in FORWARD_KEY_POSES]
      delta = max(abs(v - stand[ch]) for v in vals)
      print(f'ch{ch:2d}: delta={delta:6.1f} range={max(vals)-min(vals):6.1f} vals={[round(v,1) for v in vals]}')
  "
  ```

## Voice lane recon (not yet built)

- Robot audio: USB mic card 0 (16 kHz mono S16LE confirmed working via
  `arecord -d 2 -f S16_LE -r 16000 -c 1`), HifiBerry DAC card 1 playback.
- Users already provisioned: `hermes-robolucas` (uid 1001, shell),
  `robolucas-voice` (uid 996). PTT stub at `/etc/robolucas-ptt/hermes-query.json`
  (`{"provider":"","model":"","allowlist":[]}`).
- Reusable from `~/Desktop/Projects/ai-math-tutor` (audited): STT =
  `backend/stt/deepgram_client.py` (DeepgramStreamingSession, push_audio/
  finalize/close), TTS = `backend/tts/cartesia_client.py` (send_phrase →
  base64 WAV), turn-taking = `backend/turn_taking/state.py` + transcript_commit.
  Keys via Doppler: DEEPGRAM_API_KEY, CARTESIA_API_KEY.
- Camera: fixed Vilib module, NOT mounted on robot, no pan/tilt hardware.
  Free Robot HAT servo channels P12/P13/P14 for a future 2-servo pan/tilt
  (SG90s + bracket + a small servo controller service); camera_app.py itself
  has no servo code and should stay untouched.

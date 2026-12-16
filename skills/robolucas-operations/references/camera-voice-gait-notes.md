# RoboLucas camera, voice, and gait notes (2026-08-09)

Field notes from the full-control deploy session. Read this when operating the
camera, planning voice on the robot, or diagnosing gait.

## Camera service

- `robolucas-camera.service` runs `/opt/robolucas-camera/current/camera_app.py`
  (bounded HTTP app).
- Loopback status: `http://127.0.0.1:8765/camera/api/status` returns 404 from
  the loopback root proxy — use nginx path `http://robolucas.local/camera/api/status`
  behind Basic Auth (owner `maxpetrusenko`, saved password).
- Endpoints (nginx-proxied under `/camera/`):
  - `POST /camera/api/start` — returns `camera_on:true`, `session_seconds` (600 default)
  - `POST /camera/api/photo` — returns `last_photo` filename
  - `GET /camera/api/status`
  - `GET /camera/stream.mjpg` — MJPEG; verify with `curl -r 0-500` (expect
    `--frame` + `Content-Type: image/jpeg`)
- Photos: `/var/lib/robolucas-camera/Pictures/RoboLucas/<name>.jpg`, mode 0660
  (owner robolucas-camera:www-data). **scp fails** (mode 660) — fetch via
  `sudo cat <path> > local.jpg` over SSH.
- No pan/tilt as of 2026-08-09: `camera_app.py` has no servo methods; all 12 HAT
  servo channels are leg-mounted. Camera-aimed live control requires a new tilt
  servo + camera_app tilt endpoint (or separate servo controller).

## Voice — bridge BUILT + Mac-verified (2026-08-09)

The readiness recon below evolved into a working push-to-talk bridge:

- **`manager/apps/robolucas-control/robolucas_voice.py`** — self-contained
  (stdlib + websockets only; does NOT import the ai-math-tutor backend).
  Chain: `arecord` (USB mic `plughw:0,0`, 16 kHz S16LE mono) → Deepgram
  nova-3 streaming STT → LLM → Cartesia sonic-2 TTS (22.05 kHz WAV) →
  `aplay` (HifiBerry `plughw:1,0`). Modes: `--once`, `--loop`, `--tts-test`.
- **LLM = DeepSeek by default** (`deepseek-chat`, DEEPSEEK_API_KEY). Anthropic
  key returns HTTP 400 `credit balance is too low`; DeepSeek is Hermes' own
  provider. `ROBOLUCAS_LLM_PROVIDER=anthropic` switches. Anthropic models on
  Max's key: claude-opus-5 / claude-sonnet-5 / claude-sonnet-4-6 — NOT
  claude-sonnet-4-5 (400 invalid model).
- **Deepgram gotcha:** raw PCM over the listen WebSocket silently returns
  NOTHING unless the URL includes `encoding=linear16&sample_rate=16000`.
  Without it the session connects fine, no error, no transcript. With it,
  round-trip transcript matched the TTS input exactly.
- Unit: `deploy/robolucas-voice.service` (user `robolucas-voice`, audio
  group, NoNewPrivileges, keys via `/etc/robolucas/voice.conf` 0600 root).
- Deploy: `deploy/install-voice.sh` — waits for Pi, installs
  python3-websockets + alsa-utils, stages sha256 release
  `/opt/robolucas-voice/releases/<id>` + `current` symlink, writes Doppler
  keys, TTS smoke test, unit install. Run smoke test before
  `systemctl enable --now robolucas-voice`.
- Watchdog: cron `robolucas-voice-deploy-watchdog` (no_agent, 5 min) —
  silent while Pi down, runs install-voice.sh + marks
  `/tmp/robolucas-voice-deployed` when box returns. Reuse for
  deploy-to-flaky-host tasks.
- Mac-side proof: DeepSeek reply → Cartesia 96 KB RIFF WAV (22050 Hz mono,
  2.18 s) → Deepgram transcribed downsampled PCM back to exact same text.

## Voice readiness (original recon)

- Audio hardware works: USB mic card 0 (capture; `arecord -d 2 -f S16_LE -r 16000 -c 1`
  produces clean WAV), HifiBerry DAC card 1 (playback).
- Users provisioned: `hermes-robolucas` (uid 1001, has shell),
  `robolucas-voice` (uid 996, nologin).
- PTT stub: `/etc/robolucas-ptt/hermes-query.json` =
  `{"provider":"","model":"","allowlist":[]}` — empty, needs filling.
- Reusable voice stack in Max's ai-math-tutor project
  (`~/Desktop/Projects/ai-math-tutor`):
  - STT: `backend/stt/deepgram_client.py`, `backend/stt/provider.py`
  - TTS: `backend/tts/cartesia_client.py`, `minimax_speech_client.py`,
    `provider.py`, `audio_buffer.py`
  - Turn-taking: `backend/turn_taking/`
  - Decision doc: `docs/TTS.md` (Cartesia Sonic-3 WebSocket = MVP TTS,
    MiniMax fallback)
- Minimal robot-voice bridge shape: mic capture (arecord/pyaudio) → STT → LLM →
  TTS → aplay. Doppler keys exist: `DEEPGRAM_API_KEY`, `CARTESIA_API_KEY`
  (api_keys/dev).

## Gait diagnosis (one leg no pressure)

- Forward routine is a one-leg-at-a-time crawl, NOT tripod gait. In
  `FORWARD_KEY_POSES` (7 poses, 12 angles each, 3 per leg × 4 legs):
  - pose 0: leg 2 lifts (upper joint 63.2 → 19.7)
  - poses 1-2: leg 2 swings (shoulder -22.9 → -10.1)
  - poses 3-5: leg 4 lifts/swings; legs 1 and 3 frozen at stand angles
  - pose 6: back to stand
- Max reports "no pressure on one of the legs when trying to move forward".
- Diagnosis order:
  1. Dump the 12-angle tuples from `hardware/physical_poses.py`; compare each
     leg to its symmetric counterpart (leg1↔leg4, leg2↔leg3 in the default
     mapping — VERIFY mapping in the adapter first).
  2. Check `/etc/robolucas/picrawler.config` per-channel offsets (sudo). One
     bad offset = leg not reaching ground (see robolucas-picrawler-ops pitfalls:
     raw = direction * (logical + offset), ±90° bounds).
  3. Mechanical check: servo stripped / linkage loose on the affected channel.
- Fixes: calibration offset correction (SunFounder 0_calibration.py physical
  tool), pose data correction (raise/lower hanging leg's lower-joint angles),
  or tripod-gait routine rework (reviewed-routine change — deploy carefully,
  run repro_frames.py bounds check first).

## Multi-lane work pattern (Max directive 2026-08-09)

- Max said "spread out between subagents" — fan investigation lanes out via
  delegate_task (voice audit, camera capability, gait diagnosis were run as 3
  parallel leaves).
- Keep the physical robot motion lane SINGLE-OWNER: subagents must not fire
  motion commands concurrently at the same robot; the parent holds live
  verification (ACK/ARM chain, status reads).

---
name: wearable-audio-ingestion
description: Use when Max wants Hermes to hear audio from a wearable or ambient microphone device, especially Bee, Omi, Plaud/Limitless-like devices, BLE microphones, raw wrist-mic capture, ASR ingestion, VPS storage, or Matrix/Telegram notifications from transcribed speech.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [wearable-audio, bee, omi, ble, asr, matrix, vps, voice]
    related_skills: [systematic-debugging, local-device-forensics, scrapling-official]
---

# Wearable Audio Ingestion

## Overview

Use this skill to build or debug a pipeline where Hermes hears speech from a wearable/ambient mic, stores events on a VPS, and responds on a messaging channel.

Default target architecture:

```text
wearable mic -> raw audio or transcript event -> local/VPS ingest -> SQLite/Postgres -> ASR or trigger logic -> Matrix/Telegram reply
```

Prefer raw audio when latency matters. Transcript APIs from vendor clouds are acceptable as a fallback, but measure end-to-end lag before calling them real-time.

## When to Use

Use when the task mentions:

- Bee / Bee Computer / Bee Pioneer wrist device.
- Omi / BasedHardware / Friend wearable.
- Raw wrist microphone audio.
- BLE GATT audio, Bluetooth microphone surfaces, pairing mode, device UUIDs.
- Whisper/faster-whisper/local ASR from wearable audio.
- Storing heard utterances on Contabo/VPS and replying in Matrix.
- Reducing latency for an ambient conversation listener.
- Hearing audio that is *not* on this machine (AirPods or browser audio on another Mac, remote interviewer audio). That lane is not BLE: load the `codex-meeting-recorder` skill and follow its remote-Mac live-transcription section.

## Proven Bee Findings

Bee Cloud path works, but is not low latency:

- `bee stream --json --types new-utterance` emits cloud-processed transcript events.
- Persistent SSH pipe to Contabo keeps transport overhead low.
- Measured Bee backend/cloud lag was roughly 13-39s from `spoken_at` to local receipt.
- The public Bee CLI/source is transcript/SSE only; no PCM/raw audio/BLE microphone endpoint was found.
- macOS did not expose Bee as an audio input/headset/USB microphone.
- Passive BLE scans, including pairing/transfer-mode attempts, did not reveal a clear `Bee`, `Bluush`, or `Pioneer` advertisement on this machine.

Important update: BasedHardware/Omi and the unofficial Bee Local project both have Bee client/protocol findings. They suggest Bee can expose compressed audio over BLE when reachable as a BLE peripheral:

```text
Omi/Bee Local UUIDs:
service: 03d5d5c4-a86c-11ee-9d89-8f2089a49e7e
control: 05e1f93c-d8d0-5ed8-dd88-379e4c1a3e3e
audio:   b189a505-a86c-11ee-a5fb-8f2089a49e7e
codec:   AAC with ADTS framing
firmware command: 0xC005 little-endian => 05 c0
mute/unmute command: 0xC006 little-endian + 00/01 => 06 c0 00 / 06 c0 01
battery command: 0xC00F little-endian => 0f c0

Additional Bee Local scan candidates / newer firmware notes:
legacy short service: 0000d5c4-0000-1000-8000-00805f9b34fb
newer primary service: e73e0001-ef1b-4e74-8291-2e4f3164f3b5
newer control service: 594a34fc-31db-11ea-978f-2e728ce88125
Google Fast Pair: 0000fcf1-0000-1000-8000-00805f9b34fb
```

Use `~/.hermes/scripts/bee_direct_connect_probe.py` and known-UUID service-filter scans to scan/connect/discover services. If the Bee service is found, subscribe to audio notifications and optionally send firmware/unmute commands. If service-filter scans return zero, the device is not advertising a known Bee BLE service to this Mac at that moment; try force-quitting the Bee app, disabling/forgetting Bee on phone Bluetooth, then re-entering five-press blue-green re-pair mode. macOS may still fail encrypted notifications; Android/Linux may be needed for direct audio.

Current Mac/Bee finding (2026-05-19): when Bee is near the Mac during the iOS "Hold your Pioneer close to your phone" / Accessory Setup flow, CoreBluetooth can discover `Bee` advertising short service `0000d5c4-0000-1000-8000-00805f9b34fb`, connect, and enumerate service `03d5d5c4-a86c-11ee-9d89-8f2089a49e7e` with control `05e1f93c-d8d0-5ed8-dd88-379e4c1a3e3e` and audio `b189a505-a86c-11ee-a5fb-8f2089a49e7e`. Before laptop pairing, `start_notify` failed with `CBATTErrorDomain Code=15 "Encryption is insufficient"`; `BleakClient(..., pair=True)` cannot fix this on macOS because Bleak/CoreBluetooth reports `NotImplementedError('Pairing is not available in Core Bluetooth.')`. After Max connected Bee to the laptop, notification subscription started working: firmware command `05 c0` returned payload `13 06 00 01`, battery command `0f c0` returned `5a 01`, and unmute command `06 c0 01` returned `01 01`. However, 90s and 180s captures still saw zero audio/extra packets despite speech/music. Public Bee Local docs explicitly mark macOS as commands-only and recommend Linux/Android for full notifications/audio; treat macOS direct BLE audio as likely blocked unless a future firmware/CoreBluetooth path proves otherwise. Blue flashing is documented as "too far from phone" / pairing-ish state, not confirmed recording. Next best raw-audio test is Linux or Android gateway with MTU 517, control+audio notifications, `GetState` (`0a c0`) verification, then `SetDeviceState` (`06 c0 01`).

Keep Bee Cloud as fallback continuity, not as sub-3s hearing unless direct BLE audio packets are proven live.

Working local artifact bundle:

```text
~/.hermes/work/bee-hear-stack
https://github.com/maxpetrusenko/bee-hear-stack  # private
```

Session-specific references:

- `references/bee-hermes-wake-router.md`: proven Bee Cloud -> Contabo DB -> MacBook wake router -> maxiclaw action -> Matrix notice pattern, deterministic routing rules, verification checks, and direct-BLE findings.
- `references/bee-computer-ambient-hearing-2026-05-19.md`: Bee Computer ambient hearing session notes: hello-world Matrix smoke watcher, iPhone/cloud fallback verification, direct BLE connect/listen/unmute order, macOS zero-packet retest, and Omi third-party integration relevance.

Important files:

```text
~/.hermes/scripts/bee_hear_watch_fast.sh
~/.hermes/scripts/bee_ble_probe.py
~/.hermes/scripts/bee_pairing_probe.py
~/.hermes/scripts/bee_direct_connect_probe.py
~/.hermes/scripts/bee_wake_local_router.py      # local Mac action router from Contabo DB tail
/opt/bee-hear/bee_ingest_daemon.py              # on Contabo
/opt/bee-hear/bee_db_tail.py                    # on Contabo; emits new DB utterances as JSONL
/opt/bee-hear/matrix_notice.py                  # on Contabo; Matrix notice helper
/opt/bee-hear/bee_hear.db                       # on Contabo
/Users/maxsmacmini/.hermes/scripts/hermes_house_lights_off.py  # on maxiclaw
```

Bee/Hermes routing diagnostic addition: if the phone Bee app shows Developer → Connected Apps → `Bee CLI — Connected` and `bee status` authenticates, QR/Connect App is already solved. Missing Matrix replies from a hello-world test usually mean no `new-utterance` row reached Contabo, not that auth needs reconnecting. Check Contabo rows after the router `from_id`, `bee now --json` latest utterances, and the Bee stream log before touching QR auth. Very low iPhone battery / Low Power Mode, app backgrounding, permissions, or Bee not actively capturing can stop new realtime events even while the CLI remains authorized.

Bee/Hermes wake-word router (current fallback):

```text
Bee Cloud transcript -> Contabo bee_hear.db -> persistent SSH DB tail -> local Mac router -> maxiclaw house-light helper + Matrix notice
```

The router intentionally runs on the MacBook because Contabo currently can send Matrix but cannot SSH into maxiclaw with an authorized key; the MacBook can reach both. It starts tailing from current max DB id by default to avoid replaying old speech.

Accepted default wake-action examples: `Hermes turn off house lights`, `Hey Hermes switch all lights off`, `Hermes lights off`.

Large context handling: if Max starts with `Hermes ...` and keeps talking, the router waits for same-conversation follow-up rows. If Max ends with a referential wake phrase like `Hermes did you hear it?` or `Hermes repeat what I just said`, the router also prepends recent same-conversation rows before the wake phrase.

Ignored examples: `I mentioned Hermes`, `Hermes is working`, negated/cancelled requests, or commands without wake word. Only `house_lights_off` is live by default; no locks/security/purchases/posts/deletes.

Operational checks:

```bash
ps -axo pid,etime,command | grep -E 'bee_hear_watch_fast|bee stream --json|bee_wake_local_router|bee_db_tail' | grep -v grep
tail -f ~/.hermes/logs/bee-wake-local-router.log
ssh contabo 'sqlite3 /opt/bee-hear/bee_hear.db "select id,event_type,substr(text,1,80),received_at from bee_events order by id desc limit 5;"'
```

## Bee Cloud Bridge Pattern

1. Verify Bee CLI auth:

```bash
bee whoami
bee stream --json --types new-utterance
```

2. Use a persistent SSH pipe, not one SSH process per utterance:

```bash
bash ~/.hermes/scripts/bee_hear_watch_fast.sh
```

Expected shape:

```text
bee stream --json --types new-utterance
ssh -T contabo python3 -u /opt/bee-hear/bee_ingest_daemon.py
```

3. Verify remote DB and Matrix send on Contabo:

```bash
ssh contabo 'sqlite3 /opt/bee-hear/bee_hear.db "select id, text, received_at, matrix_event_id from bee_events order by id desc limit 5"'
```

4. Measure lag from `utterance.spoken_at` to remote/local receive time. If it is >3s, do not blame SSH/Matrix first; Bee backend is likely the bottleneck.

## BLE Probe Pattern

Use passive scans first. Do not write BLE characteristics unless Max explicitly approves hardware tinkering.

```bash
~/.hermes/venvs/ble-probe/bin/python ~/.hermes/scripts/bee_pairing_probe.py
```

If Max accepts possible pairing disruption, have him trigger Bee transfer mode: rapidly press Bee action button 5 times until blue-green flash, then scan immediately.

Candidate evaluation:

- Strong: device name includes `Bee`, `Bluush`, `Pioneer`, or service docs match vendor audio UUIDs.
- Medium: new watch-only device with non-Apple manufacturer ID and stable GATT services.
- Weak: anonymous Apple manufacturer ID `0x004c` with no services; usually iPhone/iPad/Mac/Watch ecosystem noise.

For read-only GATT dump:

```bash
~/.hermes/venvs/ble-probe/bin/python ~/.hermes/scripts/bee_ble_probe.py dump --address <corebluetooth-uuid>
```

For direct Bee BLE using Omi's discovered Bee protocol:

```bash
# service-filter scan; fast proof whether Bee is advertising the known Bee service
~/.hermes/venvs/ble-probe/bin/python - <<'PY'
import asyncio
from bleak import BleakScanner
BEE='03d5d5c4-a86c-11ee-9d89-8f2089a49e7e'
async def main():
    found = await BleakScanner.discover(timeout=20, service_uuids=[BEE], return_adv=True)
    print(found)
asyncio.run(main())
PY

# broader connect/discover probe; read-only unless --write is passed
~/.hermes/venvs/ble-probe/bin/python ~/.hermes/scripts/bee_direct_connect_probe.py --scan-seconds 20

# if a Bee service is found and Max approves starting capture, send firmware+unmute and listen
~/.hermes/venvs/ble-probe/bin/python ~/.hermes/scripts/bee_direct_connect_probe.py --address <corebluetooth-uuid> --write --listen-seconds 30
```

The audio payload is AAC/ADTS. Strip the first 2 BLE packet bytes, reassemble frames by ADTS sync `0xFF 0xF?`, then decode AAC to PCM for Whisper.

Red flags that candidate is not Bee:

- Device Information says `Apple Inc.` with model `iPad...` or `Mac...`.
- Services are Apple Continuity / Apple Nearby.
- No advertised or discovered audio/data service.

## Omi / BasedHardware Upgrade Path

For actual low-latency wrist audio, prefer Omi/BasedHardware over reverse-engineering Bee.

Evidence from Omi docs/repo:

- Fully open source wearable stack.
- Wearable communicates over BLE.
- Firmware is nRF/Zephyr/C.
- BLE discovery name: `Omi`.
- Audio service UUID: `19B10000-E8F2-537E-4F6C-D104768A1214`.
- Audio data characteristic: `19B10001-E8F2-537E-4F6C-D104768A1214`.
- Codec characteristic: `19B10002-E8F2-537E-4F6C-D104768A1214`.
- Codec values include PCM 16k/8k, Mu-law, and Opus.
- Developer settings support realtime audio byte webhooks: raw PCM16, mono, 16k or 8k, `application/octet-stream`.

Recommended Omi architecture:

```text
Omi wrist mic -> realtime audio bytes webhook on Contabo -> store chunk metadata/audio if desired -> faster-whisper/streaming ASR -> Matrix reply
```

## Security / Privacy

Never commit or paste:

- Matrix access tokens.
- Bee auth/session tokens.
- SSH keys.
- raw conversation DB rows unless Max explicitly asks.
- raw audio files.
- unsanitized logs.

When saving to GitHub, create a private repo by default and include schemas/sanitized logs only.

## Common Pitfalls

1. Mistaking Bee transcript streaming for raw audio. It is cloud-processed text; latency can be tens of seconds.
2. Blaming SSH for lag before measuring `spoken_at` vs receive time.
3. Treating anonymous Apple BLE advertisements as the target wearable. Read Device Info before guessing.
4. Running local ASR on the MacBook mic and claiming it is the wrist Bee mic. Verify audio device source first.
5. Writing to BLE characteristics during discovery. Stay passive/read-only until hardware tinkering is explicitly approved.
6. Publishing private speech/logs to GitHub. Use schema-only DB dumps and sanitized logs.
7. Capturing the mic when the user means "what I hear". Speaker output is not room audio: remote/played-back speech needs system-audio capture (ScreenCaptureKit), while mic capture only hears the room and forces Bluetooth headsets into low-quality call mode.

## Notification rate is part of the design

An ambient lane that sends one message per transcribed chunk is unusable: speech arrives every
few seconds, so the phone fills with unreadable single lines and the user calls the lane spam.
Digest to a fixed window, keep a heartbeat that speaks only when a stream is stale, and classify
filler by vocabulary rather than by line position. The concrete constants, the soak-session gate
and the daemon restart proof live in `hear-two-sided-transcription` — read that before changing
the push path of any lane on this machine.

## Verification Checklist

- [ ] Vendor API/CLI source inspected for raw audio vs transcript-only.
- [ ] macOS audio/Bluetooth surfaces checked live.
- [ ] BLE scan captured baseline and pairing/watch window.
- [ ] Any candidate GATT service was read-only dumped and identified.
- [ ] Ingest writes to VPS DB and a sample query verifies rows.
- [ ] Matrix/Telegram reply is verified by event ID or delivery proof.
- [ ] End-to-end latency is measured from speech timestamp, not guessed.
- [ ] Secrets and raw transcripts are excluded before pushing to GitHub.

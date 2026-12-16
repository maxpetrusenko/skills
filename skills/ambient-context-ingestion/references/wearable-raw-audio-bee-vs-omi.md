# Wearable raw-audio path: Bee vs Omi

Use this reference when Max wants Hermes to hear a wrist wearable microphone with low latency, especially when starting from Bee/Bee Computer.

## Summary

Bee can be used today for delayed transcript ingestion, but current public Bee surfaces are not enough for sub-3-second wrist-mic audio. Omi/Based Hardware is the practical open-source hardware path for raw wearable audio.

## Bee field findings

Verified working path:

```text
Bee app/device -> local `bee stream --json --types new-utterance` on Mac -> persistent SSH pipe -> Contabo ingest daemon -> sqlite -> Matrix ack
```

Observed remote DB shape in the field:

- Cloud transcript DB: `/opt/bee-hear/bee_hear.db`
- Table: `bee_events`
- Important columns: `event_hash`, `received_at`, `event_type`, `text`, `conversation_uuid`, `raw_json`, `matrix_sent_at`, `matrix_event_id`

Important implementation detail: use one long-lived SSH pipe instead of per-utterance SSH. Per-event SSH adds avoidable latency and fragility. The local Mac keeps Bee auth; the VPS stores and sends.

Bee event shape observed in CLI 0.6:

```json
{"type":"new-utterance","conversation_uuid":"...","utterance":{"id":2610517228,"text":"One two three","spoken_at":"2026-05-18T18:45:19.000Z"}}
```

Observed problem:

- Bee Cloud emitted utterances roughly 13-39 seconds after `spoken_at`.
- Transport after local CLI emission can be made fast with persistent SSH; the bottleneck is Bee backend/cloud processing, not Matrix/VPS.

Raw audio investigation results:

- macOS did not expose Bee as an audio input, headset, USB audio class device, or named Bluetooth device.
- Passive BLE scans did not find a stable `Bee`, `Bluush`, or `Pioneer` advertisement.
- Anonymous Apple manufacturer packets and a transient `TY` / `0000a201-0000-1000-8000-00805f9b34fb` candidate were weak/noisy and did not reveal Bee GATT services.
- Official Bee CLI/source is transcript/SSE/API oriented; no public PCM/BLE/audio endpoint was found.
- Bee public docs/dev mode expose processed events and integrations, not local raw microphone access.

Conclusion: do not promise sub-3-second raw wrist audio from Bee unless the user is willing to do hardware/app reverse engineering or obtains vendor protocol/firmware access.

## Bee deeper-probe options

Only continue down Bee raw-audio if Max explicitly accepts tinkering risk. Reasonable next probes:

1. Put Bee into transfer/pairing mode and scan immediately.
   - Public FAQ says rapidly press the action button five times until the LED flashes blue-green.
   - Warn that this may disconnect or move the Bee from its current phone pairing.
2. Use an Android phone with Bee app + USB debugging.
   - Pull/log app behavior, inspect BLE stack/logcat, and if legally/ethically acceptable inspect APK strings/classes for UUIDs or endpoints.
3. Use BLE sniffing hardware.
   - nRF52840 dongle + Wireshark/nRF Sniffer is the usual next step for phone <-> wearable BLE traffic.
   - Pairing/encryption may still block useful audio recovery.
4. Ask vendor / wait for firmware or local API release.

Do not treat generic BLE advertisements as Bee proof. Require at least one of: device name, manufacturer clue tied to Bluush/Bee, documented UUID, stable RSSI proximity correlation, or successful GATT service dump.

## Omi/Based Hardware path

Omi is a better fit for low-latency wearable audio because it is open-source and has documented audio surfaces.

Verified public facts from `BasedHardware/omi` repo/docs:

- README says Omi works on desktop, phone, and wearables and is fully open source.
- Wearable path is BLE.
- Firmware path is `omi/`, stack nRF/Zephyr/C.
- Docs include BLE Protocol and Audio Streaming.

Omi BLE protocol docs:

- Discovery name: `Omi`
- Audio service UUID: `19B10000-E8F2-537E-4F6C-D104768A1214`
- Audio data characteristic: `19B10001-E8F2-537E-4F6C-D104768A1214`
- Codec type characteristic: `19B10002-E8F2-537E-4F6C-D104768A1214`
- Codec values include PCM 16 kHz 16-bit mono, PCM 8 kHz, Mu-law, and Opus 16 kHz.
- Audio data is sent via BLE notifications with a 3-byte header: 2-byte packet number + 1-byte index, payload little-endian.

Omi Realtime Audio Bytes docs:

- App Developer Mode can POST raw audio bytes to a webhook.
- Request: `POST /your-endpoint?sample_rate=16000&uid=user123`
- Content-Type: `application/octet-stream`
- Format: raw PCM16 signed little-endian, mono, sample rate usually 16 kHz or 8 kHz depending device/firmware.
- App setting: Settings -> Developer Mode -> Realtime audio bytes -> webhook URL + chunk interval.

Suggested Omi architecture for Hermes:

```text
Omi wrist mic -> Omi app realtime audio bytes webhook -> Contabo HTTPS endpoint -> sqlite/Postgres -> local/remote ASR -> Matrix ack/action
```

For lower latency than webhook chunking, implement direct BLE notification subscriber against the documented Omi audio service and feed chunks to faster-whisper/Whisper streaming locally, then persist to Contabo via persistent SSH or websocket.

## Decision rule

- Need working ambient awareness today and latency can be 10-40s: keep Bee Cloud transcript ingestion.
- Need sub-3-second wrist mic with low reverse-engineering risk: use Omi/open hardware.
- Need to force Bee specifically: treat it as a hardware/protocol reverse-engineering project, not a normal app integration.

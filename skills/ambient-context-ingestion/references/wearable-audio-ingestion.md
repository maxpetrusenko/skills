# Wearable Audio Ingestion

## Overview

Use this skill to build or debug a pipeline where Hermes hears speech from a wearable/ambient mic, stores events on a VPS, and responds on a messaging channel.

Default target architecture:

```text
wearable mic -> raw audio or transcript event -> local/VPS ingest -> SQLite/Postgres -> ASR or trigger logic -> Matrix/Telegram reply
```

## When to Use

Use when the task mentions:

- Bee / Bee Computer / Bee Pioneer wrist device.
- Omi / BasedHardware / Friend wearable.
- Raw wrist microphone audio.
- BLE GATT audio, Bluetooth microphone surfaces, pairing mode, device UUIDs.
- Whisper/faster-whisper/local ASR from wearable audio.
- Storing heard utterances on Contabo/VPS and replying in Matrix.

## Proven Bee Findings

Bee Cloud path works, but is not low latency:

- `bee stream --json --types new-utterance` emits cloud-processed transcript events.
- Measured Bee backend/cloud lag was roughly 13-39s from `spoken_at` to local receipt.
- The public Bee CLI/source is transcript/SSE only; no PCM/raw audio/BLE microphone endpoint was found.
- macOS did not expose Bee as an audio input/headset/USB microphone.

Important update: BasedHardware/Omi and the unofficial Bee Local project both have Bee client/protocol findings. They suggest Bee can expose compressed audio over BLE when reachable as a BLE peripheral:

```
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

## Working Local Artifact Bundle

```text
~/.hermes/work/bee-hear-stack
https://github.com/maxpetrusenko/bee-hear-stack  # private
```

Session-specific references (from original skill):
- `references/bee-hermes-wake-router.md`: proven Bee Cloud -> Contabo DB -> MacBook wake router -> maxiclaw action -> Matrix notice pattern.
- `references/bee-computer-ambient-hearing-2026-05-19.md`: Bee Computer ambient hearing session notes.

## Omi / BasedHardware Upgrade Path

For actual low-latency wrist audio, prefer Omi/BasedHardware over reverse-engineering Bee.

Evidence from Omi docs/repo:
- Fully open source wearable stack, nRF/Zephyr/C firmware.
- BLE discovery name: `Omi`.
- Audio service UUID: `19B10000-E8F2-537E-4F6C-D104768A1214`.
- Codec options: PCM 16k/8k, Mu-law, Opus.
- Developer settings support realtime audio byte webhooks: raw PCM16, mono, 16k or 8k.

## BLE Probe Pattern

Use passive scans first. Do not write BLE characteristics unless Max explicitly approves hardware tinkering.

```bash
~/.hermes/venvs/ble-probe/bin/python ~/.hermes/scripts/bee_pairing_probe.py
```

Red flags that candidate is not Bee:
- Device Information says `Apple Inc.` with model `iPad...` or `Mac...`.
- Services are Apple Continuity / Apple Nearby.
- No advertised or discovered audio/data service.

## Security / Privacy

Never commit or paste:
- Matrix access tokens.
- Bee auth/session tokens.
- SSH keys.
- raw conversation DB rows unless Max explicitly asks.
- raw audio files.
- unsanitized logs.
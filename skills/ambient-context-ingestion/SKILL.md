---
name: ambient-context-ingestion
description: Use when wiring wearable/lifelogging/meeting/audio transcript systems (Bee, Omi, Krisp, meeting bots, realtime transcript feeds) into Hermes, Matrix, databases, or VPS-hosted automations for low-latency agent awareness.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ambient-context, lifelogging, transcript, bee, matrix, sqlite, webhook, vps]
    related_skills: [hermes-agent, multi-host-hermes-orchestration, webhook-subscriptions, teams-meeting-pipeline]
---

# Ambient Context Ingestion

## Overview

Use this skill when Max wants Hermes to “hear” ambient context from a wearable, phone app, meeting transcript tool, or realtime conversation feed and react through Matrix/Telegram/another channel.

Class of work:

- Wearable/lifelogging systems such as Bee or Omi.
- Realtime transcript streams and webhook transcript feeds.
- Low-latency personal-context loops: utterance → durable store → readback/trigger → notification or agent action.
- VPS-backed ingestion where Contabo or another always-on host stores events in sqlite/Postgres while the Mac/phone owns the local authenticated stream.

Default posture: prove the smallest end-to-end path first. Do not build a giant memory daemon before a “hello world” utterance can be captured, stored, read back, and acknowledged.

## Trigger Conditions

Load this skill when the user asks to:

- connect Bee / Bee Computer / Bee app to Hermes or Matrix;
- let Hermes hear conversations, utterances, or meeting transcripts;
- reduce latency for voice/context awareness;
- store realtime conversation events on a VPS/database and trigger replies;
- bridge local authenticated CLI streams to remote processing;
- build a proof-of-life test around “say X and agent responds”.

## Core Pattern

1. Identify the source surface.
   - Prefer official CLI/API/webhook docs over guessing.
   - For Bee, useful surfaces include `bee now`, `bee stream --json`, `bee stream --agent`, `bee sync`, `bee proxy`, and direct `/v1/stream` API.

2. Choose the reliability lane.
   - Realtime stream: lowest latency, at-most-once semantics.
   - Full/incremental sync: slower, better completeness/backfill.
   - Webhook delivery: good for external services if they support push.
   - For a hello-world proof, realtime is fine. For memory/compliance, pair it with periodic sync/backfill.

3. Keep auth where it already works.
   - If the wearable CLI is authenticated only on the Mac, keep the stream local and forward sanitized events to the VPS.
   - Do not copy API tokens, OAuth files, browser cookies, or device credentials across hosts unless Max explicitly asks.
   - If the VPS needs direct API access, ask for the least-privilege credential path and store secrets only in approved env/secrets files.

4. Store before reacting.
   - Insert the raw event and normalized fields into sqlite/Postgres.
   - Read the inserted row back before sending a notification.
   - Add an idempotency key/hash so reconnects or retries do not spam Matrix.
   - For sliding-window phrase triggers, also add a per-conversation delivery guard so later utterances do not retrigger from old context.

5. Trigger narrowly.
   - Start with exact phrase matching, e.g. `hello world` in normalized utterance text.
   - Send a short ack only for the trigger: `I hear you. Bee heard: “...”`.
   - Avoid summarizing all ambient speech into chat by default. That gets creepy and noisy fast.

6. Verify with proof markers.
   - Confirm source CLI can stream or snapshot.
   - Confirm remote DB row exists.
   - Confirm Matrix/Telegram event ID from the platform API.
   - Tail logs only enough to isolate the broken link.

## Bee-Specific Notes

Use Bee as a transcript/event source unless proven otherwise. Current public Bee surfaces are good for delayed ambient-context ingestion, but not enough to promise sub-3-second raw wrist-mic audio.

Bee docs and CLI currently expose these useful commands:

```bash
bee status
bee ping
bee now --json
bee changed --json
bee conversations list --json
bee conversations get <id> --json
bee stream --json --types new-utterance
bee stream --agent --types new-utterance
bee sync --output ~/bee-sync --only conversations
bee proxy --port 8787
```

Observed documentation and field facts:

- Bee CLI install: `npm install -g @beeai/cli`.
- Bee app Developer Mode is required; enable by tapping the app version 5 times in Settings.
- `bee stream` provides realtime SSE events but does not guarantee delivery.
- `bee sync` is the safer backfill/completeness path; current CLI help accepts `--output` and `--only`, not `--recent-days`.
- Bee CLI 0.6 has no observed manual `process` / `retry processing` command. Do not promise one; check `bee --help` and subcommand help before claiming processing controls exist.
- Bee app/UI visibility is not proof of backend capture. `bee now --json` can show a current `CAPTURING` conversation and realtime utterances even when the app does not visibly show the dialog.
- Older Bee conversations may show `FAILED_PROCESSING` while realtime utterances are still available. For low-latency agent hearing, rely on `bee stream` events rather than final Bee summaries/facts.
- Bee CLI 0.6 field event shape for utterances is commonly top-level: `{"type":"new-utterance","conversation_uuid":"...","utterance":{"text":"..."}}`. Docs/examples may instead show `{"event":"new-utterance","data":{"utterance":{...}}}`. Parse both.
- Bee may split a phrase across utterances (`Hello,` then `World`) or emit partial/overlapping text (`World Hello,`, then `world.`). Normalize punctuation/case and check a small sliding window per conversation.
- If a trigger fires from a sliding window, mark/send only once per conversation unless the user explicitly wants repeated triggers; otherwise later utterances in the same conversation will keep matching the old phrase and spam Matrix.
- `bee proxy` is intended for local development only; do not expose it publicly because it provides unauthenticated local access to Bee data.
- Bee direct API requires Bearer token and Bee private CA handling; prefer CLI/proxy unless there is a strong reason.
- For latency, distinguish transport lag from source/backend lag. A persistent SSH pipe can make Mac → VPS → Matrix fast, but Bee Cloud may still emit utterances tens of seconds after `spoken_at`. Measure `received_at - spoken_at` before optimizing the wrong layer.
- Bee Connect App / QR / Bee ID screens are authorization surfaces, not capture controls. If `bee status` works and the Bee app shows `Bee CLI — Connected`, do not churn QR auth to fix missing utterances; diagnose app/device capture, permissions, battery/Low Power Mode, foreground state, and stream/DB rows first.
- For hello-world smoke tests, match common Bee transcription variants and split utterances: `hello world`, `hello worlds`, `hello word(s)`, `yellow world(s)`, and adjacent utterances in the same conversation window. Gate with a per-conversation cooldown.
- If Matrix did not reply, prove which link broke before changing code: `bee now --json` latest utterances, local Bee stream log, Contabo DB rows newer than router `from_id`, router log, then Matrix event ID.
- Public Bee CLI/docs/source do not currently expose raw wrist-mic PCM/BLE audio. macOS may not see Bee as an audio input or named BLE device. Do not promise raw Bee audio without proving a local device surface.
- If probing Bee hardware, keep it safe/read-only first: passive BLE scan, RSSI/proximity correlation, documented pairing/transfer mode, then GATT service dump. Warn before asking Max to press the action button five times because Bee’s FAQ says that enters move/transfer mode and may disrupt current pairing.

## Open Raw-Audio Hardware Path

When the requirement is low-latency wrist-mic audio rather than “use Bee specifically,” prefer open hardware with documented audio surfaces.

Omi/Based Hardware is a strong default candidate:

- Public repo/docs describe a BLE wearable, nRF/Zephyr/C firmware, and open-source hardware/software.
- BLE discovery name: `Omi`.
- Audio service UUID: `19B10000-E8F2-537E-4F6C-D104768A1214`.
- Audio data characteristic: `19B10001-E8F2-537E-4F6C-D104768A1214`.
- Codec characteristic: `19B10002-E8F2-537E-4F6C-D104768A1214`.
- Codec options include PCM 16 kHz 16-bit mono, PCM 8 kHz, Mu-law, and Opus 16 kHz.
- Omi app Developer Mode has “Realtime audio bytes” webhook delivery as raw PCM16 `application/octet-stream` with `sample_rate` and `uid` query params.

Decision rule:

- Bee Cloud transcripts: use for working ambient awareness with 10–40s latency.
- Omi/open wearable: use for practical sub-3s raw audio without reverse engineering.
- Bee raw mic: treat as hardware/protocol reverse engineering requiring pairing-mode probing, Android app/USB debugging, or BLE sniffer hardware.

## Matrix/VPS Pattern

For Matrix delivery, combine this with `multi-host-hermes-orchestration`, especially its Matrix/Contabo references.

Minimal architecture:

```text
Bee app/device → local bee CLI stream on Mac → SSH/Webhook → Contabo ingest script → sqlite/Postgres → Matrix send API
```

Why this shape:

- Local Mac keeps Bee auth/device context.
- Contabo provides always-on durable storage and Matrix server proximity.
- Matrix send happens only after DB readback, so the ack proves storage, not just stream visibility.

## Suggested SQLite Schema

```sql
create table if not exists ambient_events (
  id integer primary key autoincrement,
  event_hash text not null unique,
  received_at text not null,
  source text,
  event_type text,
  speaker text,
  text text,
  conversation_id text,
  raw_json text not null,
  delivered_at text,
  delivery_event_id text
);
```

## Verification Checklist

- [ ] Skill/source docs checked; no guessing about event shape.
- [ ] CLI/API authenticated on the host that will run it.
- [ ] Realtime stream emits at least one benign event.
- [ ] Remote DB is created and can be queried.
- [ ] Test event stores and reads back before any send.
- [ ] Matrix/Telegram sends return a platform event/message ID.
- [ ] The daemon/process is supervised or at least tracked by Hermes background process/tmux/launchd/systemd.
- [ ] Logs are in a predictable path and do not print secrets.
- [ ] Backfill plan exists if the use case requires completeness.

## Pitfalls

- Do not expose `bee proxy` to the public internet. It is local-dev and unauthenticated.
- Do not claim “Hermes hears everything now” after only Matrix membership or CLI auth. Prove utterance → DB → readback → reply.
- Realtime streams are not durable. If the user cares about missing utterances, add periodic sync/backfill.
- Avoid direct Matrix/gateway restarts on hot hosts unless the task explicitly requires it; use direct Matrix send for one-off proof when safer.
- Do not log raw ambient transcripts forever by accident. Make retention and scope explicit when moving past the hello-world test.
- Do not persist tokens in skills, runbooks, or chat output. Record paths and variable names only.

## References

- `references/bee-contabo-matrix-hello-world.md` — field-tested hello-world pattern: local Bee stream, Contabo sqlite ingest/readback, Matrix ack.
- `references/wearable-raw-audio-bee-vs-omi.md` — field notes and decision guide for Bee raw-audio limits, safe BLE probing, and the Omi open-hardware raw-audio path.

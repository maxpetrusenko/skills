# Wearable / Bee -> Matrix agent handoff — 2026-06-02

Use this as a session-specific diagnostic/handoff reference when a future agent/DS does not have prior Telegram, Matrix, or Bee context.

## Triggering situation

Max reported that a spawned agent/DS seemed to lack previous conversation context and that the wearable/Matrix context needed to be handed off completely. The voice request was garbled, but the durable class lesson is: **ambient ingest being live is not the same as downstream agent/session context being available**.

## Intended architecture

```text
Bee app/cloud transcript
  -> local Bee CLI stream on Mac
  -> SSH pipe to Contabo
  -> /opt/bee-hear/bee_ingest_daemon.py
  -> /opt/bee-hear/bee_hear.db
  -> DB tail / wake router
  -> Matrix notice / Hermes action routing
```

Wake-router design from prior references:

- Require standalone wake word: `Hermes` / `Hey Hermes`.
- Use deterministic allowlists before any LLM.
- Assemble multi-utterance Bee chunks before dispatch.
- Keep raw transcripts/audio private by default.

## Verified state in this session

Local max-mini:

- Expected local Bee router scripts/logs were missing:
  - `~/.hermes/scripts/bee_hear_watch_fast.sh`
  - `~/.hermes/scripts/bee_db_tail.py`
  - `~/.hermes/scripts/bee_wake_local_router.py`
  - `~/.hermes/scripts/bee_voice_task_worker.py`
  - `~/.hermes/logs/bee-wake-local-router.log`
  - `~/.hermes/logs/bee-voice-task-worker.log`
- No local Bee watcher/router/worker processes were running.
- Bee CLI was installed (`@beeai/cli 0.6.1`) but not logged in.

Contabo/VPS:

- Remote files present:
  - `/opt/bee-hear/bee_ingest_daemon.py`
  - `/opt/bee-hear/bee_ingest.py`
  - `/opt/bee-hear/bee_db_tail.py`
  - `/opt/bee-hear/matrix_notice.py`
  - `/opt/bee-hear/bee_hear.db`
- Remote processes present:
  - `/opt/bee-hear/bee_db_tail.py --poll 0.25`
  - `/opt/bee-hear/bee_ingest_daemon.py`
  - root Hermes Matrix gateway
- DB had 45k+ `bee_events` rows, first seen 2026-05-18, latest checked row 2026-06-02T13:02:05Z.
- DB schema included: `id`, `event_hash`, `received_at`, `event_type`, `speaker`, `text`, `conversation_uuid`, `raw_json`, `matrix_sent_at`, `matrix_event_id`, `utterance_id`, `spoken_at`, `bee_emit_lag_s`.
- Only 13 rows had `matrix_sent_at`; latest Matrix-send timestamp was 2026-05-21. Conclusion: ingest looked active, but Matrix delivery/action routing was not currently proven live.

## Session-continuity lesson

Historical context indicated `Ops · Contabo VPS` Matrix messages were being handled as fresh small sessions. That can make an agent say it lacks prior context even if the Bee ingest database is active.

For future work, separate these layers:

1. **Source/capture proof** — Bee app/cloud or CLI emits utterances.
2. **Persistence proof** — event lands in `bee_hear.db` and reads back.
3. **Delivery proof** — Matrix send returns a `matrix_event_id` or room-visible event.
4. **Agent-context proof** — the target Hermes/DS session is actually given the necessary handoff, room history, LCM/session IDs, or retrieved DB window.

Do not diagnose an agent-context failure as a Bee capture failure without probing the exact layer.

## Safe handoff pattern for DS/agents

When delegating wearable/Matrix work to an agent with no prior context, pass:

- This reference file or a fresh equivalent handoff.
- The intended architecture and key file paths.
- Current running/not-running state.
- Privacy constraint: no raw transcript dumps; use bounded time windows and sanitized summaries.
- Verification requirement: prove utterance -> DB -> readback -> Matrix event ID before claiming live hearing.

## Safe next actions

1. For “what did Hermes just hear,” run a bounded read-only DB query by time window/conversation UUID and summarize privately.
2. Fix context continuity separately from Bee ingest: either allowlist/join the relevant Matrix room for the active Hermes profile, or repair session-key/thread continuity on the VPS Matrix gateway.
3. Restore local Bee router scripts only after confirmation; do not silently recreate/restart routes that may leak ambient context.
4. Verify Matrix delivery with a harmless synthetic or explicitly approved spoken test.

## Do not capture as durable conclusions

- Do not record “local Bee does not work” as a rule. This was a state finding: local CLI was unauthenticated and local scripts were absent.
- Do not record “Matrix is broken” as a rule. The durable lesson is to separate capture, persistence, delivery, and context-continuity proofs.
- Do not commit raw transcript rows, tokens, SSH keys, or raw audio.

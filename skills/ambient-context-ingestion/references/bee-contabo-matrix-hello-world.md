# Bee → Contabo sqlite → Matrix hello-world proof

Field-tested pattern from a Bee Computer / Hermes session where Max wanted to say “hello world” near Bee and have Hermes reply in Matrix only after storing the utterance on Contabo and reading it back from the DB.

## What was verified

- No existing local Hermes skill matched Bee.
- Upstream Bee docs exist at `docs.bee.computer`.
- Upstream Bee skill exists at `bee-computer/bee-skill`; install command in docs: `npx skills add bee-computer/bee-skill`.
- Bee CLI was installed locally as `/opt/homebrew/bin/bee` and authenticated via `bee status`.
- Contabo had `python3` and `sqlite3`.
- Matrix env on Contabo was already configured under `/root/.hermes/.env`.

## Important Bee docs facts

Bee realtime stream:

```bash
bee stream --json
bee stream --json --types new-utterance
bee stream --agent --types new-utterance
```

Docs state realtime is at-most-once and requires an active internet connection. Missed events while disconnected are not guaranteed. For reliability/completeness, use `bee sync`.

Bee API/proxy:

```bash
bee proxy [--port 8080]
GET /v1/stream
GET /v1/conversations
GET /v1/conversations/:id
POST /v1/search/conversations
```

Docs warn `bee proxy` is local development only and should not be exposed publicly because it gives unauthenticated access to Bee data.

Bee CLI auth/developer mode:

- Install CLI: `npm install -g @beeai/cli`.
- Bee app Developer Mode required; docs say tap app version 5 times in Settings.

## Minimal architecture used

```text
Local Mac:
  bee stream --json --types new-utterance
    ↓ each JSON line over SSH
Contabo:
  /opt/bee-hear/bee_ingest.py
    ↓ sqlite insert + readback
  /opt/bee-hear/bee_hear.db
    ↓ Matrix send API when text contains “hello world”
Matrix room:
  “I hear you. Bee heard: “...””
```

This kept Bee authentication local and avoided copying Bee tokens to the VPS.

## Local watcher shape

```bash
bee stream --json --types new-utterance | while IFS= read -r line; do
  printf '%s\n' "$line" | ssh contabo 'python3 /opt/bee-hear/bee_ingest.py'
done
```

In the field run, SSH used ControlMaster/ControlPersist to reduce per-event latency:

```bash
-o ControlMaster=auto \
-o ControlPersist=600 \
-o ControlPath="$HOME/.ssh/cm-%r@%h:%p"
```

## Contabo ingester behavior

The ingester should:

1. parse incoming JSON or raw text;
2. normalize `event_type`, `speaker`, `text`, `conversation_uuid`;
3. compute a stable hash/idempotency key;
4. insert raw + normalized event into sqlite;
5. read the inserted row back;
6. if inserted and normalized text contains `hello world`, send Matrix ack;
7. update the row with `matrix_sent_at` and `matrix_event_id`.

Suggested command test before live stream:

```bash
python3 /opt/bee-hear/bee_ingest.py --text 'dry run not trigger' --no-send
sqlite3 /opt/bee-hear/bee_hear.db 'select id, text from bee_events order by id desc limit 1;'
```

Suggested Matrix proof marker before asking Max to speak:

```text
Bee listener armed. Say “hello world” and I’ll reply after storing it on Contabo.
```

## Suggested DB table

```sql
create table if not exists bee_events (
  id integer primary key autoincrement,
  event_hash text not null unique,
  received_at text not null,
  source_host text,
  event_type text,
  speaker text,
  text text,
  conversation_uuid text,
  raw_json text not null,
  matrix_sent_at text,
  matrix_event_id text
);
```

## Verification commands

Local:

```bash
ps -axo pid,ppid,etime,stat,command | egrep -i '[b]ee.*stream|[b]ee-hear'
tail -50 ~/.hermes/logs/bee-hear-watch.log
```

Contabo:

```bash
sqlite3 /opt/bee-hear/bee_hear.db 'select id, received_at, speaker, text, matrix_sent_at from bee_events order by id desc limit 10;'
```

Matrix send proof should return an event id from the Matrix API. Do not claim success without a platform event id or visible room confirmation.

## Field Findings from Bee CLI 0.6

In a live Bee Computer session, the app UI did not visibly show live dialog, but the backend and CLI were capturing. Diagnose capture with the CLI, not the app:

```bash
bee status
bee ping
bee now --json
bee changed --json
bee stream --json --types new-utterance
```

Observed current-conversation state looked like:

```json
{
  "state": "CAPTURING",
  "summary": null,
  "short_summary": null,
  "transcriptions": [{"realtime": true, "utterances": [{"text": "Hello"}]}]
}
```

Older conversations may show `FAILED_PROCESSING`; this blocks/harms Bee summaries/facts but does not necessarily block realtime stream events. For low-latency Hermes hearing, do not wait for Bee app/cloud processing.

Observed realtime event shape from Bee CLI 0.6:

```json
{"type":"new-utterance","conversation_uuid":"83cd...","utterance":{"id":2610392193,"text":"Hello","spoken_at":"..."}}
```

Parser should handle both this and docs-style events:

```json
{"event":"new-utterance","data":{"utterance":{"text":"Hello"},"conversation_uuid":"83cd..."}}
```

Trigger matching lesson: normalize case/punctuation and check a small sliding window for split utterances, but only send once per conversation unless repeated wake-word behavior is explicitly desired. Avoid one-shot watchers with hardcoded stale `from_id` values; either integrate the smoke test into the always-on router or start from the current `max(id)` so old ambient rows do not waste the test window.

## Bee capture / QR-auth diagnostic lessons

When the Bee app shows Developer → Connected Apps → `Bee CLI — Connected`, do not treat QR login as the next fix for missing utterances. `bee login --qr` / Connect App only refreshes or adds an authorized client; it does not force the Bee wearable/app to start capturing, process failed conversations, or emit realtime `new-utterance` events.

If Matrix does not reply to the hello-world proof, localize the break in this order:

1. Query Contabo for rows newer than the router's `from_id`.
2. If no row exists, the broken link is Bee app/device → Bee Cloud stream, not Matrix/Contabo/router.
3. Check `bee now --json` for recent conversation state and latest utterances. `FAILED_PROCESSING` conversations can still have realtime utterances, so distinguish UI processing failure from live stream delivery.
4. Check the Bee app foreground/capture state and phone conditions: very low battery / iOS Low Power Mode, app backgrounding, missing microphone/Bluetooth permissions, or Bee not actively capturing.
5. Only reconnect via QR if CLI auth is actually broken (`bee status` fails or the app does not show Bee CLI connected).

The hello-world trigger should be tolerant of Bee transcription variation: `hello world`, `hello worlds`, `hello word(s)`, `yellow world(s)`, and split utterances across a small per-conversation window. Keep a per-conversation cooldown so a sliding window does not spam Matrix.

## Lessons

- For low latency, stream locally and forward only event JSON to the VPS.
- For proof-of-life, use a narrow phrase trigger before general ambient monitoring.
- For correctness, store and read back before sending Matrix; the reply should prove persistence.
- For privacy, do not broadcast or summarize ambient transcripts by default.
- For reliability, add periodic `bee sync` backfill later if missing utterances matter.

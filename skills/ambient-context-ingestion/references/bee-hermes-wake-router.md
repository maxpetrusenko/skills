# Bee -> Hermes Wake Router Reference

Session class: wearable speech ingestion with deterministic wake-word action routing.

## Problem

Max wanted to say `hello world` / `Hermes ...` into the Bee wearable, have Hermes hear it with low latency, store the event on Contabo, read it from the DB, and respond in Matrix. Follow-on goal: safely perform commands such as `Hermes turn off house lights` without confusing casual mentions of Hermes for commands.

## Working Fallback Architecture

```text
Bee app / Bee Cloud transcript
  -> bee stream --json --types new-utterance on MacBook
  -> persistent SSH pipe to Contabo
  -> /opt/bee-hear/bee_ingest_daemon.py
  -> /opt/bee-hear/bee_hear.db
  -> MacBook tails DB with /opt/bee-hear/bee_db_tail.py over SSH
  -> ~/.hermes/scripts/bee_wake_local_router.py
  -> allowlisted local/remote action
  -> Matrix notice via /opt/bee-hear/matrix_notice.py
```

Why the router runs on the MacBook: Contabo has Matrix credentials and the transcript DB, but the MacBook had authorized SSH reachability to both Contabo and maxiclaw. This avoids putting extra keys on the VPS while still bridging cloud input to local hardware.

## Deterministic Routing Pattern

Use regex/string rules before any LLM:

- Require standalone wake word: `Hermes` / `Hey Hermes`.
- Require an allowlisted intent phrase.
- Ignore casual mentions: `Hermes is working`, `I mentioned Hermes`.
- Ignore negations/cancellations near the command: `don't`, `do not`, `stop`, `cancel`, etc.
- Only execute fixed argv actions; never generate shell commands from transcript text.
- Always send Matrix confirmation for executed / partial / blocked / failed actions; partial smart-home success should be labeled `PARTIAL`, not `FAILED`, so watchdogs do not confuse some-light success with total router failure.

Current live allowlist:

- `house_lights_off`: phrases such as `turn off house lights`, `lights off`, `switch all lights off`.
- `house_lights_on`: phrases such as `turn on house lights`, `lights on`, `switch all lights on`.
- `research_task`: phrases such as `do research on ...`, `research ...`, `look up ...`, `find out about ...`, `investigate ...`. Router starts `~/.hermes/scripts/bee_voice_task_worker.py` locally with `~/.hermes/hermes-agent/venv/bin/python` so required LangSmith tracing is available, then the worker SSHes to maxiclaw over Tailscale (`maxsmacmini@100.121.158.120`) and runs a bounded remote `hermes chat` job. It sends Matrix when accepted and when completed/failed.
- `reminder_not_armed`: reminder phrases are detected but deliberately not executed yet because Apple Reminders via SSH/osascript hangs on TCC and no reliable natural-time parser/reminder backend has been verified. The router should report this rather than hallucinate a created reminder.

Keep locks/security/purchases/posts/deletes out of this class of router unless a separate confirmation protocol exists.

## Follow-up Assembly

Bee often emits speech in ~10 second utterance chunks. The router should not dispatch a broad Hermes task immediately after the first chunk when Max says `Hermes ...` and keeps talking.

Current live behavior:

- `--wake-arm-seconds` defaults to `90` for wake-word-only utterances.
- For `general_hermes_task` and `research_task`, the router waits for same-conversation follow-up rows.
- It dispatches after Bee has been quiet for `8` seconds, or after `75` seconds max.
- It combines all same-conversation text from the triggering row onward, including nearby non-Max speaker context, before handing the request to Hermes.
- If Max finishes with a referential wake phrase such as `Hermes did you hear it?` or `Hermes repeat what I just said`, the router also prepends recent same-conversation rows before the wake phrase.
- Follow-up rows consumed into the assembled request are marked in router state so they do not fire a second job.

## Files Created / Reused

MacBook:

- `~/.hermes/scripts/bee_hear_watch_fast.sh`
- `~/.hermes/scripts/bee_direct_connect_probe.py`
- `~/.hermes/scripts/bee_db_tail.py` copy/source as needed
- `~/.hermes/scripts/bee_wake_local_router.py`
- `~/.hermes/scripts/bee_voice_task_worker.py`
- `~/.hermes/logs/bee-wake-local-router.log`
- `~/.hermes/logs/bee-voice-task-worker.log`

Contabo:

- `/opt/bee-hear/bee_ingest_daemon.py`
- `/opt/bee-hear/bee_db_tail.py`
- `/opt/bee-hear/matrix_notice.py`
- `/opt/bee-hear/bee_hear.db`

maxiclaw:

- `/Users/maxsmacmini/.hermes/scripts/hermes_house_lights_off.py`
- `/Users/maxsmacmini/.hermes/scripts/hermes_house_lights_on.py`

Repo:

- private GitHub repo: `maxpetrusenko/bee-hear-stack`
- docs page: `docs/bee-hermes-wake-router.md`

## Operational Checks

```bash
ps -axo pid,etime,command | grep -E 'bee_hear_watch_fast|bee stream --json|bee_wake_local_router|bee_db_tail' | grep -v grep

tail -f ~/.hermes/logs/bee-wake-local-router.log

ssh contabo 'sqlite3 /opt/bee-hear/bee_hear.db "select id,event_type,substr(text,1,80),received_at from bee_events order by id desc limit 5;"'
```

Synthetic DB-row tests are valuable before asking Max to test spoken commands. Verify the path:

```text
fake utterance -> DB tail -> router classification -> Matrix notice
```

Then verify harmless live speech such as `Hermes is working` is ignored before enabling physical actions.

If a Hermes-managed background worker reports exit code `-15`, treat it as SIGTERM/terminated, not an ordinary research failure. `bee_voice_task_worker.py` should log to `~/.hermes/logs/bee-voice-task-worker.log` and send a Matrix partial-failure notice on SIGTERM/SIGINT so voice jobs do not die silently.

## Bee Direct BLE Research

Omi/Bee Local findings:

```text
service: 03d5d5c4-a86c-11ee-9d89-8f2089a49e7e
control: 05e1f93c-d8d0-5ed8-dd88-379e4c1a3e3e
audio:   b189a505-a86c-11ee-a5fb-8f2089a49e7e
codec:   AAC ADTS
unmute:  06 c0 01
mute:    06 c0 00
```

Session result: known-UUID scans returned zero devices on macOS while the Bee was apparently paired/owned by the phone/app. Treat that as a pairing/advertising state issue, not proof the protocol is wrong. Next direct-audio attempt should force-quit Bee phone app, forget/disconnect Bee from phone if acceptable, re-enter five-press blue-green pairing/transfer mode, then scan again. Android/Linux may be a better direct BLE host if macOS remains blind.

## Privacy Notes

Do not commit:

- Matrix/Bee tokens
- SSH keys
- raw transcript rows
- raw audio
- unsanitized logs

Commit schemas, scripts, sanitized examples, and docs only.

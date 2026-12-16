---
name: hear-two-sided-transcription
description: Use when running or debugging the two-sided hear lane.
version: 1.0.0
author: Hermes
license: MIT
metadata:
  hermes:
    tags: [transcription, whisper, audio, macos, tcc]
    related_skills: [codex-meeting-recorder, max-voice-clone-tts, ambient-context-ingestion]
---

# Two-sided hear lane

## When to Use

Load this when working on `~/hear`, `hear_daemon.py`, `hear_ctl.sh`, live meeting/interview
transcription, missing transcript lines, whisper hallucinations or repeats, capture restart
loops, or when asked to soak/prove the hear lane.

Live two-track transcription on this Mac: `q_` = far audio (system tap), `m_` = near audio
(mic). Capture writes 8 s chunks into `~/hear/incoming/`, the daemon transcribes each with
whisper-server, and appends `HH:MM:SS [OTHER|YOU] text` lines to the session transcript.

## Layout

```
~/.hermes/scripts/hear_daemon.py      # watchdog + ASR + stitching + alerts
~/.hermes/scripts/hear_ctl.sh        # start/stop/session control, kill_writers()
~/.hermes/scripts/test_hear_filters.py    # 26 unit checks, no audio needed
~/.hermes/scripts/hear_soak_silent.py     # silent 13-line soak incl. SIGKILL tests
~/hear/sessions/<id>/transcript.txt  # per-session transcript
~/hear/daemon_state.json, daemon.heartbeat
```

## Rules that cost a debugging session each time you forget them

- **Cut overlap by timestamp, not by text.** The window re-hears the previous chunk for
  context. Request `verbose_json` and drop segments whose `end <= prev_chunk_duration`.
  Whisper re-words the same audio when the window grows, so word-ratio or prefix matching
  either duplicates the line or deletes genuinely new speech.
- **Never let stitching delete a line.** If a dedupe rule can remove content, it belongs in
  `already_said()` (exact containment or a repeat), never in a fuzzy similarity cut.
- **Kill capture with `kill -9` by PID.** The renamed recorder ignores SIGTERM; `pkill -f`
  and bracket patterns both leave it alive. Six leaked writers all appended to the same
  stream. `hear_ctl.sh` refuses to start a second writer.
- **Synthetic soaks must disable supervision AND delivery.** A test session that injects
  chunk files looks like a dead capture, so the daemon restarts real taps mid-test and
  writes silence into the directory under test. Any session id containing `soak` must skip
  capture restart, alerts, and the transcript digest. Gating only restart/alerts is not
  enough: a soak left running captures whatever the machine is playing — a YouTube tab, the
  TV, a call played back — and ships it line by line to the phone as if it were a meeting.
- **Terminal restarts reuse window 1** and need block-form AppleScript: `tell application
  "Terminal" to if (count of windows) is 0 then ... else ...` does not compile (-2740).
- **ASR retries are spaced 20 s and de-duplicated.** whisper-server relaunch takes tens of
  seconds; re-holding the same names every loop iteration queues the audio N times.
- **Release `claimed`-but-unseen chunks on startup.** They were in flight when the process
  died; nothing was written, so re-queueing them cannot duplicate output.
- **Capture needs the Screen Recording (TCC) grant for whatever process runs the tap.**
  launchd/cron cannot use `~/Desktop` and Terminal-driven taps inherit Terminal's grant.

## Delivery: digests, not chunks

The lane's output rate is a product decision. One message per transcribed chunk is
unusable — speech produces a chunk every few seconds, so the phone fills with single lines
that cannot be read as a conversation, and the user calls it spam.

- Buffer lines in `state["unsent"]` and flush **one message per `DIGEST_SECONDS` (180)**, not
  per chunk; cap at `DIGEST_MAX_LINES` and head it with `HH:MM-HH:MM (N lines)`. Gate on
  `state.get("last_digest", 0)`, initialised lazily so an older state file still loads.
- **A healthy lane says nothing.** `HEARTBEAT_SECONDS` is 1800 and the ping only fires when a
  stream is actually stale; stall and recovery alerts already cover the failure case. A
  per-minute "lane alive" is a notification per minute that proves nothing the digest does
  not.
- **Gate the digest on the session, not just the alarm.** `soak = "soak" in active["id"]` →
  drop `unsent` and keep writing the transcript. The transcript is the proof the lane works;
  the phone does not need the audio of a video someone left playing.
- **Classify junk by vocabulary, not position.** Strip bracketed and parenthesised tags, drop
  punctuation, and treat a line as filler when *every* remaining word is in a stoplist
  (`thanks`, `watching`, `subscribe`, `like`, `link`, `description`, `music`, …). An anchored
  regex only catches filler at the start of a line, so
  "Thank you for watching. If you enjoyed this video, please subscribe and like it." passes
  straight through to the user.
- **Normalise state on load; `setdefault()` does not repair a type.** An older build wrote
  per-stream counters (`side_ts`, `silent_run`, `last_restart`, `last_nonsilent`) as scalars,
  so `state["silent_run"][side]` raised `TypeError: 'float' object is not subscriptable` every
  loop — and the exception handler reported it every loop, i.e. the error path became the
  spam. On load, replace any non-dict with `{side: default for side in ("q_", "m_")}`.

Edit a running daemon this way: patch → `python3 -m py_compile hear_daemon.py` → import the
module in a throwaway script and unit-test the pure helpers (`is_junk`, state repair) →
`launchctl kickstart -k gui/$(id -u)/com.hermes.hear-daemon` → read `~/hear/daemon.heartbeat`.
`state = spawn scheduled` is not "running"; confirm with `state = running` plus a fresh
heartbeat timestamp.

## Use the user's cloned voice for test audio

Never test with `say -v Samantha`: it is audible on his machine and he has said not to do
that. Render on the mini with the cloned voice (`127.0.0.1:8881/v1/audio/speech`, voice
`max`, model `v5-ft`, refs on the 4TB), copy the wavs to `/tmp/hear_tts_local/`, and inject
them with the silent harness. Verify the file-to-sentence mapping by transcribing each file
first; render batches get reordered and an off-by-one mapping looks like a daemon bug.

## Proof gate

```
cd ~/.hermes/scripts
python3 test_hear_filters.py                        # 28 checks
python3 hear_soak_silent.py --dry                   # plan, no audio
python3 hear_soak_silent.py /tmp/hear_tts_local     # 13 lines + daemon/whisper SIGKILL
```

A copy of the suite lives at `scripts/test_hear_filters.py` inside this skill; the working
copy under `~/.hermes/scripts/` has been pruned by cleanup before, so restore from here
rather than rewriting it.

Pass means: line count == expected, every expected sentence present, no whisper filler,
near-duplicate pairs written once, both processes back up. Expect daemon restart ~4 s and
whisper restart ~2.5 s.

## Not proven by the soak

Capture restart on real hardware, and the Terminal window-reuse path firing. Both need real
speech through the tap; say so instead of implying the lane is fully validated.

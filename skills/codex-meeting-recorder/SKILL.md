---
name: "codex-meeting-recorder"
description: "Use when capturing or transcribing audio on a Mac."
---

# Codex Meeting Recorder

Record and live-transcribe a meeting from the current workspace. The default v2 path streams macOS system audio and microphone audio to OpenAI Realtime transcription, writes transcript text as it arrives, shows a minimal live preview, and leaves the transcript files in the workspace for Codex to answer questions during or after the meeting.

## Max / Hermes Local Setup Notes

On Max's Hermes setup, the OpenAI key is normally available through Doppler, not necessarily the raw shell environment. The durable local wrapper is installed at `~/.local/bin/record-meeting` and should be preferred for real meetings:

```bash
record-meeting start
record-meeting open
record-meeting status
record-meeting stop
```

For real live capture on Max's Mac, launch `record-meeting start` from a real Apple Terminal window, not from a Hermes/Codex tool shell. macOS TCC can attribute Screen/System Audio Recording permission to a different parent app/process even when Terminal itself is enabled.

Use direct `recorderctl.py` commands mainly for debugging:

```bash
doppler run --project api_keys --config dev -- python3 ~/.hermes/skills/codex-meeting-recorder/scripts/recorderctl.py status --workspace .
doppler run --project api_keys --config dev -- python3 ~/.hermes/skills/codex-meeting-recorder/scripts/recorderctl.py start --workspace .
python3 ~/.hermes/skills/codex-meeting-recorder/scripts/recorderctl.py stop --workspace .
```

Privacy rule: offer recording/transcription when relevant, but never start recording automatically. Get explicit approval because meeting audio leaves the machine for OpenAI Realtime transcription.

If installing or verifying the skill, use the smoke-test notes in `references/install-and-smoke-test.md`.

For Max's local wrapper command, TCC permission failure signatures, the Terminal-vs-Hermes permission distinction, sticky stop behavior, and the field-tested fallback transcription path, use `references/live-capture-permissions-and-wrapper.md`. For real meetings on Max's Mac, prefer launching `record-meeting start` from a real Apple Terminal window; Hermes/Codex tool execution can be a different macOS TCC permission context even when Terminal is enabled.

## Remote Mac Lane: Live Transcript Without OpenAI (SSH + local whisper.cpp)

Use when the audio lives on a *different* Mac (AirPods paired there, a browser playing there) and the text is wanted in the current chat or thread. No OpenAI key needed: capture on the target, transcribe locally with whisper.cpp.

```text
target Mac (GUI Terminal): systemhear stream-pcm --no-microphone
  | ffmpeg -f segment -segment_time 15 -> /tmp/hear/incoming/q_*.wav
  -> rsync/ssh back -> whisper-cli -m ggml-small.bin -> transcript.txt (HHMMSS  text)
```

1. **Pick the source before recording, one question, no guessing.** "What I hear" = what the Mac *plays* -> system audio (ScreenCaptureKit, mic disabled). "Someone talking in the room" = mic via `avfoundation -i :0`. They are different pipelines; mic capture is the wrong tap for remote/interviewer audio even when AirPods are the default input device. Mic capture also forces AirPods into HFP call mode (low-quality audio for the user); system-audio capture leaves playback untouched, so prefer it when in doubt.
2. **Never trust SSH-spawned capture.** From `sshd`, `ffmpeg -f avfoundation` fails with `Error opening input: Input/output error`, and when it does open it writes pure digital silence (`volumedetect` mean and max both `-91.0 dB`). Reason: mic/screen permission is granted to the *GUI app* context, not to sshd, and sshd children get no consent prompt. Verify every candidate tap by level before declaring it live.
3. **Run capture inside the logged-in user's Terminal via Apple Events.** Two hops: ssh as any admin account, then `ssh <guiuser>@127.0.0.1` (key auth) and `osascript -e 'tell application "Terminal" to do script "/tmp/capture.sh"'`. Apple Events issued from the SSH account's own session fail with `-10810` (Terminal is not in that login session); the same call as the GUI user reaches the running Terminal and the command executes with that app's TCC grants.
4. **System audio has no ffmpeg path.** `ffmpeg -f avfoundation` only lists inputs; there is no loopback without a virtual device such as BlackHole. Build the bundled Swift helper on the target instead (full Xcode required):

```bash
swiftc -O -parse-as-library -target arm64-apple-macos15.0 Sources/CodexMeetingRecorder/main.swift \
  -o ~/bin/systemhear -framework ScreenCaptureKit -framework AVFoundation \
  -framework CoreMedia -framework CoreGraphics
```

Two build gates: `-parse-as-library` (the file has top-level code plus `@main`), and target >= macOS 15 (`.microphone` stream output type is macOS 15+). `stream-pcm` then emits 24 kHz mono s16le on stdout.
5. **Rolling chunks + local ASR.** Pipe PCM into `ffmpeg -f s16le -ar 24000 -ac 1 -i - -ac 1 -ar 16000 -f segment -segment_time 15 -strftime 1 /tmp/hear/incoming/q_%Y%m%d_%H%M%S.wav`, launched with `nohup` from Terminal so it outlives the tab, with a companion loop deleting chunks older than a few minutes. Poll with rsync on the host that owns the whisper model and append `timestamp  text` lines to one transcript file. Expect ~20-35 s speech-to-text lag; do not shorten chunks below ~10 s or accuracy drops on clipped words.
6. **Filter silence and hallucination.** Skip chunks under about `-60 dB`; whisper emits junk on near-silence (`you`, `Thank you.`, `(sizzling)`, bracketed noise). A regex filter on those tokens keeps the transcript clean.
7. **Prove it end to end with `say`** before the user relies on it: `say -v Samantha "Question one: ..."` on the target, then confirm the exact words appear in `transcript.txt`. A `-91.0 dB` probe means wrong tap or missing permission, not a quiet room.
8. **Never transcribe a chunk that is still being written, and never mark a chunk done before its text is stored.** A 15 s chunk at 16 kHz mono is ~480 KB, so a copy sitting at 256 KB or 470 KB is truncated; transcribing it returns a fragment or nothing, and marking it done first loses that speech permanently. Gate on "a newer chunk exists" (segment muxer only starts the next file when the previous closed) plus age > ~5 s, and add the filename to the state set only after a successful transcribe or a deliberate silence skip.
9. **Stitch across chunk boundaries before relaying a sentence.** A question that starts at second 13 arrives as two lines: `...That's a solid mix of regulated` / `and reliability-focused systems. In Python, what's your typical layout?`. Join adjacent stamps when the earlier one ends mid-clause (no terminal punctuation, trailing conjunction/article), then paste the whole question. Pasting the truncated half once cost the user a re-ask mid-interview.
10. **A passive poller does not put text in chat — push it from cron instead.** A file-write loop reaches the user only when this agent reads it in a turn, so never end a turn with "go ahead, I'll paste it" while nothing is reading. Wire a `no_agent` cron job (every 1 min; `script` = host-side drain+transcribe+print, `deliver` = the user's chat id): stdout is delivered verbatim and empty stdout sends nothing, so the lane stays quiet when there is nothing new and the user gets text with no turn from them. Keep `scripts/hear_poller.py --once` as the in-turn fallback for draining a backlog while the conversation is live.
11. **Answer "will it hear my typing / rain / background?" with the mechanism, not a promise.** A system-audio tap with `--no-microphone` samples no microphone at all, so room noise physically cannot enter the signal; proof is `max_volume: -91.0 dB` on chunks taken while nothing plays. State the one real leak: any sound the Mac itself plays (notification dings in particular) is in the capture.
12. **When both sides matter, capture two tracks — never one mixed stream.** Far side stays the ScreenCaptureKit system tap (`q_*` chunks); near side is your own voice from `ffmpeg -f avfoundation -i :0` in the GUI Terminal (`m_*` chunks, 8–15 s segments). Mixing them makes overlapping speech unreadable and destroys speaker labels, so keep the files separate and tag lines `[OTHER]` / `[YOU]` at transcribe time. Verify each channel by level before trusting it: the helper's own `stream-pcm --no-system-audio` mic output came back fully silent (-91.0 dB) on Max's target while avfoundation on the same Mac, same session, captured real audio (-24.6 dB) — the mic stream output is not a substitute for avfoundation. Capturing the AirPods mic forces HFP (degraded playback); that costs nothing when a browser call already uses that mic, otherwise prefer a USB or iPhone-continuity mic for the near side.
13. **A running capture can be blind — alert on silence, not just on missing files.** Chunks keep arriving after the audio device disappears (AirPods disconnect), all of them digital silence, so "chunks are landing" proves nothing. Count consecutive chunks below about `-70 dB` and shout at ~8 (a minute of 8 s chunks, two of 15 s); confirm the cause with `system_profiler SPAudioDataType` (no audio device at all) and `system_profiler SPBluetoothDataType` ("Not Connected") before blaming the pipe. Chunk-file staleness alerts alone miss this case.
14. **Prove a cron delivery from the engine record, not from the run notice.** A `no_agent` job whose script printed nothing reports `ok` with output suppressed, and `jobs.json last_status = ok` says nothing about delivery. Read `~/.hermes/cron/executions.db` for the job and require `delivery_outcome = delivered` (`suppressed` means the script was silent). Prove the lane once by appending a labelled TEST line to the transcript, firing the job, and checking that row before telling the user text will arrive on its own.

15. **Gate silence BEFORE ASR, per stream, with different rules.** A far side with nothing playing legitimately measures `-91 dB`, so silence there is normal — but whisper still invents text on it (`Thanks for watching`, `you`). Skip any window under about `-70 dB` for the far side without alerting. For the mic, near `-85 dB` means the device is gone, so alert instead of skipping. Never apply one silence rule to both tracks.
16. **Serve whisper once; do not spawn per chunk.** `whisper-server -m ggml-small.bin --port 8787 -t 4` answers `POST /inference` (multipart `file`, optional `prompt`) in ~0.44 s for a 16 s window, against 1.2-1.4 s plus model load for a fresh `whisper-cli`. Keep it under launchd `KeepAlive` so a crash cannot silently end ASR. Tested `ggml-medium.en` on the same audio: 2.7-3.0 s with no accuracy gain, so small stays.
17. **Stitch with one overlapping segment, not with string heuristics.** Prepend the previous window's last segment to the current window, transcribe the join, then subtract the previous transcript with `difflib.SequenceMatcher` longest-match and keep only the tail. Fixed 8 s cuts otherwise split questions mid-clause; naive joining duplicates the overlap. Prove with a sentence that crosses a boundary and check for no repeated prefix and no missing words.
18. **Supervise the capture, and make the start script idempotent.** Two traps proved expensive: `pkill` from the admin SSH account cannot signal processes owned by the GUI user (`stop` silently does nothing), and a restart loop that reruns while its own check is stale spawns duplicate writers — each passing `-strftime` chunks with interleaved timestamps, so far-side audio is transcribed twice. Fixes: signal as the GUI user (`ssh gui@127.0.0.1 'pkill -f hear_sys'`), exit early if a chunk arrived in the last 20 s, keep a PID file, and never `rm` chunks on start. Also log ffmpeg's stderr to a file: when the segment process dies the tap gets SIGPIPE and prints only `pcm_stream_finished`, which looks like a normal stop.
19. **`pcm_stream_finished` means the process was signalled, nothing else.** That helper blocks on a signal box; if it reports finished and you did not stop it, something killed it or its pipe reader exited. Check the ffmpeg log and the pkill patterns before blaming ScreenCaptureKit or permissions.
20. **Session scope + heartbeat make silence unambiguous.** With no session the lane writes to one always-on transcript and stays quiet; inside a session it writes `~/hear/sessions/<id>/transcript.txt` and posts a `· lane alive HH:MM` line every minute, so no message means the lane is dead rather than the room being quiet. Sessions also carry per-stream stall alerts, because a healthy far side otherwise hides a dead mic completely.

Production wiring on Max's mini (2026-11): `~/.hermes/scripts/hear_ctl.sh {start [label]|stop|preflight|status}` plus launchd agents `com.hermes.hear-daemon` and `com.hermes.whisper-server`. `start` refuses without a fresh `preflight.ok`, and preflight plays three plain words on the target, requires them in the transcript, sends a Telegram proof and reports mic chunk count — run it before every real call, never during one.

Static ffmpeg for a target Mac without brew: `https://www.osxexperts.net/ffmpeg7arm.zip` (the old evermeet.cx `getrelease` endpoint now answers `410 API endpoint removed`). Unzip into `~/bin/ffmpeg`, no sudo needed.

Full command sequence, TCC signatures, and teardown: `references/remote-mac-live-transcription.md`. Re-runnable helpers: `scripts/remote_hear_start.sh` (target side; env `CHUNK` seconds and `MIC=0|1` select one-sided vs two-sided capture), `scripts/hear_push.py` (host side, the cron entry point: rsync, transcribe `q_`/`m_` chunks, label `[OTHER]`/`[YOU]`, append to the transcript, print only new lines, alert on a silent lane), and `scripts/hear_poller.py` (older pull-only loop; `--once` drains the backlog inside a turn).

## Requirements

- macOS 15 or newer.
- Xcode command line tools with Swift.
- `OPENAI_API_KEY` available when live transcription starts.
- `websocket-client` available to the realtime worker. If missing, the controller can use `uv run --with websocket-client` automatically when `uv` is installed.
- Python OpenAI SDK available only when using the legacy finished-file transcriber. If missing, the controller can use `uv run --with openai` automatically when `uv` is installed.
- First recording may prompt for Screen Recording and Microphone permissions. If macOS grants permission but capture fails, ask the user to restart Codex/Terminal and retry. On Max's setup, a zero-byte transcript plus `Screen Recording permission is required for system audio` or `The user declined TCCs for application, window, display capture` means the OpenAI path may still be fine; repair macOS Privacy & Security permissions before debugging API/transcription code.
- Start commands should be run outside Codex's command sandbox when available, because the live status page binds a localhost port and macOS permissions may need direct process access.

## Output Layout

Use a workspace-local folder:

```text
recordings/
  YYYY-MM-DD-HHMMSS/
    recording.mp4
    live_transcript.txt
    formatted_transcript.md
    metadata.json
    recorder.log
    audio-capture.log
    status-server.log
```

In v2, `live_transcript.txt` is the canonical live text stream. The preview reads this file and renders only the transcript text plus a blinking cursor while transcription is active. Codex should also use this file as the source of truth when answering questions during the meeting.

When the meeting stops gracefully, the controller writes `formatted_transcript.md` from the live stream for future reading and final summarization. If stop was sticky and the `record-meeting stop` wrapper had to force-stop recorded PIDs, `formatted_transcript.md` may be absent; in that case use `live_transcript.txt` as the source of truth. Treat `formatted_transcript.md` as a post-meeting artifact, not a live source.

The legacy `recording.mp4` and `scripts/transcription.py` path remains available for finished-file transcription, but the default start command uses realtime transcription.

While transcription is active, the controller starts a localhost preview page and stores its URL in `recordings/.current-recording.json`.

For debugging only, `start --save-events` writes `transcript_events.jsonl`, and `start --save-raw-audio` writes `input_audio.pcm`. Do not enable raw audio for ordinary meetings because PCM grows quickly.

## Commands

Set the skill path if needed:

```bash
export CODEX_MEETING_RECORDER_SKILL="/path/to/codex-meeting-recorder"
```

Start live transcription:

```bash
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" start --workspace .
```

After start, immediately open the returned `status_url` in Codex's in-app browser/preview, then share the URL with the user. When using the in-app browser, explicitly set browser visibility to true before navigating to the URL. The preview is intentionally minimal: a white page with transcribed text and a subtle blinking cursor while transcription is live.

Stop live transcription:

```bash
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" stop --workspace .
```

During a meeting, answer questions by reading the current transcript file from the active state:

```bash
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" status --workspace .
```

Then read or search the `transcript_file` path from the returned JSON. Prefer the file over the preview server as the source of truth.

Optional realtime settings:

```bash
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" start --workspace . --delay minimal
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" start --workspace . --no-system-audio
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" start --workspace . --save-events
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" start --workspace . --backend local-nemotron
```

`local-nemotron` is a placeholder adapter boundary for future local streaming ASR and intentionally exits until that backend is implemented.

Legacy stop-and-transcribe for an MP4 recording:

```bash
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" stop --workspace . --transcribe
```

The `--transcribe` path invokes this skill's bundled transcription helper:

```bash
"$CODEX_MEETING_RECORDER_SKILL/scripts/transcription.py"
```

If the caller's Python environment is missing the OpenAI SDK, the controller may fall back to `uv run --with openai`.

Check status:

```bash
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" status --workspace .
```

Serve only the live status page, usually for debugging:

```bash
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" serve-status --workspace . --port 47832
```

Transcribe the latest stopped recording:

```bash
python3 "$CODEX_MEETING_RECORDER_SKILL/scripts/recorderctl.py" transcribe --workspace .
```

## Workflow

1. Start live transcription when the user asks.
2. Immediately open the returned `status_url` in Codex's in-app browser/preview so the live transcript is visible without the user doing anything. For the in-app browser, explicitly set the browser visibility capability to true before navigation.
3. Return the `status_url` so the user can also open it manually if needed.
4. Leave the background realtime worker running until the user asks to stop.
5. If the user asks questions during the meeting, load or search the active `transcript_file`; do not build a separate preview API client.
6. Stop the worker with `recorderctl.py stop --workspace .`.
7. Read `formatted_transcript_file` when available, otherwise `transcript_file`, and provide concise meeting notes in the thread.

## Notes Style

Summarize with:

- Decisions
- Action items with owners when stated
- Open questions
- Key discussion points

Keep notes grounded in the transcript. If speaker labels are unavailable, do not invent them.

## Current Limitations

- v2 writes live transcript files, not a combined MP4, on the default realtime path. Separate system/microphone tracks are a future improvement.
- v2 uses `gpt-realtime-whisper` through `scripts/realtime_transcription.py`. The backend boundary is intentionally small so a local streaming ASR backend, such as Nemotron via NeMo/Riva, can be added later.
- ScreenCaptureKit permission prompts are controlled by macOS.
- The realtime worker uses `caffeinate` while capture is active because ScreenCaptureKit can fail to enumerate displays when the display is asleep.
- A small local silence gate avoids sending empty audio commits during quiet moments.
- Raw Realtime events and raw PCM audio are debug-only opt-ins, not normal meeting outputs.
- The Swift helper still supports the legacy MP4 recording mode, but the realtime path uses `stream-pcm` to emit 24 kHz mono PCM for the Realtime API.

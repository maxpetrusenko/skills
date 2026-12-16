# Live capture permissions and Max wrapper

Session-derived notes from testing the recorder on Max's macOS setup.

## Working local wrapper

Max has a convenience wrapper installed at:

```bash
~/.local/bin/record-meeting
```

Common commands:

```bash
record-meeting start
record-meeting open
record-meeting status
record-meeting stop
```

Default workspace:

```text
~/Recordings/meetings
```

The wrapper starts transcription through Doppler when available:

```bash
doppler run --project api_keys --config dev -- python3 ~/.hermes/skills/codex-meeting-recorder/scripts/recorderctl.py start --workspace <workspace>
```

Use `record-meeting start <workspace>` when Max wants recordings in a project/client folder.

## Field-tested split: transcription works, live capture depends on TCC context

A synthetic `say` audio fixture transcribed successfully through OpenAI/Doppler after converting AIFF to MP3:

```bash
say -v Samantha -r 150 -o /tmp/hermes-recording-test.aiff "Hermes recording test. The weekly K P I summary includes revenue, gross margin, purchasing, and new customers. Banana lighthouse. End of test."
ffmpeg -y -i /tmp/hermes-recording-test.aiff /tmp/hermes-recording-test.mp3
doppler run --project api_keys --config dev -- python3 ~/.hermes/skills/codex-meeting-recorder/scripts/transcription.py /tmp/hermes-recording-test.mp3 --out ~/Recordings/meeting-recorder-test/manual-transcription-test.txt --language en
```

Expected transcript:

```text
Hermes recording test. The weekly KPI summary includes revenue, gross margin, purchasing, and new customers. Banana lighthouse. End of test.
```

This proves the OpenAI key/transcription path is good even if realtime capture fails.

## macOS permission failure signatures

Realtime capture can fail before any transcript is produced when macOS denies TCC permissions. Observed logs:

```text
Screen Recording permission is required for system audio. Grant it in System Settings, restart Codex/Terminal if macOS asks, then retry.
```

and:

```text
Codex Meeting Recorder failed: The user declined TCCs for application, window, display capture
```

The live status may show `active: false`, `running: false`, and zero-byte `live_transcript.txt`.

## Important Max-specific launch rule

Launching from Hermes/Codex tool execution can still fail TCC even when Terminal is enabled, because macOS attributes permission to the actual parent app/process. A later live test succeeded when the same wrapper was launched through real Apple Terminal, which already had `kTCCServiceScreenCapture` permission.

Successful live test:

```text
~/Recordings/meeting-recorder-terminal-test/recordings/2026-05-28-094626/
```

It captured system audio and wrote `live_transcript.txt`. The transcript was imperfect but usable.

For real meetings, tell Max to run this in Apple Terminal, not inside a Hermes tool shell:

```bash
record-meeting start
record-meeting open
# after the call
record-meeting stop
```

## Fix sequence

1. Open System Settings → Privacy & Security.
2. Enable Screen Recording / Screen & System Audio Recording for the app running the command: Terminal, Codex, Hermes, or the shell app shown there.
3. Confirm Microphone permission too.
4. Restart the app after enabling permission; macOS often requires a restart before ScreenCaptureKit sees the grant.
5. Retry from real Apple Terminal:

```bash
record-meeting start
record-meeting open
```

## Stop behavior pitfall

`recorderctl.py stop` may time out while the realtime worker keeps running. Max's `record-meeting stop` wrapper was patched to force-stop only the PIDs recorded for that workspace if the normal stop leaves them active. Future edits to recorder shutdown should preserve this safety property: only kill the PIDs from the workspace status JSON, never broad-match random Python/uv/audio processes.

A force-stop may leave only `live_transcript.txt` plus logs/metadata and may not produce `formatted_transcript.md`. If `formatted_transcript.md` is missing, summarize from `live_transcript.txt`; do not treat the missing formatted file as evidence that live capture failed.

## Meeting-time fallback

If permission repair is not possible before a real call, use the meeting platform's built-in recording/export, then transcribe the downloaded audio with `scripts/transcription.py` through Doppler. Do not burn the meeting debugging TCC if the client call is about to start.

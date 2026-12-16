# Remote Mac Live Transcription (SSH -> Terminal -> whisper.cpp)

Recipe for "transcribe what the Mac plays / what the mic hears" when that Mac is remote and the transcript belongs in the current chat. Field-tested on a headless Mac mini: SSH admin account `uniclaw` (uid 501), GUI console account `user` (uid 502), AirPods paired as default input and output.

## Topology rules

- The SSH account and the GUI account are usually **different users**. TCC grants belong to the GUI user's apps, so all capture must execute inside that login session.
- `ssh <guiuser>@127.0.0.1` normally works key-based from the admin account; that is enough to place commands in the GUI user's process tree, but **not** enough for permission — see the Terminal hop below.
- Confirm pairings and routing first: `system_profiler SPAudioDataType | grep -A4 AirPods` shows which device is `Default Input Device`.

## Permission failure signatures (all mean TCC, not hardware)

| Symptom | Meaning |
| --- | --- |
| `open_input: Input/output error` on `avfoundation -i :0` | sshd context is denied mic; no prompt is possible |
| capture succeeds, `volumedetect` mean and max both `-91.0 dB` | permission silently denied, zeros written |
| `osascript ... Terminal` -> `execution error -10810` | caller is not in the GUI login session |
| `screencapture: could not create image from display` | Screen Recording not granted to that process |

The fix is always the same: run the binary from the GUI user's **Terminal.app**, which already holds the grants, via Apple Events.

```bash
ssh admin@TARGET 'ssh -o BatchMode=yes guiuser@127.0.0.1 \
  "osascript -e \"tell application \\\"Terminal\\\" to do script \\\"/tmp/capture.sh\\\"\""'
```

`do script` opens/focuses a Terminal window on the target — expected, not an error.

## Capture script: system audio (what the Mac plays)

```bash
#!/bin/bash
ONE=/bin/bash
mkdir -p /tmp/hear/incoming
pkill -f "systemhear stream-pcm" 2>/dev/null; sleep 1
nohup bash -c '/Users/<admin>/bin/systemhear stream-pcm --no-microphone 2>/tmp/hear/stream.err \
  | /Users/<admin>/bin/ffmpeg -hide_banner -loglevel error -f s16le -ar 24000 -ac 1 -i - \
    -ac 1 -ar 16000 -f segment -segment_time 15 -reset_timestamps 1 \
    -strftime 1 /tmp/hear/incoming/q_%Y%m%d_%H%M%S.wav' >/dev/null 2>&1 &
nohup bash -c 'while true; do find /tmp/hear/incoming -name "*.wav" -mmin +3 -delete; sleep 60; done' >/dev/null 2>&1 &
```

- `stream-pcm` prints `pcm_stream_started` / `pcm_stream_finished` on stderr; both lines plus a growing file = healthy.
- 10 s of stream is ~470 KB raw (24 kHz mono s16le). A file of the right size but `-91 dB` means the tap is wrong, not that nobody spoke.
- Chunk size 15 s balances latency (~20-35 s end to end including ASR) against clipped words.

## Capture the mic instead (room audio)

Only when people are physically in the room; this drops the AirPods into HFP call mode and degrades what the user hears.

```bash
/Users/<admin>/bin/ffmpeg -f avfoundation -i ":0" -ac 1 -ar 16000 -t 15 -y /tmp/hear/incoming/q_$(date +%Y%m%d_%H%M%S).wav
```

Device index from `ffmpeg -f avfoundation -list_devices true -i ""` (this part works even when opening the device is denied). Loop it from the same Terminal hop.

## Host side

`scripts/hear_poller.py` in this skill: rsync the chunk directory, skip quiet files, transcribe with `whisper-cli -m ggml-small.bin -nt -l en`, append `stamp  text` lines, keep only the newest N local files. Run it as a normal background process on the machine holding the model.

Model choice: `ggml-small.bin` is the workable default for English interview speech; `base.en` is faster and noticeably worse on names and numbers.

## Teardown

```bash
ssh admin@TARGET 'pkill -f "systemhear stream-pcm"; pkill -f "ffmpeg.*segment"; rm -rf /tmp/hear/incoming'
```

Stop the local poller too, else it keeps rsyncing an empty directory.

## Reporting to the user

Paste each utterance as its own short line with the local time stamp, no commentary, newest last — the user copies them straight into whatever they are doing. Do not summarize while capture is live; the value is verbatim question text, and a paraphrase is unusable.

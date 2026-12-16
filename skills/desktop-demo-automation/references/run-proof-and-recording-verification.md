# Run proof, deploy proof, and recording verification

Use when you must answer "did the demo actually run, and is there a usable recording" — after a
run, before handing a take to Max, or when auditing another agent's work on the pipeline.

## Four artifacts that are constantly confused

| Artifact | Proves | Does NOT prove |
|---|---|---|
| TTS prerender log (`lines OK`, `bad=0`, cached wavs) | narration audio was generated | that the app was ever driven |
| AX/screenshot dumps | windows were readable at that instant | that any action was performed |
| Execution log with per-action OK lines | those actions ran, at those timestamps | that a video exists |
| `video.mp4` + audio stream | a screen was recorded | that the automation was on screen |

Never upgrade one row into the next in a report. Name the row you actually have.

## Run proof chain

```sh
# on the demo host, as the GUI user
ls -lt ~/Documents/<demo>/out | head -15         # newest first; the run's own log must be here
grep -nE '^(LOG|exec >>)' tests/<entry>.sh        # where the script writes; if it is absent the script died before that line
ls -l out/*.done out/*/*.timeline.jsonl out/*.mov 2>/dev/null
```

- The wrapper usually writes `out/<script>.done` at the end; the entry script opens `out/<name>.log`
  near the top. Missing log = the guard or an early `cd`/dependency check failed; missing `.done`
  with a log present = the run started and died mid-way, and the log tail says where.
- A polling wrapper (`wait for '<marker>' in log; then run the real script`) hides its failure: it
  echoes to the terminal, which no one keeps. Make the poll write to its own file if the run matters.
- Compare the file's mtime against the window you care about before quoting it — a stale log from an
  earlier run passes every content grep.

## Deploy proof (before blaming the code)

```sh
sha256sum act.py planner.py recguard.py tests/<entry>.sh        # local
ssh <user>@<host> 'cd ~/Documents/<demo> && sha256sum act.py planner.py recguard.py tests/<entry>.sh'
cat <host>:~/Documents/<demo>/REV                              # revision marker written by the deploy script
```

- Hash-mismatch means the bug may be in the deploy, not the code; hash-equal means stop reading the
  diff and look at runtime state (permissions, blockers, processes).
- Files the run path depends on that are NOT in git are the real risk: an untracked entry script,
  waiter, prerender or fetch helper means the pipeline lives on one machine's disk. Commit them.
- A deploy interrupted mid-`rsync` leaves a partially written tree, so the next run fails in a way
  no log explains. Re-run the deploy to completion and confirm `REV` before diagnosing anything else.

## TaskRecorder / Mercor take verification

Takes land in `~/Library/Application Support/TaskRecorder/recordings/recording_<epoch>/`, and a
finished or abandoned take often ends up in `~/.Trash/recording_<epoch>/`. Search both, and search
the other GUI account's home too — the recorder belongs to whoever was logged in.

Per take, read-only:

```sh
ffprobe -v error -show_entries format=duration,size,format_name \
        -show_entries stream=codec_type,codec_name,width,height,r_frame_rate \
        -of default=nw=1 video.mp4

cat metadata.json                     # start/end epochs, duration, app list
wc -l input.jsonl processes.jsonl; ls -l frames.jsonl / screenshots/
```

- **No `video.mp4`, or a 0-byte `frames.jsonl`, or an empty screenshots dir = the capture failed.**
  The metadata still reports a duration, which is why metadata alone must never be quoted as proof.
- **A valid container is not a valid take.** 1080p + AAC + a plausible duration says the encoder
  worked; it says nothing about what was on screen.
- `processes.jsonl` is the only cheap way to tell whether the automation was inside that take
  (`grep -c 'act\.py\|demo_daemon' processes.jsonl` > 0). Zero means a human was driving, whatever
  the recording is called.
- Nominal 60 fps with a much lower average means the encoder dropped frames under load — note it,
  it is a real quality defect for a take that will be reviewed.
- Never replay, upload, or open a take's contents; names, sizes, durations and stream metadata are
  enough to report on, and the contents are Max's (or a client's) private work.

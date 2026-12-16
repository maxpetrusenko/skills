# Scripted demo of a native app (clicks + narration + capture)

The rehearsal/demo cut is an MP4 of a real app driven by a script. It is not the graded take
(see the SKILL.md rule: a demo's automation never drives a submitted recording).

## Tool fit — check the domain before adopting a demo framework

| Tool | Drives | Verdict for a native task |
|---|---|---|
| Argo, DemoMotion, demo.dev | Playwright / Chromium pages | cannot see FileMaker, Numbers or Finder — wrong class |
| demo-video-recorder | terminal and scripts | no window automation |
| cua-driver (`call` CLI or loopback bridge) | any macOS app with an AX tree | the driver |
| `ffmpeg -f avfoundation`, kinrec, Glide | the display | the capture |

Narrated-demo products are browser products. For a desktop app the equivalent is an on-host script
that clicks real accessibility elements while a screen recorder runs.

## Architecture that worked

```
scenes.json      the printed script as data: per scene {id, say, steps:[...]}
runner.py        executes steps through cua-driver, one op per step
actions.jsonl    {t, op, target, result} per action — the narration alignment source
shots/           checkpoint PNG per scene, for verification without re-recording
```

Ops worth having: `activate`, `minimize`, `launch`, `click_ax {name, role, nth}`, `click_xy`,
`type`, `key {keys|key}`, `wait`, `shot {name}`, `note {text}`. `note` marks narration beat
boundaries in the same timeline as the clicks.

- Resolve the target window per step (`list_windows` → app, titled, on-screen) instead of pinning a
  `window_id` for the whole run: dialogs and new documents get new ids mid-flow.
- Do not abort the run on a failed click. Log it, take a `fail_NNN.png` checkpoint, continue; then
  read the checkpoints and fix the scene file. A blind 100-step script fails somewhere and you want
the whole picture from one execution.
- Prefer keyboard shortcuts where the printed script names one (`shift+cmd+d`, `cmd+l`, `cmd+b`,
  `shift+cmd+s`): they are stable across versions and dialogs, while menu-item labels are not.

## Capture

```bash
ffmpeg -f avfoundation -capture_cursor 1 -framerate 30 -i "0:none" -pix_fmt yuv420p take.mp4
```

- List devices first; the display index is machine-specific (`"[0] Capture screen 0"` here).
- `kinrec record --click-highlight -o demo.mp4 --mic` records the same display with a cursor ring
  and a yellow click ripple already baked in — cheaper than running a separate overlay app.
- Start the recorder before the runner and stop it after the last scene; the runner's `actions.jsonl`
  clock and the container's start time are the two anchors narration needs.

## Cursor and click effects (open source)

Recorder-side: kinrec (`--click-highlight`), Glide, Screenize, ScreenBoom, Reframed — all add
smoothed cursor paths, ripples or auto-zoom at export.
Live overlay only: mac-mouse-highlighter (circle/spotlight/ring plus ripple, colour flash or bounce).

Ripple effects are either a click-through overlay window spawned by a CGEventTap, or post-export
re-rendering from stored click timestamps. Both are honest for a demo cut and wrong for a take:
the take's claim is that a person did the work on camera, and a re-rendered cursor breaks that claim.

## Prove one beat before scripting the twenty-minute pass

Automating a long script is a pipeline rehearsal, not a run: capture, pointer, click target, TTS and
alignment can each fail independently, and a 20-minute take only tells you that *something* broke.
Take the first scene on its own end to end — activate the app, one real action, its narration line,
muxed into a finished MP4 — and verify it with probes before writing scene two.

A single-beat take is worth 12 s of video and proves all of it: the pointer arrives (`mouse.py` path
runs, no exception), the click lands (a `probe` step counts the app's on-screen windows before and
after), the recorder captured the cursor (`-capture_cursor 1`), and the audio sits where the action
happens. Fixing a broken pointer or a silent TTS here costs minutes; discovering it after the full
script costs the whole run.

- Add a `probe` op to the runner (`{"op":"probe","app":"…"}` → count on-screen windows) even though
  nothing in the script needs it: it is the only in-band proof that a click had its intended effect.
- Pre-roll the recorder ~2 s before the first step so frame 0 is a clean desktop, and `chmod 644` the
  output from inside the GUI session or the SSH side cannot pull it.
- Clear your own debris first. Each rehearsal leaves Terminal windows stacked behind the app and they
  fill the frame; close them and relaunch only the one `.command` a take needs.

## Narration alignment and mux

```bash
# rehearsal voice, local, no network: aiff → m4a for the muxer
say -v Alex -r 175 -o nar_line.aiff "<the printed line>"
ffmpeg -y -i nar_line.aiff -ar 44100 -ac 1 nar_line.m4a

# lay it under the capture at the action's own offset (ms), then pad so -shortest keeps the video
ffmpeg -y -i take_raw.mp4 -i nar_line.m4a \
  -filter_complex "[1:a]adelay=1900|1900,apad[a]" -map 0:v -map "[a]" -shortest \
  -c:v copy take.mp4
```

- The delay is `action_time - recording_start`, both from the runner log; never re-time by listening.
- `-c:v copy` keeps the capture untouched; only audio is filtered.
- One file per line and one `adelay` per line keeps long scripts diffable; a single mixed track makes
  every later timing fix a re-render.

## Worked example: FileMaker Launch Center

Clicking the **Blank** tile only selects it — the right-hand details pane then exposes a **Create**
button that actually builds the database. Scripting "Create, then Blank" as the end of the scene
leaves you on a template picker with no document open, and the next scene's window lookup finds
nothing. Walk the flow to the point where a real window with a document title exists before writing
the following scene.

---
name: ax-navigated-demo-automation
description: Use when recording a narrated demo of a native macOS app.
---

# AX-navigated narrated demos

## Narration voice

Narration must be Max's cloned voice, not Kokoro (he rejects `am_michael` as "not my voice"). Render beat lines through the F5-TTS service on the mini — skill `max-voice-clone-tts` — and feed those wavs into the beats instead of the Kokoro fetch.

## When to Use

- Max asks for a demo/screen recording of a native app (FileMaker, Numbers, a desktop client).
- A previous take is unwatchable: cursor teleports, no voice, cluttered desktop, wrong crop.
- A recorded expert task (Mercor/Odin) needs narration aligned to real actions.
- Not for browser flows — use browser automation there.

Known installs: `uniclaw` (bridges on 8791/8792, `/Users/Shared/odin/`), Max's main Mac
(`~/Movies/work-demo/`), Max's own cloned voice on the mini (F5, `127.0.0.1:8881`). Kokoro/Michael is disabled: never use it.

A demo is data, not improvisation: `plan.json` lists one beat per entry, each target named by its
accessibility role+name. Run it dry to resolve targets, then record. No screenshots, no model in the
loop, and a re-take is one command.

## Procedure

1. Write the beats as lines you would say out loud, each with the control it describes or clicks.
2. `python3 scripts/demo.py plan.json --app "<App>" --backend cua --dry` — every target must resolve.
3. `python3 scripts/demo.py plan.json --app "<App>" --backend cua --record` — records, crops to the
   app window, muxes narration, asserts audio is not silent, prints the output path.
4. Watch it. Fix beats in `plan.json` only; never hand-click a re-take.

Backends: `cua` (cua-driver AX tree; works when System Events is not authorised) and `osascript`
(System Events; needs the Automation grant). Prefer `cua`.

### Grants: drive from Terminal, not from the agent's own shell

`osascript` against System Events from the agent shell fails with `-1743 Not authorized to send Apple
events`, and screen capture returns nothing. TCC grants belong to the parent app, so write a
`.command`, `chmod 755` it, and `open -a Terminal <file>`, then read the report file it writes.
Terminal already holds Automation + Screen Recording, so the identical script works unmodified.
Every GUI-driving run in this skill takes that shape.

## Non-obvious rules that decide success

- Minimized window = empty AX tree. `bring_to_front` does not un-minimize it; call
  `invoke_menu {pid, window_id, path:["Window","<exact title>"]}` first, then re-list windows.
- `list_windows` is the readiness probe. `is_on_screen: false` means AX will return nothing — fix
  that before blaming the runner.
- Element geometry is `frame: {x,y,w,h}`; window geometry is `bounds: {x,y,width,height}`. Accept both.
- ffmpeg device 0 is usually the FaceTime camera. Resolve the `Capture screen N` index by name or the
  take records a camera view and macOS drops a permission dialog over the app.
- `-capture_cursor 1` is required for a visible pointer. A path walked through one driver call per
  point costs ~180 ms per point — stream points through a compiled mover instead (scripts/ here).
- cua-driver's animated agent cursor is not captured by avfoundation. Use the real pointer for video.
- Voice: ONLY Max's clone (mini `127.0.0.1:8881`, `--tts max`, the default). Kokoro/Michael is forbidden (Max, 2026-11-01); if the voice service is down, run silent and report.
- (legacy note) Kokoro on the mini (`127.0.0.1:8880`) existed; Cartesia was the paid fallback;
  ElevenLabs is not available here. Kokoro binds to loopback, so a remote demo box gets clips
  generated on the mini and copied over (`--clips <dir>`).
- Kokoro cannot be taught a voice: it is 54 fixed speaker embeddings and its API takes a voice id,
  never reference audio. When the user wants their own voice, that is a cloning engine, not Kokoro —
  see `references/voice-cloning.md`.
- "No voice" is almost always the mix: `loudnorm=I=-16:TP=-1.5:LRA=11` per line, `amix normalize=0`,
  `aresample=48000`, and a volumedetect assertion that fails the take below -30 dB.
- One driver at a time. Take the lock, export the owner, release on exit: two runners plus a human
  clicking put a stray character into a live database's table name. A second driver waits.
- Live/hosted databases are read-only. Leave dialogs with Escape, and expect the file's startup
  plugins to fire (custom dialogs, plugin error alerts) on open — clear those off-camera or demo a
  local sandbox file instead.
- Record the window on the primary display and crop from global coordinates. On a second display the
  window sits at negative x, and its position is not the capture's pixel origin
  (`local = x - display_origin_x`).
- Other apps' banners and dialogs are occlusion in the take. Move the window to the primary display
  and crop tight, or enable Do Not Disturb, before the camera starts.
- A silent take looks like mean volume near -35 dB with a 0 dB peak and a zero-crossing rate around
  0.003 — clicks on silence. Real speech sits near 0.05-0.10. Check ZCR before blaming the mix.
- Never concatenate AppleScript lists into one string: `(position of w as string) & ...` collapses to
  `80140`. Read one field per query, or assemble from `item 1 of` / `item 2 of` with a delimiter.
- Clear the desktop before recording. Windows the automation opened are occlusion noise.

## Scripts

- `scripts/demo.py` — plan-first runner (backends, TTS, record, crop, audio assert).
- `scripts/record_ref.command` — 3 x 60 s voice-reference recorder (48 kHz mono, level check per take).
- `scripts/miccheck.command` — 12 s mic sanity capture; run it before blaming a silent take.
- `scripts/smooth_move.swift` — streams `x y` points on stdin, posts real mouseMoved at ~80 Hz.
- `scripts/glide.swift` — single-hop spring glide + optional click; args `<x> <y> <ms> <dwell> <click>`.

Depth: `references/voice-cloning.md` (which engine can learn a voice, reference-audio spec),
`references/action-map-narration.md` (timing beats to clips through an action map, blocker pre-clear).

Build either mover once: `swiftc -O smooth_move.swift -o smooth_move` (events post under the caller's
grants, so build and run from the same session).

## Verification gates

- Dry run: all targets resolve, printed coordinates sit inside the app window.
- Take: ffprobe shows video + audio, mean volume above -30 dB and zero-crossing rate in the speech
  range (a loud-looking file with ZCR <0.01 is silence plus clicks), and a sampled frame per beat
  looks like what the narration claims.
- Numeric probes beat vision on state questions: sample a pixel inside the window body across
  timestamps to prove a minimize instead of asking a model to look.

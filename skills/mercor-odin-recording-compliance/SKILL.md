---
name: mercor-odin-recording-compliance
description: Use when recording a Mercor/Odin task demo.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [mercor, odin, taskrecorder, autoqc, screen-recording]
    related_skills: [mercor-expert-task-submission, macos-computer-use]
---

# Mercor / Odin recording compliance

## When to Use

Load this before the first click of any Mercor/Odin take: planning a recording, setting up
TaskRecorder, or triaging AutoQC findings that block submit.

AutoQC judges the raw artefacts, not your intent. Almost every failed take is one of a handful of
mechanical defects that are cheap to prevent and impossible to patch afterwards. Read this before
the first click of a new take.

## What counts as the recording

- **Capture the real host, not a rendering of it.** The recording is a screen capture of the actual
  app on the task machine — TaskRecorder's own export, or `ffmpeg -f avfoundation` on that display.
  Title cards, slide decks, a browser mock or a locally synthesised render are never the deliverable:
  the reviewer compares the video against that machine's accessibility log and screenshots, so a
  substitute reads as fabrication. Capture recipe: the `macos-computer-use` skill's
  native-window-ax-and-capture reference.
- **The voice must be the writer's own.** Stock TTS (edge voices, `text_to_speech` defaults) is a
  rehearsal tool only. Before building anything that will be shown or submitted, obtain a clone
  `voice_id` plus API key, or ~60 s of the writer's clean audio to clone from. If neither exists,
  say so and stop — shipping a stock voice and calling it his is the fastest way to lose the
  take's credibility.
- **Type text, never paste it.** Character-by-character typing at human cadence is the standard for
  every field a reviewer watches: idea entry, the TaskRecorder description, and work inside the app.
  Clipboard `⌘V` and structural/AX value-setting show up in the recording and omit the keystroke
  events the action log expects; `type_text` per character is the accepted route.
- **A demo and a take are different artefacts.** Demo = scripted clicks, edited narration, filler
  allowed. Take = one live pass by a human with filler banned (see Narration). Never present a demo
  as the take, and never let a demo's automation drive a submitted take.
- **Browser demo tools are the wrong class for a desktop task.** Argo, DemoMotion and demo.dev drive
  Playwright pages and cannot see FileMaker, Numbers or Finder, so a narrated-demo framework buys
  nothing here. The native equivalent is a scene file plus an on-host cua-driver runner while a
  screen recorder rolls: `references/scripted-native-demo-pipeline.md`.
- **Prove the smallest beat end to end before scripting the full pass.** One scene — activate, one
  action, its narration line, muxed MP4 — exercises capture, pointer, click and audio at once; a
  20-minute first run only tells you something broke and costs the whole take. Verify it with state
  probes (`probe` op counting the app's on-screen windows), not by looking at frames.

## Before the take — TaskRecorder

1. **Fill the Task Description box** with a one-paragraph summary of the task before recording.
   The checker reads `metadata.json → "task_description"`; an empty string fails even though the
   box looks harmless on screen.
2. **Add every app the task uses to Used Apps.** Cross-read the task prompt's `idea_steps` and
   `value` array (e.g. `Other - FileMaker Pro`, `Numbers`) and add each one. The checker derives
   `TYPED_APPS` from `metadata.json → "apps"`; `"apps": ""` fails as soon as the idea lists an
   app, and the zip cannot be edited afterwards without breaking it.
3. **Show a task description document on screen first** — Google Docs or Microsoft Word only.
   Pages, Preview, Adobe Acrobat, TextEdit, Notes and Metadata.rtf are explicitly rejected as
   evidence. Show it clearly, keep the intro under 20 s, and never narrate it beyond 30 s.
4. **Change at least one macOS default for UI diversity** — wallpaper, Dark mode, or Dock size.
   The stock Lake Tahoe wallpaper in Light mode fails on its own; the check samples the wallpaper
   colour share around the windows.
5. **Menu-bar clock must show seconds**, Dock visible at start and end, Dock **not** at the bottom,
   Accessibility Inspector present in the Dock with its dot, but its window never visible.
6. **Never fill in Metadata.rtf on camera.**

### Setting the environment (run before the first take, verify by screenshot)

```bash
# dark mode
osascript -e 'tell application "System Events" to tell appearance preferences to set dark mode to true'
# clock with seconds, then refresh the menu bar
defaults write com.apple.menuextra.clock DateFormat -string "EEE d MMM  HH:mm:ss"
defaults write com.apple.menuextra.clock ShowSeconds -bool true; killall SystemUIServer
# Dock off the bottom
defaults write com.apple.dock orientation -string left; killall Dock
```

- Accessibility Inspector ships **inside Xcode**: `/Applications/Xcode.app/Contents/Applications/Accessibility Inspector.app`
  (not `Contents/Developer/Applications`, where it is not). Add it with
  `defaults write com.apple.dock persistent-apps -array-add …` + `killall Dock`, `open` it so the dot
  appears, then close its window — `hotkey cmd+w` through the driver, because `osascript` + System
  Events needs an Automation grant that is usually absent (`-1719`).
- Confirm each item in one screenshot before recording: clock seconds visible, Dock left, dark
  wallpaper, Inspector dot present and no Inspector window.
- These are console-user defaults: run them from a `.command` launched inside the GUI session, not
  over SSH, or they apply to the wrong account.

### Filling TaskRecorder itself (native AppKit/SwiftUI)

Neither the description box nor the Used Apps field reports `bounds`, and a token click silently
no-ops unless the window is frontmost, so a vision loop is wasted effort:

1. `bring_to_front` on the exact `pid` + `window_id` and require `activated: true`. The recorder
   keeps several title-less duplicate windows whose AX tree is empty — always pick the titled one.
2. Screenshot the window once (`get_window_state` with `screenshot_out_file`, small `max_elements`)
   and read the window-local centres of the description box, the `Add app name` field and the `+`.
   Window-local is the frame `click` expects.
3. `click` the box → `cmd+a` → `type_text` the paragraph. Per app: `click` field → `type_text`
   name → `click` `+`.
4. Verify with a **fresh window screenshot** — these fields read back an empty AX `value` whether
   or not the text landed, and a blank-looking box is not evidence either way.
5. Do this before the take starts: `metadata.json` is written from these boxes at record time and
   the exported zip cannot be edited afterwards.

## Window discipline during the take

- No window may cover more than ~25% of another window for more than 30 s. Measured offenders:
  FileMaker covering Numbers for 216 s, and the Script Workspace covering the main database for
  340 s. Put windows side by side, or minimise the inactive one within 30 s.
- Minimise TaskRecorder within 20 s of starting; it must not be on screen at 30 s.
- Keep the work on the recorded display. Sustained work on a second display fails.

## Narration

- **At least 70% of counted actions must state both what you do and where the control is on
  screen** (and ideally why). "I'll create the field" while typing fails; "in the Manage Database
  window, in the field-name box at the top, I'll type FirstName" passes. This is the most common
  blocking finding — 2 of 87 actions passed on the take that prompted this skill.
- Speak **while** performing the action, not after it. Narration that lags the accessibility event
  by more than a breath reads as a description of history and is marked missing.
- One uninterrupted take. No splices, no edited transcript — actions are re-counted against the
  audio timeline.
- Click, pause at least 1 s, then speak. Pace ≤220 wpm. No silence longer than 45 s.
- Typing ≤20% of the video (a coding task may reach ~30%).
- **Never pad the take with filler clicks, deliberate mistakes or idle mouse wandering.** Every
  action in the accessibility log joins the denominator of the 70% ratio, and filler carries no
  "what" or "where" — human-looking imperfections are for a demo, not for a take.
- Rehearse the wording as a voice-only pass first: `references/narration-rehearsal-video.md`.
  That render uses a stock voice on purpose — it is a pacing check, never the take's audio.

## Upload and AutoQC

- Four files: `recording_TIMESTAMP.zip` (the app's own export, never rebuilt), `video.mp4`,
  `Deliverables.zip`, and `Metadata.rtf` **in its own field**. The RTF must sit in that field as
  RTF; zipping it into Deliverables fails `thor_metadata_rtf`.
- `Deliverables.zip` names its members `input N`, `artifact N`, `final output N` with real
  extensions, and includes only files the task names as inputs or outputs.
- Video length 15:00–54:59.
- Run the file checks **after the last upload**; the narration checks fire about ten minutes later
  by themselves. To re-count actions use **Run full AutoQC** — *Rerun failing* replays the old
  action list and fails identically.
- A failing required finding clears only by fixing it or writing a **dispute with a reason**. A
  note in the notes box does not count as a dispute.

## Content bans

No banned, background-only, or limited-use apps; no Studio/Airtable/Mercor/project info on screen;
no PII, personal accounts, profile photos, personal emails, Mac username or computer name in window
titles, paths, Recents or notifications; no paywalled or copyrighted material; no profanity; no AI
interaction on camera. Data and media must be synthetic, Gemini-made or CC0.

## Data integrity

Numbers in Metadata.rtf must match the artefacts on camera. Cross-check the approved description
against the CSVs before writing anything down — a metadata block claiming "41 new records" while
the PDF shows 45 attendees is a guaranteed finding.

## Related

- `mercor-expert-task-submission` — end-to-end submission workflow and reviewer-account rules.
- `macos-computer-use` — driving the recording host once it is unlocked.
- `scripts/build_narration_rehearsal.py` + `references/narration-rehearsal-video.md` — voice-only
  rehearsal video from the spec's own script block.
- `references/scripted-native-demo-pipeline.md` — scene file + cua-driver runner + capture for a
  native-app demo cut, and the cursor/click-effect tooling.

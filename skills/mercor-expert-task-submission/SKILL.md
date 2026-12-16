---
name: mercor-expert-task-submission
description: Use when submitting a Mercor/Odin recorded expert task.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [mercor, odin, task-submission, recording, filemaker, deliverables]
    category: productivity
    related_skills: [notion, macos-computer-use]
---

# Submitting a recorded expert task (Mercor / Odin style)

## When to Use

A task arrived on a recorded-expert platform (Mercor, Odin-style studios): a description plus a
recorded session to produce, with metadata, a recording and deliverables to upload. Also load it
when reviewing such a submission before it goes out, or auditing one afterwards.

Sibling engagement shape: when the platform expects you to invent the problem and submit a model
trajectory rather than a recording, load `mercor-task-authoring` instead — the gates there
(calibration, prompt fidelity, duration floor) do not apply to recorded demos.

These platforms pay for a recorded, reproducible task: a description arrives, the work is done
on their machine, and artifacts are uploaded for review. Reviewers score **what the artifacts
prove**, not what the reply claims. Everything below exists to make the artifacts consistent
with each other.

## Starting a project: the clock before the work

A new engagement on these platforms is billable through a time-tracking agent (Insightful or the
platform's own recorder), not through the tasks you close. Unlogged work is unpaid work, and the
project's only signal that anything is happening is the timer. Check this before helping with any
task content:

- **Timer first.** Start the tracker before opening the task brief and leave it running while you
  work; a task finished with the timer off is invisible and gets re-requested.
- **Get one task approved before using the weekly cap.** New engagements usually open at a low
  cap that lifts automatically on the first approved task; logging the full cap before any
  approval can pause the clock entirely. One task through review is worth more than three in
  progress.
- **Claim tasks where the project says, not in Studio.** Project-specific tools often sit behind
  their own SSO and hold the queue; Studio is the deliverable/upload surface. Confirm the claim
  URL from the project's onboarding email rather than assuming Studio is the queue.
- **Provisioning chain first.** Platform SSO identity (single sign-on) → Slack workspace → Studio
  → shared Drive, then the tracker install. If a workspace or channel is missing, post in the
  project help channel or tag the designated assistant instead of waiting on the next nudge.
- **Repeated "no logged time" nudges outrank everything else.** They mean the tracker has never
  run for that engagement — fix the clock and get one task approved before doing more work, and
  say plainly that earlier work was unpaid rather than implying it will be reconciled.
- **Insightful runs under its old name on macOS: the bundle and process are `Workpuls`.** `ps | grep -i insight` and `ls /Applications | grep -i insight` both come back EMPTY while the tracker is running as `/Applications/Workpuls.app/Contents/MacOS/Workpuls`. Grep `workpuls` as well, on both the ssh account and the GUI account, before telling the user the timer is off;  only claim "not running" when both greps are empty and neither `/Applications/Insightful.app` nor `/Applications/Workpuls.app` exists.
- **A tray that is open is not a timer that is accruing.** Read the tracked value, wait ~60 s, and
  read it again: the number must rise. A play triangle in place of a pause control means it stopped,
  and the app may also be sitting behind a "task has stopped" modal that swallows every click —
  dismiss it and press play, then re-check the two readings. Do this *before* the long work and once
  mid-run, not at the end: hours can pass with the tracker paused while the window looks fine.
- **A zero on the project's task board is a provisioning question, not evidence the user missed work.** A live contract with "0 ready to claim" and every status bucket at 0 (writing / in review / accepted / rejected) means the slot is not seeded yet; the board syncs from the project's own studio world. Read the board AND the trainer-card/my-tasks view before answering, then route to the project help channel instead of sending the user back through the onboarding guide.
- **A queued project tool behind Okta is not readable from a copied browser profile.** Ask for one
  interactive sign-in, then read the task list from the LIVE window of the account that owns the
  session — ssh as the console user and drive tabs there (`logged-in-browser-automation`, "Reading
  pages on a remote Mac over ssh"). A headless Chrome launched on a copy of the profile lands on the
  provider's sign-in page because the session cookies are keyed to the live browser.

## The four upload slots

1. `Metadata.rtf` — topology / request / task description
2. screen recording (`video.mp4`)
3. **Task Recorder zip** — the recorder app's own bundle, not something you assemble
4. `Deliverables.zip` — the output files (app file + exported PDF)

`Save Changes` stays disabled until **every** slot holds a stored file. Treat a spinner as
not-uploaded; confirm each slot shows a filename and a size before believing the form.

## Standing rules (Max)

- **No counts in metadata.** Step numbers are fine; record counts, attendee counts and row
  counts are not. "Imports the week-1 CSV and adds the new records" beats "adds 40 new
  records" — a metadata file without figures cannot contradict the video, and figures are the
  first thing a reviewer checks against the description.
- **No task/campaign numbers in filenames.** Plain artifact names only.
- **Build from files that already exist** on the task machine's Desktop. Do not regenerate an
  artifact you were handed; regenerate only what is missing.
- **`Metadata.rtf` never goes inside `Deliverables.zip`.** The zip carries the deliverables
  (e.g. the app file and the exported PDF) and nothing else.
- **Upload from the machine that owns the session.** The platform login, the enrolled MFA and
  the recorder all belong to that host; reproducing the login from another Mac looks like
  progress and produces a submission nobody can verify.
- **Hand over paths before automating the browser.** For a handful of files, build and verify
  the zip, then give the user the absolute paths (`/Users/Shared/…/Deliverables.zip`) and let
  them drop them in — a minute of clicking. Screenshot-plus-vision GUI clicking runs 30–170 s
  per action, multiplies on native file panels, and reads as stalling; automate that GUI only
  when the user explicitly asked for a hands-off run. Do the deterministic parts (regenerate
  the RTF, render/verify the PDF, build and list the zip) and report those as done. When a
  hands-off run is wanted, run the pre-flight in `references/gui-upload-automation.md` — its
  first step is confirming the session is unlocked.

## Deliverables.zip layout (the slot's own naming rule)

Studio's upload field states the rule verbatim, so follow it instead of inventing names:
`input 1.csv`, `input 2.csv`, `artifact 1.pdf` (in-between files, optional),
`final output 1.fmp12`, `final output 2.pdf`. Keep each extension. Number only when there is
more than one of a kind.

- **Ship outputs only when provenance is doubtful.** `input N` means a file the expert
  prepared before recording. Files that came from the platform, a practice set, or another
  agent's output must not be relabelled as the expert's inputs — that is a provenance claim in
  the package, and reviewers check it. If you cannot prove an input's origin, put the outputs
  in the zip and leave the inputs out.
- **The zip stays minimal.** Outputs (and honestly-sourced inputs) only; `Metadata.rtf`,
  `video.mp4` and the recorder zip each go into their own field.
- **A PDF must be the artifact the work produced.** If the app's own export is missing or does
  not match the description (wrong columns, wrong row count), say so and offer the pair: the
  app's export as-is, or a faithful render from the same data. Do not quietly substitute one
  for the other.

## Notion is the spec

Max keeps the requirements in a Notion page per task. Read the page **and its child blocks**,
reconcile the metadata draft against the approved description, and flag contradictions instead
of silently choosing (see the `notion` skill, "Using a Notion page as the spec for a
deliverable"). Generate the RTF from a plain-text source with `textutil -convert rtf <src>.txt
-output Metadata.rtf` and round-trip it with `textutil -convert txt -stdout` before uploading.

## Task Recorder bundle

The recorder writes `recording_<id>/` containing `video.mp4`, `metadata.json`, `ax.jsonl` (the
accessibility log — routinely multiple GB) and `screenshots/`. Two fields in `metadata.json`
are saved **empty** unless the goal was entered in the app before recording started: `apps`
and `task_description`. An empty pair there is exactly what gets a submission sent back, so
check it before uploading and say so if it is blank.

Extraction, evidence steps and the review checklist: `references/recorder-bundle-and-review.md`.

## Reviewing a submission before calling it done

1. Prove the workflow from the recorder's own log, not from memory: grep `ax.jsonl` for the
   script name, `Import Records`, `Save Records as PDF`.
2. Compare `recording_task_duration` against the task's expected duration.
3. Reconcile every uploaded slot against the Notion spec — file present, right artifact, right
   name, no stray files.
4. Tick the platform checklist only for what the platform itself shows; leave "uploaded"
   unticked while a slot is empty and say what is blocked.

## Pitfalls

- **Do not hand-build the Task Recorder zip.** It is the app's export; a hand-made archive
  lacks `metadata.json`/`ax.jsonl` and reads as tampering.
- **Never edit the recorder zip's contents to repair empty metadata.** The bundle must upload
  byte-for-byte as the recorder wrote it; patching `metadata.json` inside it is the tampering
  the reviewer looks for. Empty `apps`/`task_description` is a re-record, not a file edit —
  report it and stop pretending the bundle is fixable.
- **Text extraction is not the page.** Before shipping a PDF, render page 1
  (`qlmanage -t -s 1400 -o out/ file.pdf`) and look at it, then count the rows. A print of a
  three-column table extracts as a plausible-looking list while carrying none of the required
  columns, and a hand-rendered PDF can pass text checks while overlapping its footer row.
- **Rewriting one entry inside a multi-GB zip costs a full copy.** Check free space on the DATA
  volume (`df -h /System/Volumes/Data`) before promising a patched bundle, and offer to note
  the gap in the review instead.
- **A long-running task is not a long recording.** Duration gaps are fine; missing coverage of
  a required step is not.
- **Never type the reviewer account's password** and never ask for it in chat — the human signs
  in on that machine.
- **Every GUI failure on the recording host looks like a tool defect while that account's
  screen is locked.** `get_window_state` returns `ax_window_unresolved` with 0 elements,
  `list_windows` reports panels with `is_on_screen: false`, and clicks land nowhere, all while
  `check_permissions` still reports `accessibility: true`. Take one desktop screenshot as the
  FIRST step of any GUI run: a lock screen means stop and hand over, not retry with another
  tool. A launched `.command` running `caffeinate -u -t 200` wakes the display as the console
  user, but nothing scriptable can type the password; the native `NSOpenPanel` is also never
  AX-addressable, so keep a Chromium profile logged into the platform if uploads must be scripted.
- **A locked screen is not the only cause of an empty tree — check the app before blaming the
  host.** Once the session is unlocked, some apps still report `ax_window_unresolved` while
  others on the same machine expose a full tree (a native database app returns 100+ named
  controls and its whole menu bar). One probe on a titled, on-screen window of the app you are
  about to drive tells you which it is: tree present → click by element name; tree absent →
  screenshot plus vision, and do not re-grant permissions or re-front the window, because
  neither fixes an app-side mapping gap.

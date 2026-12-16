# Final Schedule Pass Recipe (verified 2026-08-17, Sam Altman draft 2e12448a3322)

The LAST step of a Medium schedule run: click Schedule on an already-verified draft and
record it. Everything else (tags, canonical, content) was done by prior passes — this
pass is exactly TWO tasks: the schedule click + verify, then the version.json update.

## Worker prompt shape (completes in ONE run, ~4–5 min, under the 60-iteration cap)

Prompt structure that worked:
1. "ALREADY DONE — do NOT redo, do NOT verify again" block listing tags, canonical,
   content, story ID, editor URL.
2. The ONLY task: "open editor URL → click Publish → choose Schedule (NEVER the
   immediate Publish/Confirm) → set date/time → confirm → report exact visible text".
3. Hard rules: never kill/restart Chrome; no CDP/devtools/cookies; no JXA/AppleScript
   JS (blocked on the mini); computer_use only, background delivery; foreground only
   for a single refused/suspected_noop click; do not touch the tags field.

Dispatch (from main Mac, background with notify_on_complete — then WAIT on the notify,
do not poll):
```bash
scp /tmp/<prompt>.txt mini:/tmp/   # prompt staged with write_file locally first
ssh mini 'zsh -lc "HERMES_COMPUTER_USE_AUTO_APPROVE=1 HERMES_COMPUTER_USE_TEXT_ONLY=1 \
  hermes chat --ignore-rules --yolo -Q -s computer-use,macos-computer-use \
  -q \"\$(cat /tmp/<prompt>.txt)\" 2>&1 | tail -120"'
```

## Proof: visible schedule text + read-only corroboration

- Panel pre-confirm shows the full slot: `8/18/2026, 11:00 AM EDT`.
- Post-confirm panel/editor shows: `Scheduled / Aug 18, 11:00 AM`.
- **Corroboration WITHOUT a second worker:** enumerate mini Chrome tabs
  (`list-chrome-tabs.applescript`, scp'd + run read-only) BEFORE dispatch — draft's
  `medium.com/p/<id>/settings#advanced_settings` tab is present; AFTER — that settings
  tab is gone and a NEW `medium.com/me/stories?tab=posts-scheduled` tab has appeared.
  A posts-scheduled tab appearing is strong proof the schedule landed (settings tab
  being consumed matches the worker working from the draft).

## version.json update (mini)

- Write the updater python locally, **`scp mini:/tmp/` FIRST, then run** — running
  `python3 /tmp/<script>.py` on the mini before scp'ing throws
  `No such file or directory` (observed 2026-08-17).
- Run with `export PATH=/usr/local/bin:$PATH` (SSH PATH lacks /usr/local/bin).
- Script sets `status` + `mediumDraft`, then asserts them back after writing.
- Final values (Sam Altman package): `status: scheduled_2026-08-18_11am_edt`,
  `mediumDraft: {storyId: "2e12448a3322", editorUrl:
  "https://medium.com/p/2e12448a3322/edit", scheduledAt: "2026-08-18T11:00:00-04:00"}`.
- All other version.json keys (title, rating, gates, publicPreviewUrl) stay intact.

## End-of-run tab hygiene

The scheduled story's settings/editor tabs may persist; if a later worker must not
misdirect, re-run `list-chrome-tabs.applescript` and close non-target `medium.com/p/*`
tabs (rule 17 close loop; `-1719` during the loop = success, re-enumerate to confirm).

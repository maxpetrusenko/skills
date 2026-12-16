# Medium editor: schedule + canonical link (verified 2026-08-14)

Session-proven UI paths for finishing a Medium draft on the mini's visible Chrome
via computer_use. Applies after the paste worker lands a formatted draft.

## Canonical link UI path (for published OR draft stories)

1. Open the editor for the story. Direct edit URL (skips /me/stories navigation and
   saves worker iterations): `https://medium.com/p/<story-id>/edit`
2. Editor top right: More options ("...") -> More settings / Story settings.
3. Advanced Settings section -> "Customize Canonical Link".
4. Check the box "This story was originally published elsewhere".
5. Click "Edit canonical link", select-all the URL field, paste the canonical URL,
   save/confirm.
6. Verify the field shows the value before reporting done. Worker self-report of
   "attempted" is NOT proof; the field value must be captured.

## Schedule instead of publish

1. Click Publish (top right) to open the panel. Do NOT click the immediate
   Publish/Confirm button.
2. Find the Schedule tab/calendar in the panel.
3. Set date + time. Panel shows local time with timezone, e.g. "8/20/2026,
   11:00 AM EDT".
4. Click the confirm-schedule button (Schedule / Confirm schedule).
5. Verify on https://medium.com/me/stories (drafts list) that the row shows
   "Scheduled" + the date/time. That is the durable proof; the panel alone is not.

## Worker prompt shape for the schedule pass (PASS F)

Keep it a separate small prompt (the 60-iteration cap WILL hit multi-pass prompts;
split tasks). Shape:

- Explicit instruction: "do NOT publish immediately. Do NOT click the immediate
  Publish/confirm button."
- Schedule date + time spelled out (e.g. Thursday, August 20, 2026 at 11:00 AM EDT).
- Report: SCHEDULED date=<exact visible date/time> editor_url=<visible URL> or
  BLOCKED_SCHEDULE reason=<exact reason>.
- If canonical + schedule both remain, put canonical in one prompt and schedule in
  the next (or vice versa) so each stays small.

## Pitfalls observed

- The 60-iteration tool cap interrupts long chains; always split finish work into
  small single-task prompts (canonical alone, schedule alone) and run them
  sequentially.
- Background Cmd+A/Delete does NOT clear the Medium body (focus lands in the
  omnibox). Never attempt in-place body replacement; open a fresh new-story and
  delete the old draft after publishing.
- Verify the final state on the stories list (Scheduled / Published rows), never
  trust a worker's "likely" phrasing.

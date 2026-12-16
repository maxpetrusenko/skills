# Mercor Studio (Project Odin) annotator task — idea submission lane

Recurring paid-annotation work: submit a task idea through the Studio task page, then the platform's
automated "Idea check" agent grades it. The form is a React app and the platform watches how the
task is produced, so treat typing speed and provenance as part of the deliverable.

## Page anatomy (`studio.mercor.com/annotator/tasks/task_<id>/?from_view=...`)

- Left rail is a stack of collapsible instruction sections ("Task contents"). The working form sits
  on the same page below them; only one major form panel is live at a time.
- **`Describe your idea*`** — the first `textarea` in the DOM. Its placeholder is the template itself
  (`Domain / Role: …\nGoal: …\nStarting materials: …\nSteps (with the apps for each): …\nDeliverable: …`),
  which makes it a reliable selector without chasing classes.
- **`Apps*`** — a search-as-you-type combobox that shows `N selected` plus chips
  (e.g. `Other - FileMaker Pro`, `Numbers`). Type the app, wait for suggestions, press Enter per app.
- **`Save Changes`** — disabled while the form is clean, enables on edit, disables again once the
  save round-trip completes. A disabled Save is the "nothing unsaved" signal, not a failure.
- **`Submit idea`** — the action button inside the `SUBMIT YOUR IDEA` card. Do NOT confuse it with the
  collapsible section header `Submit your idea` (a different, harmless element). Match the exact text
  `Submit idea`.
- The header of the task (`Task <id>` line) carries the status: `Idea Draft` → `Checking Idea` →
  result. The list view (`/annotator/views/thor_my_tasks/`) carries the same status in a column plus
  `Needs Attention From`, which clears to `—` once the idea is submitted.

## What the idea check parses

The page states the automated check reads the description box and the recording is later compared to
it. Missing or inconsistent items are the top send-back reason, so format the idea against the five
headings exactly, with apps named per step AND listed in the Apps card:

```
Domain / Role: <field and who does it>
Goal: <what is being accomplished>
Starting materials: <scratch, or the files brought and what they contain>
Steps (with the apps for each):
 a. <App>: <step>
 b. <App>: <step>
 ...
Deliverable: <final artifact(s)>
```

When Max pastes a markdown outline with leading `-` bullets, drop the bullet markers and keep the
wording: the headings are what the checker indexes, the wording is his and stays intact.

## Procedure

1. Open the task URL in the session's browser; confirm the tab title is `Mercor Studio` and the URL
   carries the `task_<id>` you were given.
2. Probe the form first: textarea list + placeholder, `Apps` selected count, and the positions/disabled
   state of `Save Changes` and `Submit idea`. Reuse the last session's text content if Max is only
   correcting formatting.
3. Type the description with `scripts/human_type.py --text-file <file> --clear` (never a single
   `value` set — see the human-speed typing section of the parent skill). Watch the progress polls
   until `done`, then require the exact-match verdict.
4. Confirm the Apps chips already cover every app named in the steps. If one is missing, add it via
   the combobox (type, wait ~1s, click the suggestion) — do not assume the outline implies it.
5. Click `Submit idea`, then VERIFY from the record rather than the page you clicked: the app usually
   redirects the tab back to the task list. The row's status must read `Checking Idea` and
   `Needs Attention From` must be `—` before you report success.
6. Re-open the task URL to read the `Idea check report` card. While it says `Checking Idea` the run is
   in flight ("about a minute" per the page, auto re-run within a day if it stalls) — report the status
   honestly instead of waiting silently, and never claim the check passed without the report text.

## Gotchas

- A refresh can land mid-render (`body.innerText` near-empty, textarea missing from the probe). Wait
  ~10 s and re-read instead of concluding the form disappeared.
- The form auto-clears to an empty textarea on some reloads even after a partially-filled attempt —
  always read `value.length` before typing so you know whether the loop will append or start clean.
- `Save Changes` going disabled immediately after typing is normal (autosave); it is not proof the
  platform accepted the text. The exact-match verdict plus the post-submit status change is the proof.

# Graded quizzes, drag-match questions, gated video lessons

Loop for driving an online course / assessment platform when the user wants the
answers produced for real in their own logged-in browser.

## Per-question loop

1. `capture(mode="vision", pid=…, window_id=…)` — read the question and every
   option word for word. Option text is what the user follows in chat, so do
   not paraphrase it.
2. Decide the answer from the lesson content, then post it in the same reply
   that clicks: `Q5 answer: option 2 — "<full option text>"`.
3. Locate the control:
   - **Radio/checkbox rows** — Pillow scan column `x 545..585` for runs of
     light-grey ring pixels ~11-16 px tall; each run's midpoint is a row
     centre, click `x≈562`. This beats AX arithmetic because indented and
     wrapped options put the AX `y` well off the visible row.
   - **Next / Submit / Mark complete** — colour-scan for the accent colour in
     the bottom band (`scripts/find_button_by_color.py`). A 35-40 px tall run
     ~56 px wide near the right edge is the button; take its centre.
4. Click with `delivery_mode="foreground"` (background AX presses are swallowed
   by React controls and still report success). For a multi-select, click each
   box once and re-capture to confirm the checked set before submitting.
5. Click `Next` only after the selection is verified on screen.

Checkbox rows for a five-option question land roughly every 64 px once the
first row is found; do not assume a fixed first offset — text wrapping shifts
it by a row height.

## Drag-match questions

- Place in **row order**; clicking a chip auto-fills the *first empty* row
  regardless of which zone you aimed at, so a wrong order offsets everything
  after it.
- One chip at a time: click/drag, capture, confirm which row it landed in,
  then place the next.
- Dropping a placed chip onto an occupied row does **not** swap them. Remove
  both via the chip's `×` control and re-place in the right order.
- A real drag (`action="drag"`, foreground) also works and is the more
  reliable option once the chips are in a single tray row.
- Re-locate the chips after every placement — the tray reflows and the next
  chip's x/y moves.

## Gated video lessons

1. Click play once (the play control sits at the bottom-left of the player,
   roughly the player's left edge + 20 px, control-bar height up).
2. Confirm the timestamp advances (`capture`).
3. Poll with foreground `terminal sleep` of 5-6 minutes between captures;
   `wait` is capped at 30 s. Read the duration off the scrubber first so you
   sleep once rather than five times.
4. The lesson unlocks when the player shows `Replay`; only then click `Mark
   complete & continue`. Progress is server-side, so a crash mid-video is
   recoverable: reload, re-open the lesson, the watch position persists.

## Platform notes (Mercor Academy)

- **Max rule (2026-11-16, ALL Academy / Mastering Model Mechanics videos on
  uniclaw):** after clicking play, find the playback-speed control (usually
  bottom-right of the player, shows `x1` / `1x`) and set it to `x2` / `2x`
  before waiting for the video to finish. Prefer a real mouse click
  (`desktop-input click`). Confirm the control reads `2x`. Videos live in
  iframes (page has none as `<video>` in the top document), so read the state
  from a screenshot, not top-level JS.

- Lesson list is on the left with `N of 13 lessons done`; later items show
  lock icons until the current one is completed or its check is passed.
- Knowledge checks: 8 questions, up to 3 attempts, one shot per question with
  no going back. Leaving for >30 s restarts the check **with new questions**
  but burns no attempt — an unfinished check is the safe holding position.
- Answering every question sets the passing state; the lesson then offers
  `Mark complete & continue`, which is what advances progress.
- A `Welcome back` code-of-conduct modal (unchecked box + disabled `Resume`)
  reappears after reloads and crashes; the checkbox only takes a foreground
  click.
- An NPS survey (`Not now` / `Submit`) pops after a completed lesson and blocks
  the next item; `Not now`, never `Submit` — do not seed fake ratings.
- Capstone (Preparation + Defense interviews) is real work for the user: stop
  and hand over instead of driving it.

## Recovery

- `Aw, Snap!` (error 5) or an `HTTP 504` page — click the toolbar reload at
  window-local `[66, 46]`, sleep 10-20 s, re-capture, re-enter the same lesson.
  Course progress survives; the welcome-back modal returns.
- If two lesson pages look similar, read the sidebar progress text (`N of 13`)
  rather than the page body — it tells you whether the check was credited.

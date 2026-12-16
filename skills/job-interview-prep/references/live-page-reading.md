# Reading the page he is already looking at

Max usually has the page open in Brave and it is the active tab. The job is to get exact text out of it — a
round prompt, a two-pane editor, a job posting, a docs page — with no OCR drift and no change to page state.

## Transport order

1. **Apple Events, no relaunch.** Requires one-time `View > Developer > Allow JavaScript from Apple Events` in
   the active Brave menu bar. `osascript -e 'tell application "Brave Browser" to execute javascript ... in
   active tab of front window'`. This is literally "the page I am looking at", so it is the default choice for
   the no-argument ask. Feed the JS from a file (`set js to (read POSIX file "/tmp/x.js" as «class utf8»)`),
   because an AppleScript string literal cannot carry multi-line JS.
   It reads **only the focused tab of the front window**: a wrong page back means wrong tab focus, not a broken
   transport. It also only honours Brave's live flag — the on-disk preference
   (`browser.allow_javascript_apple_events` in `Default/Preferences`) can read `true` while the running browser
   still answers `-1723`, so trust the live call and never the file.
2. **CDP, exact DOM, needs a flag.** Attach with playwright `connect_over_cdp` to
   `http://127.0.0.1:<port>`. Brave must be started with `--remote-debugging-port`.

## The tool

`~/.local/bin/readpage` does both, in that order, and prints a block with the content region and the code
region separately:

    readpage                        # active tab, no arguments — the normal call
    readpage --json                 # url, title, content, code as fields
    readpage --match docs           # choose a tab by url/title substring
    readpage --select "article" --code-select ".highlight"
    readpage --list                 # what it can see
    brave-debug --restart           # quit and reopen Brave with the CDP port

- Code-region resolution order: `.view-lines .view-line` (Monaco) → `.CodeMirror` API → `textarea` →
  `pre code` → `pre`. Content order: `main article`, `article`, `[role=main]`, `main`, `.markdown-body`,
  `.problem-statement`, `#content`, then the longest match wins.
- No `--match` picks the focused tab, else a visible tab, else the last one. That heuristic is what makes the
  bare command correct for "my page"; do not add a match unless he names a different tab.
- **Cap the output for any agent that calls it.** `--max` (default 4000 chars per section) exists because the
  caller's context is the real budget: a whole-page dump comes back as "too much context passed". Pair the
  command with a prompt that asks for the block and nothing else. Blobs with no newline, or almost no
  non-token characters (a video-call page's hidden textarea), are dropped as non-code instead of returned.

## Pitfalls

- **Launching the Brave binary directly while Brave is already running often exits instantly and opens no
  port.** Force a separate instance: `open -na "Brave Browser" --args --headless=new --remote-debugging-port=9333
  `--user-data-dir=/tmp/brave-cdp-test <url>`. Two processes cannot share the real profile directory.
  A headless instance also takes exactly ONE url target (`Multiple targets are not supported in headless mode`),
  so test a two-pane page with two instances or navigate after launch instead of passing two urls.
- **`execute javascript` returns `Access not allowed. (-1723)`** until that Developer menu item is enabled. That
  is a setting, not a bug in the tool — say the one menu path instead of routing around it.
- **Verify the extraction before reasoning on it.** Print `len(content)` and `len(code)` from `--json`. An empty
  code pane still yields a confident-sounding answer about nothing.
- **He wants zero clicks.** Give the single command plus at most one one-time setup step, with the exact menu
  path or flag, and never a multi-step recipe he has to babysit.

## Screenshot fallback

When there is no transport, or the surface is canvas-only:

- `~/.local/bin/peekshot --match <title substring> --out /tmp/q.png` captures one window: AppleScript supplies
  the bounds, `screencapture -R` takes the pixels, and `--list` prints every window with its active tab. It
  exists because `import Quartz` fails in every local python — do not burn calls installing pyobjc. Negative
  window origins (secondary display at negative x) are fine in `-R`.

- Brave is frequently on the secondary display at negative x. Plain `screencapture -x` grabs the main display and
  you will transcribe the wrong app. Confirm bounds first, then `screencapture -x -D 2 out.png`.
- Re-number from the file, never from the screen: a screen-read gutter drifts (three lines in practice). Use
  `nl -ba <file>` before quoting a line number.
- Recipe for the capture-plus-vision loop: `macos-screenshot-ocr`.

## Boundary

Reading the round's prompt, its `RULES.md`, a job posting or docs is always fine. Producing answers while the
phase has AI tools off is the violation, whatever transport delivered the text. So when another agent or model
refuses the graded use, do not rewrite the tool's framing to slip past it — re-read the rules instead. The tool
is a reader; the gate is about what the answer is used for.

- **A captured frame can settle the policy question for you.** If the image carries his own webcam tile or the
  interviewer's presenting screen, the round is recorded and he is sharing — so decline to produce the findings
  for that round, name what the capture showed, and hand over the review METHOD (signature first, then
  per-iteration cost, then every `!`, then what the try/catch can actually catch) plus a debrief after the call.
  That is a judgment about the artifact, not a verdict on the reader.

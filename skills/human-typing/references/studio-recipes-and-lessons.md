# Studio Recipes, Typing Lessons, and Abort Internals

Companion reference to `human-typing/SKILL.md`. Contains verified Studio recipes, E43 Run 22 lessons, list-editor details, live Max-input abort behavior, repo/prompt sync, and plan self-check.

## Verified Opening Prompt Recipe (2026-11-16, task `64xhd72f`)

Run on uniclaw with `export PATH=$HOME/.agent-fleet/bin:$PATH` and `C=/Applications/CuaDriver.app/Contents/MacOS/cua-driver`.

1. Find Chrome window: `$C list_windows '{}'` -> get `pid` and `window_id` of `"Mercor Studio"` (profile `[EXP] Maksym (mercor.expert)` appears in AXWindow title). Pass BOTH `pid` and `window_id` to every `cua-driver` call (else `ambiguous_window_target`).
2. Wrong task open: `$C bring_to_front`, `$C hotkey {pid,window_id,keys:[cmd,l]}` (reports "unverifiable", lands late), then `fleet-gui-run human-type ... --no-notion --text-file <url.txt>` (real keystrokes; CUA `type_text` is blocked by the guard hook), then `press_key return`. Check screenshot so omnibox shows the task URL and tab title `"Mercor Studio"`. If `cmd+L` missed, keys go to the page and can open stray tabs.
3. Scroll off-screen field into view: click left TOC entry `"Opening Prompt"` (CUA window-local `x,y`). Running `focus-field-cua` on an off-screen field returns `AXStaticText` (miss).
4. Focus editor: `fleet-gui-run focus-field-cua --label "Opening Prompt"` -> accept only role `AXTextArea` with frame inside the page (e.g., `y 495, h 72`, below toolbar). Toolbar label changes to `"Paragraph"`.
5. Replace only if Max approved redo: confirm selection is limited to the field on screenshot, then type over it. (For partial fixes, use span-only edits instead of `cmd+a`.)
6. Type: `fleet-gui-run human-type --driver desktop --profile max-natural --text-file /tmp/run18_opening.txt` (~68 s for 272 chars).
7. Verify: `get_window_state` -> `AXTextArea` `value` == file text exactly; word counter and `"Autosaved"` badge appear.
8. Pitfalls: never sleep >5s in one Bash call (hook denies); no JS, no paste; leave Max's other tabs alone.

## Studio Typing Lessons (E43 Run 22, 2026-11-19)

- Re-read live fields (AX values + pickers) before telling Max what is left. Never report field state from an older read because Max may have edited it.
- No trailing newline: newline normalization can end text with `\n`, leaving an empty trailing paragraph. Strip the final newline for Studio fields; if one remains, fix with one Backspace at the very end. AX values can hide a trailing empty paragraph, so verify with a screenshot.
- Line breaks: send real Return keys, never a literal `\n` character.
- Below-the-fold fields: scroll the field into view (`AXScrollToVisible` or wheel steps until editor `y` is inside the window) before every click; a clamped `y` at top/bottom edge means off-screen.
- Target the right control: text goes only into the label's own editor. Number boxes (minutes) and pickers (One-shot, Task Success) are not text areas; the naive "first text area after label" rule once typed minutes into Validation Notes.
- Span edits must look human: click at the character with the visible pointer and type forward. No AX selection jumps, no back-to-front edits.
- Keep every Studio field (including Initial State / Setup and minutes) in the single field list used by approve, lint, and read-back.
- Initial State needs a public seed link; strip all passwords first (scripts must require `BESZEL_PASSWORD`-style env vars, no defaults).
- Speed by target: Studio = `max-natural` 1x with typos ON. Research / probe lanes = 2x (`--scale 0.5 --pause-scale 0.45`), typos still ON, never `--no-errors`. For long texts, set `--max-seconds` from text length (default 900s cut a 3.4k-char research brief off unsent; `johto-research-start` sets this automatically).

## Studio List Editor (2026-11-23, task `v4twl0p5` Goal)

Studio's markdown editor turns a typed `* ` (or `- `) at line start into a bullet and continues the list on Enter. AX shows the bullet as `•` (U+2022), never `*`. Typing `* ` after every Enter leaves a literal `*` after the editor's bullet on every line after the first; `johto-studio-verify` reports `[studio: * -> want: (nothing)]`.

- Type `* ` only on the first line of a list run; wait for the editor to turn it into a bullet, then type the line. Later lines in the run take body text only.
- A plain line immediately after a list needs one extra Enter to exit the list (empty bullet + Enter).
- Pre-type check on multi-line fields: type the first two lines, AX read-back, stop on a doubled marker, missing bullet, or stray bullet. `johto-type-fields` and `johto-studio-field type` handle this (`studio_lists.py` on uniclaw, source `manager/brain/johto/bin/studio_lists.py`); do not run raw typist calls on list fields.
- Fix doubled markers in place by deleting only the stray `*` spans (`johto-type-fields` span edit). Never select-all retype. Keep typos ON.

## Live Max-Input Abort Internals (2026-11-20)

- The uniclaw desktop typer (`~/.agent-fleet/bin/`) tags every key it posts and runs a listen-only event tap while typing.
- Any real input from Max (untagged key, click, scroll, or hardware mouse move) aborts immediately with exit 10 (`aborted: Max input`), writes a log line, sends a Telegram alert, and releases the lock. Half-typed text is never auto-resumed.
- If the tap cannot be armed, it exits 9 and types nothing (`JOHTO_ALLOW_UNWATCHED=1` is break-glass only if Max explicitly says so).
- With `--tmux-target <lane>`, the typer clears the input box with `C-u` once Max has been idle >= 10s. For Studio fields and research windows, it leaves the field in place for inspection and span fix (never clear and retype).
- A new typing job starts only after 10s idle, from scratch. Callers treat exit 10 as a stop, never an auto-retry.
- Use `--exact` when the caller will press Enter itself after read-back; without it the typer appends a Return. Note: local `scripts/human_type.py` on pro has no event-tap watch; always use the uniclaw typer for lane and Studio text.

## Repo/Prompt Change Sync

When a run changes repo or prompt, update in ONE pass: Studio Opening Prompt, Repo URL, repo name, Primary language, and the Notion Run's `Repo @ commit`, `Repo URL`, and `Primary language` rows. Read back every Studio field afterwards. Trajectory fields (goal, decision points, codebase, task success, steering, validation notes) are written only after the run, never guessed early.

## Plan Self-Check (2026-11-19)

Before sending any key, the typer simulates its full key plan (chars + backspaces) on an empty buffer and verifies it equals the target text. On mismatch it re-plans, falls back to no-typo, or aborts without typing (`plan_check` in summary, `plan-check:` on stderr). GUI-free test: `python3 htype_plan_test.py` (next to the typer, 2,000 seeds).

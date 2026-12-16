---
name: browser-task-capture
description: Use when turning an open browser coding task into a folder.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [browser, capture, coding-practice, mcp]
    related_skills: [gstack]
---

# Browser task capture

## When to Use

- The user points at a coding page already open in their browser and wants it in an editor.
- A problem statement plus starter code must reach an agent without a URL, title, or site name.
- You need a repeatable export folder (`README.md`, `src/task.*`, `task.json`, git history) for
  practice, review, or prep drills.

Read the coding problem a user already has open in a running browser and turn it into a folder
an agent can work in. Read-only: one DOM expression, no typing, no clicks, no Submit.
Supported browsers: Brave, Google Chrome, Chromium, Comet, Safari. Transport order, per-app
permission rules and extraction details: `references/browser-tab-transport.md`.

## Tools (all on PATH from ~/.local/bin)

| Command | Purpose |
| --- | --- |
| `readpage` | page text + editor source as JSON |
| `taskexport` | writes the VS Code folder to `~/Desktop/taskexport` |
| `taskrename` | re-derives folder name + kind suffix for earlier exports |
| `peekshot` | window screenshot when the DOM is unreachable |
| `ocr` | macOS Vision text recognition on a PNG, no permissions |
| `capture-task-mcp` | MCP server: `capture_task`, `export_task`, `list_targets` |
| `tasksolve` | runs `claude -p` on an exported folder, mode-aware |
| `capture_lib.py` | shared `strip_chrome` / `strip_policy` / `classify` |

Config: `~/.config/capture/targets.json` maps aliases to tab matches and redaction lists.
Portable copy: `~/Desktop/taskexport-mcp/` (bin/, config/, install.sh) — the copy the user points
Claude and Codex at, and the only one to keep on disk. Copy every edited script into its `bin/`
immediately. Desktop cleanup tools have swept that path before, so when a client reports it cannot
start the server, check the folder still exists before debugging anything else.

## One-command use

    taskexport 'https://site/test/abc/questions/def456'   # URL: only the id segment is used
    taskexport                                            # active tab, frontmost browser
    taskexport --match def456 --strict                    # refuse if code came from rendered lines
    taskexport '<url>' --open                             # open the page only when no tab matches

The tab must already be open in the frontmost browser; it need not be the focused tab. A URL
is reduced to its id segments (question id + test id) purely to find the tab, and nothing about
it is stored. A miss exits 3 and opens nothing unless `--open` was passed.

## MCP use

    claude mcp add capture -- python3 ~/.local/bin/capture-task-mcp

Agent prompt: `Call list_targets, then export_task with target "<alias>".`
The MCP takes an alias, never a URL, so the downstream agent cannot learn the site.
It is hand-rolled newline-delimited JSON-RPC on stdio: no `mcp` or `fastmcp` dependency needed,
and notifications must be answered with silence rather than a response line.
`export_task` returns `{folder, files, warning?}`; `capture_task` returns the payload with
`mode` and `mode_reason`. Details, route table and harness: `references/routing-and-mcp.md`.
Test the server without a client:

    printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
      '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"export_task","arguments":{"target":"fizz"}}}' \
      | python3 ~/.local/bin/capture-task-mcp

## Transport

CDP first (ports 9222-9232, launched by `brave-debug --restart`), Apple Events second.
CDP is confirmed by `/json/version` reporting a `Browser` key, so Node inspector ports are
skipped. Never name an app that is not installed — macOS answers with a "Where is <app>?"
chooser — and never probe more than the frontmost browser per run, because every app probed
triggers its own Automation permission dialog.

AppleScript tab syntax: `execute t javascript js` (the tab is the direct object).
`execute javascript js in t` fails. `--match` makes it loop all windows and tabs instead of
using the active tab of the front window.

## When page JS is unavailable

    readpage --image shot.png     # OCR one PNG, no browser touched
    readpage --shot               # screenshot the window, then OCR it
    taskexport --shot <id>        # export straight from pixels

`ocr` is a Swift helper over macOS Vision (no network, no permission, ~2s). The two-pane layout
is split at the widest vertical gap between text blocks, so the statement and the editor land in
`content` and `code` with `origin: ocr`. Screenshot only the browser window (peekshot does), or a
terminal overlay gets read as if it were page text. Treat OCR code as rendered, not complete.

A full-window or full-desktop shot carries the browser's own tab strip and URL bar, and OCR has
no way to tell those rows from page text. So: drop every block at or above the address row, filter
browser-UI strings (`all bookmarks`, `Ln 4, Col 3`, `Autocomplete`, `Spaces:`, `Save & Proceed`),
and accept `--crop x0,y0,x1,y1` as image fractions (`--crop 0.5,0.15,1,0.95` for a code pane).
When the crop leaves a single pane whose text reads like source (`/*`, `select`, `def`, `function`),
treat it as `code`. A crop that leaves the statement empty must fail closed rather than write half
a task. Rows are ordered by Vision's box y, so do not trust a whole-desktop shot's line order.

Over SSH (`ssh localhost`, or a remote Mac with a logged-in GUI session) the CDP and Apple Events
transports work unchanged and `readpage --json` answers in well under a second; `screencapture`
does not, because it needs the display (`could not create image from display`), so the OCR
transport is unavailable in that session.

## Routing

`capture_lib.classify(content, code, origin)` returns `{mode, reason}` and is stored in
`task.json` as `mode` / `mode_reason`, and in the MCP payload. Order of tests:

1. no editor source + 3 or more option lines -> `answer`
2. explicit failure wording in the statement + real statements in the code -> `debug`
3. empty body, TODO marker, or two statements or fewer -> `solve`
4. "review" in the statement -> `review`
5. otherwise `solve`

Do not judge "stub" by character or line count: a buggy 5-line function is not a stub, and a
`return 0;` inside an `if` is not an empty body. Count real statements (skip braces, comments,
signature).

`debug` needs failure language, not spec language. Words every problem statement contains
(`expected`, `test case`, `actual`, `assertion`, `error`, `exception`, `unexpected`) must never
flip the route, or a clean FizzBuzz with sample output is filed as a bug hunt. Keep only `fix`,
`bug`, `defect`, `debug`, `root cause`, `does not work`, `not working`, `wrong output`, `failing`,
`fails`, `failed`, `broken`, `incorrect`, `regression`, `traceback`, `off by one`.

Solving is a separate command on purpose, outside the capture server:

    tasksolve <folder>          # newest folder holding task.json if omitted
    tasksolve --mode debug|review|answer|solve
    tasksolve --show            # print, write nothing

`tasksolve` writes `src/solution.<ext>` beside the untouched `src/task.<ext>`, renders
`CHANGES.md`, and commits ("solve: <folder> (<mode>)"), so one `git diff HEAD~1` is the change
set. It reads `mode` from task.json and picks the prompt. Keep it out of `capture-task-mcp`: the
capture server stays read-only, and answering is a deliberate act on an exported folder.
Formatting and per-mode prompt text: `references/export-and-solve.md`.

## Output

Root: `~/Desktop/taskexport/`, one folder per task, screenshots under `shots/`.

```
<slug>-<kind>/
  README.md              statement, cleaned
  src/task.<ext>         the code exactly as loaded; never modified afterwards
  src/solution.<ext>     written by tasksolve only
  tests/examples.md      samples lifted from the statement
  CHANGES.md             after a debug solve: one line per change
  ANSWER.md              after any solve: the model's notes, prose capped
  task.json              mode, origin, checks, contentHash
  task.code-workspace
  .git/                  commit 1 = "task: <folder>", one commit per solve
```

The split matters: `task.<ext>` is the immutable input, so `git diff` (or `CHANGES.md`) is the
answer. Writing the solution over the captured file destroys the only record of what was given.
Name the loaded file `task`, never `solution`: a folder that has not been solved must not contain
a file called solution.

`<slug>` is the problem name, never a random token. Order: page title with the site suffix cut
(`Bug Fixing | Site` -> `bug-fixing`); rejected when it is only the site's own name or a nav label
(`Description`, `Information`, `Settings`, `Task`); then the URL's question segment
(`/bugfix` -> `bugfix`); then the first short statement line. `-2`, `-3` on collision: a repeat
should look like a repeat, not a new mystery folder.

`<kind>` says what the task asks for, not what language it is in:

| suffix | when |
| --- | --- |
| `coding` | write code from scratch, including a bare signature with no body |
| `debug` | an implementation already exists and the statement reports a defect |
| `review` | statement asks for a review |
| `answer` | no editor, options to pick |
| `sql` / `shell` | language decides, before the generic suffix |
| `test` | statement asks to write or add tests |

So `fizzbuzz-coding`, not `fizzbuzz-code`: a coding exercise is coding even when the page shows a
stub. `taskrename` re-derives slug and suffix from `task.json` + `README.md` for folders exported
before a naming change (`--dry-run`, or `taskrename DIR`), and rewrites `id` and the workspace name.

Language comes from the code (`def` -> py, `#include` -> c/cpp, `public class` -> java, `fn` -> rs,
`func` + `package` -> go, `function`/`const` -> js, type annotations -> ts). Override with `--lang`.
`task.json` records `origin`, `checks.complete_source`, `checks.code_lines`,
`checks.code_lines_expected`, `checks.code_scrolled`, `stripped_rule_lines`, `contentHash`; the
MCP payload exposes the same proof as `code_complete`, `code_lines`, `code_lines_expected`.

## Reporting

Answer in English and show the reasoning, not just the result: what the code does -> where it goes
wrong -> what the user sees -> what changed. Print absolute paths of written folders and the real
command output; never describe an export you did not list. When a run exposes a defect in the tool
itself, name the defect and the mechanism before the fix, then prove the fix with one fresh export:
list the folder, then read the README and the source with the native file tools.

## Pitfalls

- Rendered lines are not automatically incomplete: prove it before warning. Complete = captured
  lines >= gutter line numbers (`.line-numbers`) AND the editor is not scrolled
  (`scrollHeight <= clientHeight + 4`). A 15-line file in an unscrolled 15-line gutter is exact
  even at `origin: dom-lines`, and `--strict` must accept it. Only when the editor is scrolled or
  short of its gutter count does the run warn (`captured/expected` lines) or exit 4. Judge by
  measurement, never by transport name.
- A screenshot does not rescue a truncated source: it captures the same visible lines, lossily,
  then adds OCR error. Use `--shot` when JavaScript is unavailable, not to recover scrolled code.
- Model text is exact: `monaco-editor`, `monaco-largest-model`, `codemirror6`, `codemirror`, `ace`.
  The warning must print the real origin — calling a `pre` read "rendered lines" sends you
  debugging the wrong branch.
- Editor model order: monaco -> CodeMirror 6 (`.cm-content` `.cmView.view.state.doc`) -> ace ->
  CodeMirror 5 -> otherwise take the LONGEST DOM candidate, never the first: `.view-lines
  .view-line` sorted by `style.top`, `textarea.value`, longest `pre`. CodeSignal exposes
  `.view-lines` with no `window.monaco` and a textarea that truncates mid-function; first-match
  reads returned 164 of 316 characters. DOM order after scrolling is not line order either —
  unsorted lines start the file at the `return` statement.
- One copy of every shared filter. `taskexport` once carried its own `def strip_chrome`, which
  shadowed `capture_lib`'s and silently threw away every rule added there, so nav labels kept
  landing in README while the helper passed in a REPL. Before changing shared text rules run
  `grep -n "def strip_" ~/.local/bin/*` and delete the duplicate, then prove it end to end on a
  real page whose furniture you know by name.
- A browser update silently resets "Allow JavaScript from Apple Events": reads then fail with
  error 12 / "turned off" while tab enumeration still works, so it looks like a missing tab.
  Check that state before blaming matching. The flag is read when the browser starts: the pref
  file can say true and the menu item can be ticked while the running app still answers error 12.
  Toggling it mid-session may change nothing until a relaunch — so never quit a browser that
  holds a live test. Fall back to `taskexport --shot <id>` and fix the transport afterwards.
- Never use `monaco.editor.getModels()[0]`; multi-editor pages return the wrong buffer. Rank
  editors by focus, then visibility, then buffer length.
- Headless Brave supports one target only (`Multiple targets are not supported in headless mode`,
  exit 13). Use headed `open -na "Brave Browser" --args --headless=new` for multi-tab tests.
- `write_file` refuses to overwrite these scripts once they exist: use `patch`, or read then rewrite.
- Export filters: `strip_chrome` drops countdown clocks (`46 min 4 sec`, `1 hr 2 min 3 sec`,
  `00:45:12`, `45:12`, `56m left`), sidebar numbers, "You are inside ... view of", plus page
  furniture — nav tabs and action buttons (`Description`, `Information`, `Settings`, `Tests`,
  `Submit`, `Save`, `Run`, `Reset`, `Console`, `Back`). Every one of those matches only when the
  whole line is that label; a sentence containing "the tests must pass" is statement text and
  must survive. `strip_policy` drops lines
  matching both an AI/assistant term and a rule term, plus proctoring and consent lines, but any
  line with constraint, input format, sample, function, returns, array, or must return is never
  stripped. Removed lines are counted, never hidden silently.
- Sidebar question numbers: drop a bare integer only when it sits in a contiguous run above the
  first real title line. A blanket "first 10 lines" rule deletes example output, turning
  `1 2 Fizz 4 Buzz` into `Fizz 4 Buzz`.
- Payload must exclude url, title, and domain; links become `[link]`, brands become `[site]`.
- No site names hardcoded anywhere: not in `DEFAULT_REDACT`, not in a title-cleaning word list,
  not in the README or repo. Derive the brand at runtime from the target's own URL host
  (`host_label`) and blank it, and reject a page title that is only that host label. A hardcoded
  list rots with every new site and leaks the practice name into code the user shares — better to
  name nothing than to name the platform.
- Publishing the bundle: keep `config/targets.json` out of git (it holds real tab ids) and ship
  `config/targets.example.json`; README describes transports, completeness proof and export layout
  generically; verify with a grep for site names across the repo before the first commit. When
  GitHub auth is missing, stage and commit locally, then hand the user one `gh auth login` command
  instead of hunting for a token. `gh` failing with `x509: certificate is not trusted` is not a bad
  token: a local TLS proxy is exported in the env, and `env -u HTTPS_PROXY -u HTTP_PROXY -u ALL_PROXY
  -u https_proxy -u http_proxy -u all_proxy gh ...` works with the same keyring entry.
- Helper scripts must resolve siblings before absolute installed paths
  (`os.path.join(os.path.dirname(__file__), name)` first, `~/.local/bin` second). A portable
  bundle that hardcodes the install path silently runs the installed copy, so a demo of the
  bundle proves nothing.
- Copy every edited script into the bundle's `bin/` immediately; the bundle does not track
  `~/.local/bin`, so it serves stale code with no error.
- Every export folder is its own git repo: commit the capture first, commit each solve after, so
  `git diff HEAD~1` is the answer and a zipped folder carries its own history. A by-line diff
  against `src/task.<ext>` is also what feeds `CHANGES.md`; do not depend on the model to summarise
  its own diff.
- `taskrename` and `tasksolve` must discover folders by `*/task.json`, not by the `task-<hex>` shape:
  readable names (`fizzbuzz-coding`) defeat a glob on the old prefix. `taskrename` strips a known
  suffix (`-coding|-code|-debug|-review|-answer|-sql|-shell|-test`) before re-appending, which is
  what makes it idempotent when a suffix changes meaning.
- A hardcoded site list in a title cleaner is the same leak as a hardcoded brand list: strip by
  comparing the candidate title to the target's own host label at runtime.
  first, then test id. Matching the question id alone misses the common case where the user is
  looking at a different question of the same test, and that false negative used to open a
  duplicate tab. A miss is exit 3, no folder, no navigation.
- When a second model reviews this pipeline, hand it `readpage` alone as a general tab reader.
  Given the rule stripping, brand redaction and auto-solve together, it refuses to review at all;
  the reader-only pass still yields real defects. See `references/browser-tab-transport.md`.
  Pass the prompt on stdin (`claude -p --model opus < prompt.txt`): a long prompt written after
  `--allowedTools` is parsed as another allow rule and the run dies with "Input must be provided".

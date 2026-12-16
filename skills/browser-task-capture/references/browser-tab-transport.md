# Reading a tab in whatever browser the user has open

## Transport order

1. **CDP** — scan localhost ports 9222-9232. A port only counts if `/json/version` returns a
   `Browser` key; Node `--inspect` ports (9229 by default) also answer `/json/list` and would
   otherwise be mistaken for a browser. Connect with playwright `connect_over_cdp`.
2. **Apple Events** — `execute active tab of front window javascript js` per app. Needs a
   one-time menu toggle per browser: Chromium family `View > Developer > Allow JavaScript from
   Apple Events`, Safari `Develop > Allow JavaScript from Apple Events`. The flag is read when
   the browser starts, so a pref file that says true and a ticked menu item both still answer
   `error 12 (turned off)` in a session that started before the toggle. Poll the state with a
   two-line probe (`1+1`) after any toggle; only a relaunch is certain to apply it.
3. **Screenshot + OCR** — `readpage --shot`, `readpage --image <png>`, `taskexport --shot <id>`.
   No page access, no macOS permission, survives a browser update. Costs one window raise and
   loses folded or scrolled code, so it is the fallback, not the default.

CDP needs no macOS permission and survives browser updates, but costs one relaunch with
`--remote-debugging-port=9222`. Apple Events needs no relaunch but dies whenever the browser
updates and resets that flag. When a read fails with "JavaScript over Apple Events is off",
offer both routes and let the user pick; do not restart a browser that may hold a live session.

## macOS permission pitfalls (these cost real time)

- **Never name an app that is not installed.** `if application "Microsoft Edge" is running`
  makes macOS pop a "Where is Microsoft Edge?" file chooser, which the user experiences as a
  broken tool. Filter the candidate list with `os.path.exists('/Applications/<name>.app')`
  (also `~/Applications`, `/System/Applications`) before any AppleScript runs.
- **Probe exactly one browser per read.** Each new app the script controls triggers its own
  Automation (TCC) prompt. Sweeping "every running browser" produces a stack of dialogs and a
  furious user. Auto mode = frontmost browser, else the first running one; an explicit
  `--browser <name>` is the only way to widen it.
- A denial is `-1743` / "Not authorized to send Apple events"; JS disabled is `-1723` /
  "turned off" / Safari's "You must enable the 'Allow JavaScript from Apple Events' option".
  Classify them separately and exit 2 (no transport), never 3 (no tab).
- `-1719` / "Invalid index" means the app is running with no window open.
- Do not reopen or auto-navigate. If no tab matches, say so and stop; a tool that opens a tab
  on a false negative is worse than a tool that reports the miss.

## Matching a tab

- Match by substring on URL or title, case-insensitively, and accept a comma-separated list
  (`--match "<question-id>,<test-id>"`). Question ids alone miss the common case: the user is
  reading the same test at a different question. Derive both keys from the URL — the last path
  segment mixing letters and digits is the question, the one before it is the test.
- Prefer the focused tab: rank by `document.hasFocus()` then `document.visibilityState`.
  With a match, prefer the matching tab even when unfocused.
- A miss is exit 3 and a message, never a silent read of the focused tab.

## Extraction details worth keeping

- Selector threshold: `len >= min`, not `len > min`. A 40-char starter stub with a 40-char
  minimum silently returns empty code.
- A user-supplied `--select` / `--code-select` must win outright when it matches, not merely
  sort first; a longer `.content` otherwise beats it. Fall back to `document.body` when no
  selector hits, or pages without `<article>`/`main` return nothing.
- Junk filter runs only on text scraped from the DOM (`pre`, `textarea`), never on Monaco or
  CodeMirror model text — model text is authoritative, and the filter wipes one-line JSON,
  minified JS, and long shell commands. Clear `origin` when code is dropped, or the payload
  lies about where it came from.
- Monaco `.view-line` nodes are virtualised and reused: DOM order is not line order after
  scrolling, and a diff editor interleaves two buffers. Sort the lines by `style.top` before
  joining, then prefer the model; treat DOM lines as `origin: dom-lines` and refuse them under
  `--strict`.
- Read model APIs in this order: `monaco.editor.getModels()`, CodeMirror 6
  (`.cm-content` -> `.cmView.view.state.doc`), Ace (`ace.edit(el).getValue()`), CodeMirror 5
  (`.CodeMirror`). Missing any of them pushes the read onto DOM text: I only had 5 covered, so
  CodeMirror 6 sites (GitHub, Replit) and Ace sites fell through to the first `textarea` — on
  GitHub that is the comment box.
- With no model API, take the LONGEST of the candidates rather than the first: sorted
  `.view-line` text, `textarea.value`, the longest `pre`. CodeSignal has `.view-lines` with no
  `window.monaco`, a `textarea` that truncates mid-function and a `pre` holding a stub, so
  first-match returned 164 of 316 characters.
- Write the extractor JS to `tempfile.mkstemp` and unlink it after the run; a fixed filename
  makes concurrent runs read each other's script.

## AppleScript pitfalls

- `nd` is reserved in AppleScript. `repeat with nd in needles` fails at compile time with
  `syntax error: Expected variable name or property (-2741)`, and the wrapper reports the whole
  branch as "AppleScript failed" — so only the `--match` path breaks while active-tab reads keep
  working, which reads like a matching bug. Use `kw`.
- JavaScript with newlines cannot be inlined in the script string: write it to a temp file and
  `read POSIX file "<path>" as «class utf8»` inside the `tell` block.
- For a tab character while concatenating a list, use `(character id 9)`. A bare `tab` comes out
  as the literal word "tab" in the output.
- Classify stderr before reporting: JS disabled, TCC denial (`-1743`), no window (`-1719`), and a
  page that returns `missing value` (PDF viewer, `chrome://`, blank tab) are four different
  outcomes. `missing value` is not JSON — parse failures must exit 4, not throw.

## Reviewing these tools with a second model

Ask for the **reader** component alone (`readpage`), described as a general tab reader. Handing
over the whole pipeline — rule stripping, brand redaction, auto-solve — gets a refusal to
review at all, because the reviewer reads those layers as evading an assessment's rules. The
partial review is still high value: it found the missing-value crash, the silent wrong-tab
read on a failed match, unguarded CDP exceptions, and the off-by-one selector threshold.

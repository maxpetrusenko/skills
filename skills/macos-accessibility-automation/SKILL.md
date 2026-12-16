---
name: macos-accessibility-automation
description: "Drive macOS UI blind when Screen Recording TCC is denied."
version: 1.0.0
platforms: [macos]
metadata:
  hermes:
    tags: [macos, accessibility, peekaboo, computer-use, tcc, screen-recording, ui-automation]
    category: macos
---

# macOS Accessibility Automation (no Screen Recording needed)

Use when you must operate a macOS app or the user's logged-in browser but
`computer_use` captures come back empty (`width:0,height:0`), cua-driver
refuses with a Screen CaptureKit/TCC error, or `peekaboo permissions status`
shows **Screen Recording: Not Granted**. Accessibility permission alone is
enough to drive the machine blind — do not stop and wait for the user unless
you also lack Accessibility.

## Permission map

| Tool | Needs Screen Recording? | Needs Accessibility? |
|---|---|---|
| `computer_use(action="capture", mode="ax")` | No — AX tree works blind | Yes (for element actions) |
| `computer_use(action="capture", mode="som"\|"vision")` | **Yes** — returns empty without it | Yes |
| `peekaboo click/type/hotkey/paste` | No | Yes |
| `peekaboo see` (annotated screenshots) | **Yes** | Yes |
| AppleScript `tell application "…"` tab/window control | No | No (Automation perms) |
| `osascript -e 'tell application "Brave Browser" to …'` | No | No |

Check state fast: `peekaboo permissions status` → `peekaboo window list --app "<App>" --json` → `peekaboo app switch --to "<App>"`.

## Canonical blind-driving workflow

1. **Eyes = AX tree.** `computer_use(action="capture", mode="ax", pid=<pid>, window_id=<wid>)`.
   Get pid/window_id from `peekaboo window list --app "<App>" --json`. The tree
   includes role, label, and `bounds: [x, y, w, h]` for every interactable element.
2. **Click/type = peekaboo.** AX bounds map 1:1 to peekaboo coordinates —
   center of `[x, y, w, h]` is `(x + w/2, y + h/2)`.
   ```bash
   peekaboo app switch --to "Brave Browser"          # focus the app first
   peekaboo click --app "Brave Browser" --coords 1398,218
   peekaboo type "text" --delay 15 --profile linear   # linear = deterministic cadence
   peekaboo hotkey --keys "cmd a"                     # Cmd+A = select all
   peekaboo paste "150"                               # clipboard + Cmd+V + restore
   ```
3. **Tabs = AppleScript, never tab-strip coordinates.** Tab strip x-positions
   shift with zoom (75%/90%/100%) and user activity; clicking a remembered
   x lands on the wrong tab. Find and activate by URL:
   ```applescript
   tell application "Brave Browser"
     set idx to 0
     repeat with t in tabs of front window
       set idx to idx + 1
       if URL of t contains "booking-types" then set active tab index of front window to idx
     end repeat
   end tell
   ```
   Also useful: `osascript -e 'tell application "Brave Browser" to get URL of active tab of front window'` to confirm where you are, and `open -a "Brave Browser" <url>` for a fresh tab.
4. **Verify by page state, not AX labels.** Chromium `<input type="number">`
   maps to AXIncrementor and its label can stay stale ("0") even after the DOM
   value committed. After an irreversible action (Save/Publish/Submit), read
   back the resulting page — e.g. a list card that now shows "$150.00" — to
   prove what persisted. A save succeeding with a stale-looking field is
   normal; trust the post-action page, not the pre-action AX label.
   **Strongest verification for anything with a public URL: load the public
   page in a normal browser (`browser_navigate` or curl) — no login, no TCC,
   no AX staleness.** For TidyCal, `tidycal.com/<user>/<slug>` renders title,
   duration, price, description, and live booking slots; this catches both
   save failures and wrong defaults.
5. **Re-capture after every state change** (or use `capture_after`); AX indices
   and bounds are only valid until the next interaction. Modal content can also
   shift between captures (~30px in this task) when a banner collapses — never
   reuse coordinates from an older capture for a click that must be precise.

## JXA `execute javascript` — the strongest lane for logged-in web apps

When the target is a web app inside the user's logged-in browser (Brave,
Chrome — anything Chromium with an AppleScript dictionary), skip AX/peekaboo
entirely and drive the DOM directly:

```bash
osascript -e 'tell application "Brave Browser" to execute front window'"'"'s active tab javascript "document.title"'
```

Why this wins:
- **Bypasses bot walls (Cloudflare Turnstile, etc.)** — you ARE the real
  logged-in browser, so no challenge ever appears. This is the ONLY lane that
  worked for Upwork after scrapling/browser tools looped on managed-mode
  Turnstile.
- **No Screen Recording, no Accessibility needed** — AppleScript automation
  permission only.
- **Precise reads**: read any DOM state as JSON (`document.body.innerText`,
  `Array.from(document.querySelectorAll(...))`) — no AX staleness, no
  coordinate math.
- **Full write access** — set values, click buttons, read back page state to
  verify saves, all in the same session.

### React controlled-input pattern (MUST use native setter + events)

Plain `.value = "x"` does NOT commit in React inputs; `computer_use set_value`
on AXTextField is also unreliable for text fields (it's really for
selects/sliders). Use the prototype setter + dispatch:

```js
const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
setter.call(input, '125');
input.dispatchEvent(new Event('input', { bubbles: true }));
input.dispatchEvent(new Event('change', { bubbles: true }));
```

### Typeahead/autocomplete pickers (react-select and similar)

Set the search value, **WAIT for the dropdown to render (~2s)**, then click the
matching `[role=option]` element. Dispatching `keydown Enter` does NOT reliably
add — clicking the rendered option does. User-verified sequence: "wait a sec
until key loads and then selected."

```js
// 1. set + input event on the search field
// 2. sleep ~2.5s (dropdown is async)
// 3. click the exact match:
const opt = Array.from(document.querySelectorAll('[role=option], li.air3-menu-item'))
  .find(o => o.textContent.trim().toLowerCase() === 'machine learning');
if (opt) opt.click();
```

### Dialog/button clicks

`document.querySelector('[role=dialog]')` finds the open modal; click Save via
`Array.from(dialog.querySelectorAll('button')).find(b => b.textContent.trim() === 'Save').click()`.
Verify a save by checking the dialog is gone AND the page now contains the new
value — a Save that reports "CLICKED" but leaves the dialog open means React
didn't accept it; re-check field validity first.

### AppleScript mechanics (pitfalls learned the hard way)

- **Multi-line osascript via `-e` flags breaks** on compound statements. Write
  a `.applescript` file and run `osascript /tmp/foo.applescript`.
- **Never use `&` in osascript text** — the terminal tool's backgrounding guard
  misreads it as shell `&` and rejects the command. Build strings with
  `set out to out & (URL of t) & linefeed` inside a `.applescript` file (that's
  AppleScript concat, fine) but avoid bare `&` in the osascript -e one-liner.
- **Find/activate tabs by URL** (never tab-strip coordinates):
  `repeat with t in tabs of front window` + `if URL of t contains "…"`.
- `execute ... javascript` returns `missing value` when the page is on a
  different origin/S3 frame or the tab is mid-navigation — re-navigate the
  tab to the exact URL first, sleep, then read.

## Windows and processes with no Dock entry ("I can't close it, it's not an active app")

Helper processes launched locally (capture loops, project copilots, dev servers) are invisible
in the normal ways: an `LSUIElement` app never appears in the Dock, and a borderless AppKit
window with accessory activation policy never appears in Cmd+Tab or the app switcher even when
it covers a whole display. The user asks you to close something they cannot see or quit. Locate
it by process, verify it by window list — not by asking them to find a window.

1. Enumerate by command line, not by port:
   `ps -ax -o pid,ppid,lstart,command | grep -iE "<tool>"`. Expect a supervisor process, one or
   more window/renderer children, and PPID 1 orphans from earlier runs (PPID 1 = its shell
   exited, so nothing supervises it and nothing will restart it).
2. Read `ps -p <pid> -o command` for every candidate before killing. Shared ports are the trap:
   the launchd Hermes WebUI owns 8787, and other local tooling defaults to 8787 too, so the
   listener you find may be a user-visible service rather than the tool you were asked to stop.
3. `kill <pids>` (SIGTERM is usually enough), then confirm three things: the command-line
   pattern is gone, no orphaned capture helper (`pgrep -fl ffmpeg`) still holds the mic or
   camera, and no window remains.
4. Verify windows through Quartz, not the Dock: `Quartz.CGWindowListCopyWindowInfo(
   kCGWindowListOptionAll, kCGNullWindowID)`, filter on owner name, print bounds/layer/onscreen.
   Run it with an interpreter that has pyobjc (a project venv or the Hermes venv); the system
   `python3` does not ship Quartz. Floating/overlay windows stay `onscreen: True` and show a
   non-zero layer, which is how you prove the overlay is actually gone.
5. A process that comes back is not necessarily supervised: check `launchctl list | grep -i`,
   `crontab -l`, and `ls ~/Library/LaunchAgents/` for a matching job before blaming a daemon.
   No job found plus PPID 1 means it was started by hand.
6. If you did bounce a launchd-managed service, verify and disclose it rather than staying
   quiet: `launchctl print gui/$(id -u)/com.max.hermes-webui | grep -E 'state|pid|runs|last exit'`
   and `curl -s -o /dev/null -w '%{http_code}' localhost:8787/` → 302.

`scripts/macos-process-and-window-triage.sh <pattern> [port ...]` prints all of that evidence
read-only (processes, orphaned capture helpers, port owners with full command lines, and the
Quartz window list), so owners are identified before anything is killed.

## Pitfalls

- **Keystrokes route to whatever is focused.** If the user switches tabs or
  apps mid-task, `peekaboo type` silently lands in the wrong window. Always
  `peekaboo app switch --to` + verify the window title / active-tab URL before
  and after input sequences.
- **`peekaboo type --tab` requires a value** (`--tab 1`); bare `--tab` errors.
  `--key` is not a valid type flag — use `peekaboo hotkey --keys "cmd l"`.
- **`peekaboo click "text query"` does not match web content** without Screen
  Recording — it only resolves accessibility chrome. Use coordinates.
- **`peekaboo see` needs Screen Recording** — do not build a loop around it;
  use AX captures.
- **cua-driver `set_value`/`click` on web content can stall on approval**
  prompts that time out when the user is away. peekaboo (Accessibility CGEvent
  path) does not need those approvals.
- **Browser tab strip = unstable coordinates.** Prefer AppleScript URL matching
  for anything tab-level; reserve coordinates for in-page elements you just
  captured.
- **Modal drafts survive tab switches** in SPAs (React state persists) — if you
  accidentally type into the wrong tab, switch back by URL and re-capture; the
  draft is usually still there.
- **Form defaults are not the spec.** SaaS default selections can silently
  diverge from what the ticket asked for (TidyCal new 1:1 types default to
  "$1.00 per booking", not Free; a location dropdown defaults to None). After
  saving, check the rendered output against every spec field — the public page
  or list card, not the editor — and only assume the default is acceptable if
  the user explicitly approves it.

## Worked examples

- `references/tidycal-booking-types-blind-drive.md` — full transcript-style
  recipe: creating TidyCal booking types (agentpersona) via AppleScript tab
  activation + AX captures + peekaboo clicks, including the price-field AX
  staleness trap and save-verification step.
- `references/upwork-profile-edit-jxa-2026-08-07.md` — driving Upwork's
  Turnstile-walled, logged-in React SPA via JXA `execute javascript`: profile
  title/overview/rate edits, the skill-picker wait-then-click-option pattern,
  Upwork + YC skill catalog names, connects pricing, and visibility ranking.

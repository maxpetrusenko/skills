# Driving another Mac (mini / headless) from this one

Goal is usually "click around on that other Mac from here". Two things decide whether
that is possible right now: what the remote OS *allows*, and whether its GUI session is
unlocked. Check both before promising anything.

## Pre-flight probe (always first)

```bash
ssh -o ConnectTimeout=8 <alias> 'hostname; whoami; sw_vers -productVersion; stat -f%Su /dev/console'

ssh <alias> 'export PATH=$HOME/.local/bin:/opt/homebrew/bin:$PATH; \
  for b in node npm python3 hermes claude codex code uv gh gbrain cua-driver; do \
    printf "%-12s %s\n" "$b" "$(command -v $b || echo MISSING)"; done'
```

- **A non-interactive SSH shell does not source the login rc files**, so `~/.local/bin`
  and `/opt/homebrew/bin` are missing from PATH and every installed tool reports MISSING.
  Export PATH inside the probe itself; never conclude a tool is absent from a bare
  `command -v` over SSH.
- `stat -f%Su /dev/console` names the user of the GUI session. Sharing, TCC grants and
  AppleScript automation all attach to that session, not to your SSH login.
- Reachability: `nc -z -G 4 <alias> 22` and `... 5900` for SSH and Screen Sharing.

## The three routes in

1. **SSH — files, installs, CLI work.** No TCC involved, always the first choice.
2. **Screen Sharing (VNC 5900).** Useful for *seeing* the remote screen; whether clicks
   land is a separate permission. A window titled `<host> – Locked`, or a frame whose
   clock/status line is older than `date`, means the remote session is locked or the
   frame is a stale image: nothing you click will move the remote cursor. Verify by
   reading a timestamp in the capture against the current time before acting.
3. **cua-driver on the remote** (`cua-driver permissions grant`, then `serve`/daemon).
   The only route that gives real clicks without consuming the user's screen — but
   Accessibility, Screen Recording and Automation are TCC grants that can only be
   approved **inside the remote GUI session**. `cua-driver permissions status` reports
   `unknown` when no daemon runs under the driver's own identity, so do not read that as
   "granted" or as "denied".

## Rules that save a whole turn

- **Bound every remote `osascript` with `timeout`.** Driving another app from an SSH
  shell needs an Automation grant; without one the call stalls on a prompt nobody can
  answer and holds your tool call for as long as you let it. One stall is the answer —
  that bridge is not open yet. Do not retry it in a loop.
- **Never type the remote account password** and never ask for it in chat. Unlocking the
  remote, and every TCC "Allow", is the user's click at that machine.
- **Ask for one deliberate human pass instead of many small ones**: unlock the remote,
  run `cua-driver permissions grant` and click Allow (Accessibility + Screen Recording +
  direct-capture consent), and add the driver to Full Disk Access. After that pass the
  agent drives the remote without Screen Sharing at all.
- **Installing GUI apps on a disk-tight remote without sudo:** put them on another volume,
  not `/Applications`. Check the DATA volume first (`df -h /System/Volumes/Data` — `/` is
  the sealed system volume and reports numbers that do not reflect free space), then:

  ```bash
  curl -sSL -o /Volumes/<vol>/tmp/app.zip <url>     # -sS so a failure is visible
  ditto -x -k /Volumes/<vol>/tmp/app.zip /Volumes/<vol>/Applications
  ln -sf "/Volumes/<vol>/Applications/App.app/Contents/Resources/app/bin/<cli>" ~/.local/bin/<cli>
  ~/.local/bin/<cli> --version                      # proof it launches
  ```

- **Some installers cannot be fetched headlessly at all.** The macOS build of Okta Verify,
  for example, ships either through the Mac App Store or as a PKG from the tenant's admin
  console (Settings > Downloads); there is no public direct download. Recognise the shape:
  App-Store-only or admin-console-only means a GUI step (signed-in Apple ID) or an admin
  credential — plan for it instead of hunting mirrors.
- **You usually do not need sudo to install an app.** `test -w /Applications` first: an
  admin account reached over SSH can often write there directly. Only fall back to
  `~/Applications` or another volume when the check fails.

## Your SSH user is not the desktop user

A managed or shared Mac frequently has one account for the GUI session and another for
remote access — `stat -f%Su /dev/console` names the desktop user, `whoami` names yours.
When they differ, no amount of permissions on *your* account buys GUI control:

- TCC grants are per user, and an SSH session has no WindowServer connection, so a
  driver launched from it cannot capture or click the console session's screen at all.
- `launchctl asuser <console-uid> <cmd>` is the usual escape hatch and it fails:
  `Failed to get user context: 1: Operation not permitted`. Bootstrapping into another
  user's GUI domain needs root (`sudo -n true` tells you in one line whether you have it).
- Consequently the only two working bridges are **Screen Sharing control held by the
  console user** and **a driver/agent process running inside that console session**
  (user LaunchAgent or LoginItem, or a Hermes install under that account). Neither can be
  started from your SSH shell.

So plan the hand-off instead of fighting it:

1. Do everything that does not need the GUI over SSH — install the driver app, copy the
   agent CLIs, stage helper scripts, verify signatures.
2. Stage ONE double-clickable helper for the console user and tell them where it is
   (`/Users/Shared/<name>.command`, `chmod +x`, `bash -n` it first). It should run
   `cua-driver permissions grant`, print `permissions status --json`, and open the three
   privacy panes so the human only clicks Allow and `+`. Full Disk Access for interpreters and
   the shell cannot be scripted either — nothing in TCC accepts an "add this binary" call, so
   `open "x-apple.systempreferences:com.apple.preference.security?Privacy_AllFiles"` and print
   the exact paths to add (`/usr/bin/python3`, `$(command -v node)`, `Terminal.app`). Claims of
   "I granted python/node/terminal Full Disk Access" are false unless a human clicked `+`.
3. Report the boundary plainly: which steps are done, which one needs their click, and
   why an SSH-launched process cannot do it. Do not ask for the account password.

### Bridging the driver into the console session (the route that actually works)

A `cua-driver` process owned by the console user, started by a LaunchAgent in that user's
`gui/<uid>` domain, has both the WindowServer connection and the TCC grants. Two surfaces
make it reachable from your SSH account:

- **HTTP bridge you own (the dependable one).** A LaunchAgent in `gui/<uid>` running a small
  python HTTP server bound to 127.0.0.1, token-checked, that shells one
  `cua-driver call <tool> '<json>'` per request. It runs as the console user, so it has both
  the WindowServer connection and that user's TCC identity, and it can open the daemon's unix
  socket (`~/Library/Caches/cua-driver/cua-driver.sock`) that your SSH account cannot. Reach it
  with `ssh -L <port>:127.0.0.1:<port> <host>`; require `GET /health` = 200 before claiming
  control. Whitelist tool names from `cua-driver list-tools` rather than passing arbitrary argv,
  and keep the token in a file in the shared dir instead of printing it.
- **Do not assume the MCP-over-HTTP env vars produce a listener.** `cua-driver mcp` with only
  `CUA_DRIVER_RS_MCP_HTTP_PORT` (+ `CUA_DRIVER_RS_MCP_HTTP_TOKEN`) exits immediately —
  reproduced on the local Mac, not just the remote — and `cua-driver --help` / `serve --help`
  document no HTTP flags, so there is nothing to find by reading the help. Under `KeepAlive` the
  symptom is a crash-loop: `launchctl list` shows the job, the log fills with the same
  "new version available" banner every few seconds, and no port is open. **Read the agent's
  `StandardErrorPath` log before believing a LaunchAgent is working.**
- **CLI one-shots.** `cua-driver list-tools`, then `cua-driver call <tool> '<json>'` — what the
  bridge runs, and usable directly when you already have a shell inside that session.

The daemon's unix socket lives under the console user's home
(`~/Library/Caches/cua-driver/cua-driver.sock`), which your SSH account cannot read, so the
shared route is the HTTP listener plus a tunnel — not `sudo`. Verify before promising
anything: `curl -s -m 5 -o /dev/null -w '%{http_code}' http://127.0.0.1:<port>/`; a
LaunchAgent that failed to load leaves the port closed, and its `StandardErrorPath` log in
the shared dir says why.

Fold the whole hand-off into ONE helper so it is a single double-click: `permissions grant`,
write+bootstrap the LaunchAgent with a freshly generated token (write the token to a file in
the shared dir rather than printing it), print `permissions status --json`, and copy the
artifacts you need to review into `/Users/Shared/<dir>`. Ship the helper as data (see the
base64 note in `hermes-agent-operations` pitfall 23) — a body containing `launchctl bootout`
is refused when your local command line names the file.

Know the tool families before designing around pixels: `browser_prepare`, `browser_navigate`,
`browser_click`, `browser_type`, `browser_set_input_files` (the reliable way to attach files
to a web upload without driving a native file picker), `get_browser_state`, plus the
screenshot / click / type / key tiers. When the console user is driving their own Safari, an
AX click plus `browser_set_input_files` beats reproducing their login elsewhere — the session
and any recorder tied to that machine stay intact.

### Running a script as the console user (no Terminal typing)

`launch_app` with the Terminal bundle and a `.command` path executes that script **as the
console user inside their GUI session** — the shell you otherwise do not have:

```bash
/Users/Shared/<bridge>.sh launch_app '{"bundle_id":"com.apple.Terminal","urls":["/Users/Shared/collect.command"]}'
```
- chmod 755 the file and give it a `#!/bin/bash` shebang; `.command` (not `.sh`) is what makes
  the double-click/open path run it.
- This is how you copy artifacts out of the console user's home, fix permissions, or run any
  one-shot command there — far cheaper than typing into a Terminal window whose AX tree the
  driver cannot even resolve.
- For anything you need repeatedly, still prefer the HTTP bridge; treat `launch_app` as the
  one-shot escape hatch.

### Bridge mechanics that cost a turn each

- **Never inline JSON into an ssh one-liner.** `["cmd","shift","g"]` inside `zsh` produces
  `bad pattern: keys:[cmd`. Write the args to a file and post them:
  `run <tool> @/tmp/args.json` → `curl --data-binary @/tmp/body.json`.
- **`get_window_state` without `screenshot_out_file` returns the raw base64 PNG in stdout**, no
  elements at all. Pass `screenshot_out_file` and it returns the structured JSON.
- **The bridge truncates large stdout** (a 2,000-char cap per field or an overall cap on the
  envelope), so a Safari AX dump becomes invalid JSON. Always request the screenshot to a file
  and filter elements on the remote host with a tiny script (role/label/bounds only), pulling
  the PNG back separately for vision.
- **Whitelist the tools before the helper is installed**, because you cannot restart a
  LaunchAgent owned by another user — a missing name answers `tool not allowed: <name>` forever.
  Recreate the whitelist to cover `get_desktop_state`, `get_window_state`, `list_windows`,
  `list_apps`, `click`, `type_text`, `hotkey`, `bring_to_front`, `launch_app` first.
- **The token file lives in the shared dir and is re-read per request**, so if the user deletes
  that directory you can recreate it plus a new token from your SSH account and keep using the
  running bridge — no reinstall, no restart.

### Native file panels are the weak point

An `NSOpenPanel` opened by Safari comes back `ax_window_unresolved` /
`window_id_not_found`, and any floating overlay (a time tracker, a media window) takes
frontmost so `cmd+shift+g` and typed paths never reach the panel; `bring_to_front` then
refuses with `ambiguous_window_target` when the app owns several windows. Do not build a
flow that depends on typing into a native panel. Use the web app's own file input
(`browser_set_input_files`) where the browser is Chromium, and otherwise hand the absolute
paths to the user.

## Proving control through a shared window

Screen Sharing can show a live, unlocked desktop and still refuse your input, so "the picture
updates" proves nothing. Every input the tool sends there is reported as
`effect: "unverifiable"` / "not driver-verified", and a foreground keystroke is delivered as a
global event that may reach the *local* frontmost app rather than the remote screen — a `cmd+t`
that fronted Finder and opened no Safari tab means the remote never received it.

- Judge only by a change your input alone could have caused: a new tab, a picked menu item, a
  viewport that scrolled. A file dialog closing at the same instant the user started their own
  upload proves nothing.
- Background input to a Screen Sharing window is often refused outright with
  `same_pid_keyboard_ambiguity` because the app owns more than one eligible window. That is the
  tool guarding the sibling window, not a missing permission — do not read it as "no control"
  and do not loop escalations around it.
- When proof is absent, stop and ask the user to enable control in that window, and keep working
  the parts that need no GUI (file checks, log/Notion updates, staged helpers).

## The console user's home is not yours to read

`ls /Users/<console-user>` can succeed while `/Users/<console-user>/Desktop` and
`~/Library/Cookies` return Permission denied. Plan around it:

- No cookie-jar shortcut. You cannot borrow the console user's logged-in browser session and
  replay its requests over HTTP from your SSH account.
- For artifacts you must inspect (upload bundles, generated zips, exported PDFs), ask the console
  user to copy them into `/Users/Shared/<dir>` — world-writable, no sudo, no TCC grant — and
  review from there.
- **`chmod -R o+rX <project>` inside their home still gives you nothing** while the ancestors
  are `700`. Grant traverse on the path, not the home: `chmod o+x ~/Documents ~/Documents/<proj>`
  then `chmod -R o+rX <proj>`, and confirm with an actual `ls` from your SSH account.
- Flatten the artifacts into the shared dir instead of fighting permissions — a `find -size
  -200M -exec cp` into `/Users/Shared/<dir>` is more reliable than any chmod chain, and keeps
  multi-GB recordings where they are.

## Moving an app or CLI between two Macs (no download)

Max's standing rule: **work out what you need, then check every Mac he already has before
fetching anything** — the local Mac, the mini, the remote target. Copy, do not re-download; a
binary whose install you have already seen work is worth more than a fresh fetch. Also confirm
*which* host owns the job before installing: a task tied to a remote machine does not belong on
the mini just because it is easier to reach.

When the tool already exists on another machine of the same architecture, copy it instead
of re-downloading — faster, and it keeps a binary whose install you know works:

```bash
# app bundle: tar over ssh preserves the bundle, signature and resource forks
tar czf - -C /Applications MyApp.app | ssh host 'cd /Applications && tar xzf -'

# single CLI: check the arch first, then stream it
file ~/.local/bin/tool            # want: Mach-O 64-bit executable arm64
cat ~/.local/bin/tool | ssh host 'cat > ~/.local/bin/tool && chmod +x ~/.local/bin/tool'
```

Verify with `codesign -v /Applications/MyApp.app` (silent = valid) and by running the CLI's
`--version` on the target. `tar`/`cat` over SSH leaves no `com.apple.quarantine` xattr — the
only source of it is a browser or app that sets it — so no Gatekeeper prompt appears; check
with `xattr -l` if the app refuses to launch. Symlink the CLI into `~/.local/bin` and add a
short probe to the pre-flight list so a later session sees it as present.

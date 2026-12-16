# Headless Mac: remote screen is black, frozen, or keeps reconnecting

Symptom classes — they have different causes, so classify first:

| Symptom | Meaning |
|---|---|
| TCP connects, no banner / auth list for many seconds | no attachable session: loginwindow has nothing to serve |
| Banner fast, viewer connected, screen black | session may be fine, framebuffer is missing |
| Desktop appears, then "reconnecting" / flicker | viewer is being torn down repeatedly (display destroyed under it) |

## Layer checks, in order

```sh
# 1. Is there a GUI session at all, and for which uid?
dscl . -list /Users UniqueID | awk '$2>=500 && $2<600'   # ssh account is often NOT the GUI account
launchctl print gui/<uid> | head -3                       # absent / "Operation not permitted" = no session
ps -Ao pid,user,etime,comm | awk '$2=="<gui-user>"' | grep -E "Dock$|Finder$|SystemUIServer$"

# 2. Is there a framebuffer?  (the decisive check)
system_profiler SPDisplaysDataType | sed -n '/Displays:/,$p'
#   -> "Screen Sharing Virtual Display ... Main Display: Yes"  = display exists
#   -> section absent entirely                                  = no display, so any viewer is black

# 3. Is a viewer attached, and how many times has it re-attached?
netstat -an -p tcp | grep '\.5900'              # count ESTABLISHED vs TIME_WAIT
#   many TIME_WAIT peer ports = the client is reconnecting in a loop, not one stable session
```

## What the logs tell you

```sh
log show --last 5m --style compact --predicate 'process == "WindowServer" AND eventMessage CONTAINS "VirtualDisplay"'
log show --last 5m --style compact --predicate 'process == "screensharingd"'
```

| Line | Reading |
|---|---|
| `VirtualDisplay::set_display_state ... target_state=on` repeating with new `display_id`s | displays are being created and destroyed continuously — churn, not a stable screen |
| `VirtualDisplay::set_display_state ... target_state=off` then `[ Display:Config ] display 0xNN removed` while a viewer is attached | the display was torn down under the viewer; that is the disconnect / flicker |
| `screensharingd: did not find display N - create context` + `add entry to display cache` | screensharingd rebuilt its own cache because the display it expected was gone |
| `replayd` / capture client `disconnected, successfully stopped active session` right before a crash report | a capture session ended; check the `.ips` reports for the matching entry |

Crash-signature reading for WindowServer: an `EXC_BAD_ACCESS` fault at a garbage address in
space/session teardown (`connWillDestroySpaceProc`, `PKGSpaceDestroy`,
`spaces_will_destroy_session_callback`) is the session/space machinery failing, NOT someone
sending a signal — a `killall` shows as an orderly termination, not a segfault. One crash report
plus a stable pid afterwards is not a "crash loop"; count the `.ips` files in the window (and
remember your own `killall -HUP` produces new pids with no crash report at all) before calling it
one.

## Display options, most reliable first

1. **Physical display or an HDMI dummy plug.** Removes the dependency on a virtual display
   entirely, so the login window, autologin and every reconnect have something real to draw on.
   Treat it as the default for a headless Mac that must be operated remotely and reliably.
2. **One High Performance Screen Sharing connection** (the mode that provisions its own persistent
   virtual display), single viewer, 1920x1080 over wired Ethernet before trying 4K. The host-side
   toggle lives in System Settings → General → Sharing → Screen Sharing (options), which needs the
   GUI — hand it to the user rather than guessing a `defaults` key.
3. **Never overlap viewers during recovery.** Each connect/disconnect cycle is what destroys and
   rebuilds the virtual display; a second client, or one client stuck retrying, keeps the churn
   alive.

These are ordered by expected reliability, not proven on a given host: verify with the display
list (step 2 above) and the churn counter before telling anyone the screen is fixed.

## Hard rules while a demo or recording is in flight

- Enumerate what is running BEFORE any service action:
  `pgrep -fl "recorder_backend|TaskRecorder|<demo harness>"` plus whatever guard script the harness
  ships. A guard refusing to start means the box is busy, not broken.
- Do not kill `replayd`, `cua-driver`, `screensharingd` or WindowServer to "clear" a black screen
  while a human or an agent is mid-demo; that is the capture stack the demo depends on.
- Timestamp attribution: host logs and crash reports are local time while agent transcripts are
  UTC. Convert before correlating, and report a timing correlation as a correlation.

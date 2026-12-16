# Headless Mac: no display attached (the black-screen class)

Use when a remote Mac answers on 5900, accepts a Screen Sharing/VNC login, and then shows a
black desktop — or when `screencapture` / ffmpeg `avfoundation` fail with "could not create image
from display". Everything here is read-only unless a fix is explicitly approved.

## Signal table

| Observation | Means |
|---|---|
| `system_profiler SPDisplaysDataType` prints GPU info and NO `Displays:` section | zero displays attached — nothing to composite or capture |
| `screensharingd`: `did not find display N - create context` | same fact, server side: the viewer got a session but no framebuffer |
| `who` empty but `launchctl print gui/<uid>` healthy with Dock/Finder running | the *session* is fine; only the display is missing |
| `VirtualDisplay ... current_state=on target_state=off`, ids incrementing | displays created/torn down per client connection — fragile by design |
| `who` shows the console user, `/dev/console` owned by them | session alive; do not touch it |
| Screen Sharing window renders but clock in the frame is stale | a frozen image of a locked session, a different fault |

Two facts that look contradictory and are not: a *virtual* display can be advertised by the
system profiler while WindowServer's focus chain still reports `display: null`. Trust the
per-display list plus the live capture probe, not one line of either.

## Probe order

```sh
# 1. displays attached (the decisive read)
system_profiler SPDisplaysDataType | sed -n '1,40p'

# 2. session reality, independent of the display
who; stat -f%Su /dev/console
launchctl print gui/$(stat -f%u /dev/console) 2>/dev/null | head -5
pgrep -l 'Dock|Finder|SystemUIServer'

# 3. server-side view (root)
log show --last 10m --predicate 'process == "screensharingd"' | tail -40
log show --last 10m --predicate 'process == "WindowServer"' | grep -iE 'display|virtualdisplay|destroy|space' | tail -40

# 4. crash evidence
ls -lt /Library/Logs/DiagnosticReports/WindowServer*.ips | head -3
```

A `.ips` file is two JSON documents back to back: a one-line header, then the body with
`exception`, `faultingThread`, `asi` and the thread backtrace. Read `exception.type`
(`EXC_BAD_ACCESS` + `KERN_INVALID_ADDRESS` is a real fault; a clean `SIGTERM` from a restart is
not) and the top frames — a stack that begins in space/session teardown (`connWillDestroySpaceProc`,
`PKGSpaceDestroy`) is a WindowServer bug path, not an automation mistake.

## What NOT to conclude

- **"A capture client disconnected, so a recording must have ended."** Check whether a recorder was
  actually writing at that second (its own log/metadata). Capture clients and Screen Sharing
  open and close CGS connections constantly.
- **"The agent's command at that minute caused it."** Read the commands from its transcript: a
  read-only probe next to a crash proves adjacency only, and probing is what anyone watching a
  dying host does.
- **"Restarting WindowServer will re-attach a display."** It ends the user's session and can leave
  two `loginwindow` instances fighting over a display that was never there.
- **"0 displays is a permissions problem."** TCC failures produce specific capture errors, not an
  empty display list.

## Remediation ladder (cheapest durable first)

1. Physical display, or an HDMI/DisplayPort dummy plug on the headless box: permanent framebuffer,
   survives reconnects and reboots, recorder stays valid.
2. Apple High Performance Screen Sharing (host toggle) with exactly one connected client, when
   hardware is impossible — a virtual display that persists only while that client is attached, so
   it is incompatible with a second viewer or a mid-run reconnect.
3. Never "fix" a display by restarting `WindowServer`, `screensharingd`, `loginwindow`, or the box
   while a demo, narration, or recording is in flight. Ask, name the blast radius, wait.

---
name: macos-power-and-restart-ops
description: "Use when managing macOS restarts or diagnosing an app wipe."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [macos, pmset, power, restart, forensics, unified-log, loginwindow]
    related_skills: [secret-handling-in-terminal-pipelines, macos-storage-and-volume-ops, hermes-agent-operations]
---

# macOS power events and restart forensics

Two jobs live here: changing what the Mac does on a schedule (restart, wake, sleep,
shutdown), and proving what actually happened when a machine's apps all vanish.

## Find the mechanism BEFORE changing anything

A daily restart on macOS is a repeating POWER EVENT, not a launchd job and not a cron
entry. Read the power schedule first:

    pmset -g sched      # "Repeating power events: restart at 6:00AM every day"
    pmset -g custom     # sleep / displaysleep / disksleep, AC vs battery

`pmset -g sched` answers to a non-root shell, so the first pass costs nothing and needs no
password. Only when that block is absent do you sweep the other schedulers — `crontab -l`,
`~/Library/LaunchAgents`, `/Library/LaunchAgents`, `/Library/LaunchDaemons`, then grep those
plists for `shutdown -r` / `reboot` / `osascript ... restart`.

Sweeping launchd and cron first is the wrong order: the schedule is not there, it finds
nothing, and the negative result makes the actual mechanism look unexplained. Keep the grep
scoped to those directories — a recursive grep over `~/Desktop` or `$HOME` runs past the
foreground timeout and returns nothing useful.

## The change is root-gated

    sudo pmset repeat cancel                       # clears ALL repeating power events
    sudo pmset repeat restart MTWRFSU 06:00:00     # restart daily at 06:00
    sudo pmset repeat wake MTWRFSU 08:00:00        # wake daily at 08:00

- Day letters are `M T W R F S U` (R = Thursday, U = Sunday).
- **There is no cancel-one-event form.** `repeat cancel` wipes the whole repeating set, so
  re-set any event the user still wants in the same change, and say so in the report.
- **Verify with a second `pmset -g sched`.** A cleared schedule prints no
  `Repeating power events:` block at all — the absence of the section is the proof, not a
  blank line inside it. Read it twice; a single read taken before the write proves nothing.
- After a cancel, `pmset -g sched` still shows one-shot `wake` alarms registered by system
  daemons (calaccessd, donotdisturb, acmd). Those are not user schedules — never report them
  as leftovers of the restart event.

Report shape: the mechanism verbatim (`Repeating power events: restart at 6:00AM every
day`), the change applied, one post-change verification line. Cause, fix, proof — the user
wants the answer, not the investigation log.

If root is not available to you, hand over the exact one-liner and say it once; see
`secret-handling-in-terminal-pipelines` for why `sudo -S` piping is refused and why the
machine's login password is not retrievable from any vault this fleet can read.

## Forensics: every app died and the machine never rebooted

A scheduled restart QUITS EVERY GUI APP FIRST, then reboots. If a quit is blocked (an app
with unsaved state, an interpreter holding a dialog) or nobody answers the prompt, the
session can sit for HOURS with every app dead and the machine still up. App death is
therefore NOT evidence of a crash, a panic, or a reboot — separate the cases before
attributing anything, including before attributing it to your own earlier commands:

    sysctl -n kern.boottime; uptime; last reboot | head -5
    log show --last 3h --predicate 'eventMessage CONTAINS "logout state:"' --style compact

The logout state machine is the cheapest single query for "what killed my apps":

    06:10:00  loginwindow: logout state: StartGUIAppsQuit   <- apps begin dying here
    ...stall...
    09:05:56  loginwindow: logout state: LogoutCanceled      <- user hit Cancel; apps stay dead

| Evidence | Reading |
|---|---|
| boot time unchanged, `uptime` older than the event, `StartGUIAppsQuit` with a later `LogoutCanceled` | a scheduled or manual restart/logout cycle killed the GUI apps and was cancelled or stalled. Nothing crashed. macOS relaunches only the apps it tracks (Finder, Terminal, browsers); the rest stay closed. |
| new `kern.boottime` + fresh `last reboot` entry | a real reboot or panic; now hunt the cause |
| no logout-state transition, apps gone anyway | a genuine kill — `log show --last 30m --predicate 'eventMessage CONTAINS "termination reported by launchd"'` |

- `Logout was canceled, exit with no action` together with `cancelLogoutForRequestor ...
  _terminatingApps or finder so cancelling logout` confirms the interrupt dialog was answered
  Cancel after the apps had already quit.
- Runaway `mdworker` SIGKILLs ("exited due to SIGKILL | sent by mds") are Spotlight indexing
  churn. They look alarming in a kill-filtered log and are normal — never report them as the
  cause of a user-visible app wipe.
- Read-only inspection (`pmset -g`, `log show`, `security dump-keychain`, `ps`) cannot close
  user apps. Compare boot time and the logout-state line before accepting or deflecting blame
  for a fleet-wide app wipe.
- The stalled-quit state also means ssh and non-GUI work keep succeeding while every
  user-facing app is dead. "The host is reachable" is not evidence the session is healthy.

## GUI session vs display: the session is up but nothing renders

A Mac can have a complete logged-in session (Dock, Finder, SystemUIServer all running as the
GUI user) and still show a black screen remotely, because the session has no framebuffer.
Separate the three layers before touching anything:

    stat -f %Su /dev/console                                    # who owns the console
    dscl . -list /Users UniqueID | awk '$2>=500 && $2<600'       # uid per account
    launchctl print gui/<uid> | head -3                          # absent / not-permitted = no session
    system_profiler SPDisplaysDataType | sed -n '/Displays:/,$p' # NO Displays section = no framebuffer

- `launchctl asuser` takes the numeric uid, and the GUI account is often NOT the ssh account
  (a box where `ssh <host>` lands in uid 501 while the desktop runs as uid 502). Resolve the
  mapping first; an `asuser` against the wrong uid silently does nothing and looks like a
  failing session.
- Autologin and FileVault decide whether a headless Mac reaches a session unattended at all:
  `fdesetup status` must be `Off` (a FileVault pre-boot unlock screen cannot be rendered or
  typed into over VNC), and `defaults read /Library/Preferences/com.apple.loginwindow` names the
  auto-logged-in account when `autoLoginUser` is set. A `gui/<uid>` session with Dock and Finder
  running is proof autologin fired — do not keep hunting for a login problem after that.
- **Restarting WindowServer is a LOGOUT.** `launchctl kickstart -k system/com.apple.WindowServer`
  is refused under SIP; the shape that does work is `killall -HUP WindowServer`, and it tears
  down every session on the box. Never use it as a probe while a human is logged in or an agent
  is driving the GUI: it costs them their desktop and their in-flight work, and it does not
  create the missing display.
- A reboot is not a cheaper diagnostic than reading the logs. Capture state first (what is
  running, what is recording, what the user has open), say what the reboot will destroy, and
  get agreement before doing it.
- State the evidence, not a new theory per turn. When two hypotheses fit, name both, say which
  check discriminates them, and run that check. A confident culprit called from a single
  absence ("that process is not running") has to be retracted — absence on the target is not
  evidence about an agent that drives the target over ssh.

Deeper ladder for a remote screen that is up but black, including viewer-churn counting and
what each `VirtualDisplay` / `screensharingd` log line means:
`references/headless-screen-sharing-display.md`.

## Pitfalls

1. Sweeping launchd/cron before `pmset -g sched` — the schedule lives in pmset, and the sweep's
   empty result makes the real mechanism look like a mystery.
2. Reading "all my apps closed" as a crash. Check boot time first; only then look for kills.
3. Running a broad recursive grep across `~/Desktop`/`$HOME` looking for the scheduler — it
   exceeds the foreground timeout and finds nothing. Stay in the LaunchAgents/LaunchDaemons dirs.
4. Re-enabling a daily restart without asking what it was for. A restart that stalls in the quit
   phase leaves the machine unusable for hours, so a schedule whose purpose is unknown is a
   liability, not a convenience.
5. Assuming `pmset repeat cancel` is unprivileged. It is not; plan the root path or hand over the
   command.
6. Restarting WindowServer, screensharingd, loginwindow or rebooting a box a human is actively
   using, as "recovery". Those are session-destroying actions, not diagnostics — the desktop and
   any live demo die with them, and the evidence you wanted is gone.
7. Reading "the port is open and a viewer is connected" as "the GUI works". An ESTABLISHED 5900
   socket with zero displays attached IS the black-screen state; check the display list, not the
   socket.

## Support files

- `references/pmset-command-surface.md` — the pmset subcommands worth knowing for host power
  work (`-g` readings, repeat/schedule forms, AC-vs-battery scoping), with the ones that need
  root marked.
- `references/headless-screen-sharing-display.md` — diagnosing a Mac whose session is up but the
  remote screen is black, frozen or repeatedly reconnecting: layer checks, viewer-churn metrics,
  log predicates, and the display options in reliability order.

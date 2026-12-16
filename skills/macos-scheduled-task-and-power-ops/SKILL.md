---
name: macos-scheduled-task-and-power-ops
description: "Use when a Mac reboots, wakes, or runs work on a schedule."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [macos, pmset, launchd, cron, scheduling, power-management]
    related_skills: [secret-handling-in-terminal-pipelines]
---

# macOS scheduled tasks and power events

Class-level skill for "what makes this Mac *reboot | wake | sleep | run X* on a schedule, and change it". Four independent subsystems can do it and none of them knows about the others; the user's mental model
is almost always "a cron job", which is the least likely of the four.

## Inventory the schedulers in this order

Run `scripts/list-schedulers.sh` for the whole pass at once, or these by hand. Order matters: the first two
commands answer most power questions.

1. **`pmset -g sched` — FIRST, for anything about the host rebooting, waking, or powering on.**
   Repeating events print as `Repeating power events: restart at 6:00AM every day` / `wake at ...`. They are
   installed by `sudo pmset repeat <restart|wake|poweron|sleep> <days> <HH:MM:SS>` and appear in NO launchd
   plist and NO crontab. Searching launchd and cron first is the standard wrong start and burns the call
   that answers the question.
2. **`pmset -g custom`** for the settings themselves (`sleep`, `displaysleep`, `disksleep`, `womp`, `standby`).
   A Mac that sleeps or spins down disks on a cadence nobody asked for is a settings problem, not a job.
3. **launchd** — `~/Library/LaunchAgents` (per-user), `/Library/LaunchAgents` (all users, GUI session),
   `/Library/LaunchDaemons` (system, no login required). Read `StartCalendarInterval` (wall-clock),
   `StartInterval` (periodic), and `RunAtLoad`. A plist existing is not the same as the job being loaded.
4. **`crontab -l` plus `/etc/crontab`.** A crontab can exist on a host where the paths it references do not,
   so its entries fail silently forever: a crontab's presence proves nothing about what actually runs.
5. **Attribute the change, don't just find the schedule.** `grep -rl -E 'pmset repeat|shutdown -r|/sbin/reboot'`
   across the scheduler dirs and the user's `~/.hermes/scripts` names the script that installed it.
   **Bound that grep to those directories.** A recursive grep across a desktop/archive tree is hundreds of GB
   and hits the tool timeout with zero result; narrow the path set instead of raising `timeout=`.

If the four sources contain nothing that explains the symptom, say which four you checked rather than
asserting nothing exists — a third-party updater can install a launchd job whose name mentions neither
reboot nor schedule, so list what is loaded.

## Changing or pausing

- **Repeating power events:** `sudo pmset repeat cancel` clears **all** of them — there is no per-event
  delete. Read `pmset -g sched` first so you can report exactly what was removed, then re-add what is still
  wanted: `sudo pmset repeat restart MTWRFSU 06:00:00` (day letters are `M T W R F S U`).
- **launchd:** unloading is not disabling. `launchctl bootout gui/$UID/<label>` stops a loaded job now, and
  **editing or deleting the plist does NOT stop a job already loaded this session**. Persist the stop with
  `launchctl disable gui/$UID/<label>`. Domain matters: `~/Library/LaunchAgents` and `/Library/LaunchAgents`
  live in `gui/$UID`, `/Library/LaunchDaemons` in `system`.
- **cron:** edit or comment the line. A trailing `# SOME_NAME` marker is this fleet's convention for an
  agent-owned entry.
- **"Pause" means reversible.** Give the removal AND the exact restore command, and say plainly whether
  anything needs a restart to take effect.

## Root is the real blocker — establish the privilege path before promising the change

Every change above needs root, so test the path up front instead of discovering it at the last step:

```sh
sudo -n true                              # non-zero = password required
ls -A /etc/sudoers.d                      # empty dir = no NOPASSWD grant
test -f /etc/pam.d/sudo_local             # absent = Touch ID for sudo NOT enabled
grep -c '^SUDO_PASSWORD=' ~/.hermes/.env  # 0 = the agent has no approved root path
```

Piping a password into `sudo -S` is blocked by the tool gate as password guessing — it is the wrong shape
and another wrapper gets the same block. When no path exists, do not go hunting for the machine login
password in Doppler, Bitwarden, or `security dump-keychain`; a Mac account password is normally in none of
them, and each probe costs a call. Report the cause, hand over the exact one-liner, and name
`SUDO_PASSWORD=` in `~/.hermes/.env` once as the durable unblock so the next request of this class can be
completed unattended. Full rule and block text: `secret-handling-in-terminal-pipelines` → "Local root on a Mac".

## Report shape

Cause, the exact command ("applied" or "run this"), and one verification line (`pmset -g sched` re-read, or
`launchctl print` state). Do not narrate the search — the user wants the cause and the proof, and a long
diagnosis before naming the cause draws "why so long".

## Verification checklist

- [ ] `pmset -g sched` read before AND after any power-event change.
- [ ] All four scheduler sources enumerated; the responsible one named explicitly.
- [ ] Privilege path tested; if absent, the user-runnable command given verbatim.
- [ ] Reversibility stated (what was cancelled/disabled, and how to restore it).

## Support files

- `scripts/list-schedulers.sh` — read-only one-pass inventory of pmset power events, launchd jobs, cron,
  schedule-mutating scripts, and the available sudo path on this host.

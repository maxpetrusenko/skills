# pmset command surface for host power work

Only the subcommands that come up when auditing or changing a Mac's power behaviour.
`man pmset` is authoritative for the full flag list.

## Read-only (no root)

| Command | What it answers |
|---|---|
| `pmset -g sched` | repeating power events (restart/wake/sleep) + upcoming one-shot alarms |
| `pmset -g custom` | per-power-source sleep settings (AC and battery blocks, printed twice) |
| `pmset -g batt` | battery percentage, charging state, "AC attached" |
| `pmset -g assertions` | which processes hold wake/sleep asserts — answers "why won't it sleep" |
| `pmset -g log` | power-event history (sleep/wake/restart causes); long output, page it |
| `pmset -g` | everything above in one dump |

Sleep value `0` means NEVER for that setting, e.g. `sleep 0` + `displaysleep 0` on a machine
that must stay awake while serving.

## Changing settings (root)

Scope the change to a power source, or leave it unscoped for all:

    sudo pmset -a  <setting> <value>    # all power sources
    sudo pmset -b  <setting> <value>    # battery only
    sudo pmset -c  <setting> <value>    # charger/AC only

Common settings: `sleep`, `displaysleep`, `disksleep`, `hibernatemode`, `standby`,
`powernap`, `womp` (wake on LAN), `tcpkeepalive`, `autopoweroff`.

## Repeating events (root)

    sudo pmset repeat cancel
    sudo pmset repeat restart MTWRFSU 06:00:00
    sudo pmset repeat wake    MTWRFSU 08:00:00
    sudo pmset repeat sleep   MTWRFSU 23:30:00
    sudo pmset repeat poweron MTWRFSU 07:00:00

- Day letters `M T W R F S U`; `R` is Thursday, `U` is Sunday. Any subset is valid, e.g. `MTWRF`.
- One repeating event per type — setting a new `restart` replaces the old one, while `cancel`
  clears everything, so re-state the events that must survive.
- Re-verify with `pmset -g sched`; the cleared state shows no repeating-events block.

## One-shot events (root)

    sudo pmset schedule wake     "09/25/2026 06:00:00"
    sudo pmset schedule shutdown "09/25/2026 22:00:00"
    sudo pmset schedule cancelall

One-shot events appear under `Scheduled power events:` with the requesting daemon named in the
`by '<bundle-id>'` field — that attribution is how you tell a system-daemon alarm (calaccessd,
dont-disturb, acmd) apart from a user schedule worth reporting.

## Why a scheduled restart can kill every app and not reboot

A scheduled restart quits all GUI applications BEFORE rebooting, and the machine may stay in
that quit phase indefinitely if an app blocks. While it sits there the box still answers ssh
and runs non-GUI work while every user-facing app is dead. `log show --predicate 'eventMessage
CONTAINS "logout state:"'` tells you whether that phase is currently open (`StartGUIAppsQuit`)
or was cancelled (`LogoutCanceled`).

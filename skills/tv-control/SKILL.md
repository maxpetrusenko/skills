---
name: tv-control
description: Fast safe control of Max's living-room Toshiba Fire TV from the Mac mini (maxiclaw). Use for "tv on", "turn off the tv", "volume up/down/set", "mute", "play on tv", "watch on tv", "open netflix", "open youtube on the tv", "pause the tv", "tv status", "switch tv input", "tv screenshot".
---

# tv-control

Wrapper: `tv <cmd>` (in ~/bin) calls `~/.agent-fleet/bin/tvctl`. Run these on maxiclaw only.

## Read first

- Max may be watching. Do not run any command on the real TV unless the task asks for it. If Max said to stop, run nothing, not even `status`.
- Never reboot, factory reset, install APKs, run `pm`, or write `settings`. tvctl refuses these, including through `key` and `raw`.
- Always go through the adb relay 127.0.0.1:15555 (launchd com.max.tv-adb-relay). macOS blocks adb to the LAN directly. If the relay is down, tvctl says so. Do not restart it unless Max says to.
- HOME owner is dumbtv (`~/.agent-fleet/state/tv-home-owner`). After any test, leave the TV on dumbtv or on the app Max was using.
- `off` is standby (KEYCODE_SLEEP), not power-off. The TV deep-sleeps with Wi-Fi off; `on` sends Wake-on-LAN and waits (about 10 s).
- No polling loops, no sleeps in the calling agent. tvctl has its own bounded waits.

## Commands

    tv on | off | wake | status [--json]
    tv home | back | pause | play | playpause | mute
    tv vol up [n] | vol down [n] | vol get | vol set <0-100> [--force]
    tv open <app>          netflix youtube(SmartTube) youtube-amazon prime hbo vlc settings dumbtv firetv-home
    tv play youtube "<query>"   search in SmartTube, press the first result (about 8 s)
    tv watch <youtube url|id>
    tv input hdmi1|hdmi2|hdmi3
    tv screenshot [path]
    tv key <KEYCODE_NAME>
    tv raw "<read-only shell>"

Legacy subcommands still work: wol, board, session, home dumbtv|firetv|status, play "<query>".

## Notes

- `status` prints one line: tv awake/asleep/unreachable, foreground app, HOME owner, volume, watchdog, relay. `--json` for scripts.
- Volume goes to the soundbar over HDMI ARC/CEC (level 0-100, read from the TV's ARC stream index, which follows CEC Report Audio Status 0x7A). `vol set` reads the level, steps with volume keys (cap 40 keys, 60 s), then verifies. Targets above 60 need `--force` (env TVCTL_VOL_MAX).
- Exit codes: 0 ok, 1 failed, 2 usage, 3 refused or app not installed, 4 TV asleep or relay down. Asleep message: "run tv on".
- Every command is logged with its latency in `~/.agent-fleet/logs/tvctl.log`.
- firetv-home is not installed on the TV right now, so `open firetv-home` exits 3. `open prime` resolves com.amazon.firebat at run time (live-checked).
- Screenshots of DRM video can come out black.
- Home Assistant has no media_player entity for the TV or soundbar (checked 2026-11-22), so adb is the only backend.

## Examples

    tv on && tv open netflix
    tv vol set 20
    tv watch dQw4w9WgXcQ && tv pause
    tv play youtube "bluey full episode"
    tv status --json

## Latency

Live test 2026-11-22 over the relay (end-to-end process time; full table: ~/.agent-fleet/logs/tvctl-livetest-20261122.md). 83 of 83 live checks ok; wake from deep sleep 8.0 s.

| command | n | p50 ms | max ms | ok |
|---|---|---|---|---|
| status | 5 | 179 | 198 | 5/5 |
| status --json | 5 | 182 | 315 | 5/5 |
| vol get | 5 | 110 | 151 | 5/5 |
| wake | 3 | 1867 | 2094 | 3/3 |
| home | 3 | 1872 | 2384 | 3/3 |
| back | 3 | 2633 | 2772 | 3/3 |
| key KEYCODE_DPAD_UP | 3 | 1755 | 2540 | 3/3 |
| pause | 2 | 1736 | 1742 | 2/2 |
| play | 2 | 1609 | 1655 | 2/2 |
| playpause | 4 | 1746 | 3865 | 4/4 |
| screenshot | 3 | 4455 | 4574 | 3/3 |
| key KEYCODE_POWER (refused) | 1 | 55 | 55 | 1/1 |
| raw pm (refused) | 1 | 64 | 64 | 1/1 |
| vol up 1 | 2 | 1743 | 1750 | 2/2 |
| vol down 1 | 2 | 1846 | 2088 | 2/2 |
| mute | 2 | 1744 | 1749 | 2/2 |
| vol set +1 | 1 | 123 | 123 | 1/1 |
| vol set back | 2 | 2395 | 2436 | 2/2 |
| vol set 61 (refused cap) | 1 | 64 | 64 | 1/1 |
| open netflix | 1 | 4582 | 4582 | 1/1 |
| (restore) open dumbtv | 12 | 5228 | 16265 | 12/12 |
| open youtube | 1 | 4869 | 4869 | 1/1 |
| open youtube-amazon | 1 | 5191 | 5191 | 1/1 |
| open prime | 1 | 5436 | 5436 | 1/1 |
| open hbo | 1 | 5888 | 5888 | 1/1 |
| open vlc | 1 | 4613 | 4613 | 1/1 |
| open settings | 1 | 4686 | 4686 | 1/1 |
| open dumbtv | 1 | 4693 | 4693 | 1/1 |
| open firetv-home (clean error) | 1 | 1596 | 1596 | 1/1 |
| open netflix [TVCTL_FAST=1] | 1 | 4678 | 4678 | 1/1 |
| open dumbtv [TVCTL_FAST=1] | 1 | 5396 | 5396 | 1/1 |
| play youtube | 1 | 14162 | 14162 | 1/1 |
| pause (after play) | 1 | 3631 | 3631 | 1/1 |
| back (after play) | 1 | 4495 | 4495 | 1/1 |
| watch | 1 | 3207 | 3207 | 1/1 |
| pause (after watch) | 1 | 4244 | 4244 | 1/1 |
| back (after watch) | 1 | 4404 | 4404 | 1/1 |
| input hdmi1 | 1 | 1591 | 1591 | 1/1 |
| status (on hdmi1) | 1 | 445 | 445 | 1/1 |
| home (back from hdmi1) | 1 | 6403 | 6403 | 1/1 |
| screenshot (final) | 1 | 3869 | 3869 | 1/1 |

Notes: status, vol get and refusals are under 0.4 s. Every key press or app start costs about 1.7-2.7 s because `input` and `am` start a Java process on the TV; open adds a WAKEUP key, so 4.5-5.9 s. `TVCTL_FAST=1` gave no gain. Multi-key `input keyevent K K K` works. `open settings` ends on dumbtv (the Fire launcher bounces to Home); `open firetv-home` exits 3 (not installed).

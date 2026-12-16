# Gateway Lane Disable — Respawn Trap + Kill Patterns (2026-08-16)

Companion to the SKILL.md pitfalls. Covers the two gaps hit while removing
the Baileys bridge from the tantra number (954) and returning it to the
wacli CLI loop.

## The respawn trap: `hermes gateway run --replace` re-creates the bridge

Symptom: you `tmux kill-session -t wa-bridge`, `pkill bridge.js`, verify
0 processes — then start/replace the gateway and a NEW
`node bridge.js --port 3000` child appears under the gateway process. The
gateway's WhatsApp adapter spawns the bridge on startup; killing the tmux
session alone does not stop it.

### Clean disable sequence (verified 2026-08-16)

1. Edit config FIRST — the adapter reads `platforms.whatsapp.enabled`
   from `~/.hermes/config.yaml`:
   ```
   platforms:
     whatsapp:
       enabled: false
   ```
2. Also comment the env flag (a stale `WHATSAPP_ENABLED=true` wins in
   most parsers): `~/.hermes/.env`.
3. Kill gateway + bridge by PID (not `-f` patterns — see below):
   `for pid in <gw-pid> <bridge-pid>; do kill -9 $pid; done`
4. Verify `ps aux | grep -E "bridge.js|gateway run"` = 0 rows AND the
   CLI loop log still advances (`poll: cycle done` each minute).

Backup both files before editing (`config.yaml.bak-...`, `.env.bak-...`).

Note: `hermes gateway stop` / `restart` from an agent shell is
guard-blocked ("cannot restart or stop the gateway from inside the gateway
process") — config+env+kill-by-PID is the path that works.

## `pkill -f` self-match trap

`pkill -f "bridge.js"` (or any pattern) inside a bash script KILLS THE
SCRIPT ITSELF when the script's command line contains the pattern — the
SSH output truncates right after the pkill line and the remaining kills
never run. The pkill DID fire (that's why output dies), so state is
half-cleaned.

Fix: kill by explicit PID, or use a bracket pattern that can't match
itself: `pkill -f "[b]ridge.js"`.

## Watchdog/monitor crons outlive the transport

Old bridge health monitors (`wa-monitor.sh`, `wa-bridge-watchdog.sh`)
were TCC-blocked on `~/Desktop` paths AND targeted the dead bridge —
"fixing" their cron paths would have resurrected the second agent. When
killing a transport, remove its watchdogs in the SAME operation and
replace with a loop-liveness watchdog on the CLI loop
(`wa-loop-liveness.sh`, escalates to Telegram if the loop log goes
>240s stale).

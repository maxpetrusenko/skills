# Cron-burst hook starvation and fatal Telegram polling conflicts

Two orchestrator failure modes that surface during the AgentTrace audit and are easy to misread as noise.

## 1. Hook starvation during concurrent cron starts turns into hard tool failures

Symptom in `~/.hermes/logs/errors.log`:

```
WARNING hermes_cli.plugins: Hook 'pre_tool_call' callback shell_hook[...agent_identity_hook.py] skipped after previous timeout or while still running
WARNING agent.tool_executor: Tool read_file returned error (0.03s): {"error": "pre_tool_call plugin callback timed out or is still running"}
```

The second line is the important one: a skipped `pre_tool_call` hook **fails the tool call outright** (read_file, terminal, and write_file have all been seen). A `write_file` failure in the same window can show as `Post-write verification failed … on-disk content hash differs from the intended write`.

Diagnosis that matters:
- Bursts cluster exactly at the minutes when several cron jobs start together (e.g. 5 jobs at 10:09:11–10:09:15 → 23 skips in 3 minutes; 43 skips at 16:00 and 57 at 17:00 on a prior day).
- Time the hook script directly before blaming it — `agent_identity_hook.py` runs in 30–270 ms on a realistic payload. The bottleneck is hook-runner serialization/timeout under concurrent sessions, not the script.
- Count the actual consequence, not the warnings: `grep -c "<date>.*pre_tool_call plugin callback timed out" ~/.hermes/logs/errors.log`.

Options (need Max's decision; do not silently edit config):
1. Raise the hook `timeout` in `~/.hermes/config.yaml` (`hooks.pre_tool_call`, currently `5`).
2. Drop the hook from `pre_tool_call` and keep only `on_session_start` / `subagent_start` — the identity hook's value is mostly per-session, and pre_tool_call is the hot path that breaks tool calls.

## 2. Telegram polling conflict can fatally exit the gateway

```
ERROR … [Telegram] Telegram polling could not recover after 5 retries (200s total wait). The previous gateway session is still held open …
ERROR gateway.run: Fatal telegram adapter error (telegram_polling_conflict)
```

The gateway process dies and must be restarted. Preceding `[Telegram] Telegram polling conflict (n/5)` warnings mean a second long-poll consumer holds the same bot token — check for a duplicate gateway process locally (`ps -axo pid,etime,command | grep "gateway run"`) **and** a gateway on another host (mini/contabo) configured with the same token.

Count restarts per day from the start marker, not from `ps`:

```bash
grep -h "Connecting to Telegram (attempt 1/8)" ~/.hermes/logs/gateway.error.log | grep -oE '^[0-9]{4}-[0-9]{2}-[0-9]{2}' | sort | uniq -c
```

3–8 starts/day is the observed range; a start immediately after a `Fatal telegram adapter error` is a crash restart, not a planned one.

**Confirmed root cause pattern: one bot token, two Hermes gateways.** A fleet clone that copies `~/.hermes/.env` gives a second host the same Telegram bot token; both gateways long-poll the same bot, each logs `Telegram polling conflict (n/5)`, and both die with `Fatal telegram adapter error` in the same second (seen: main Mac 03:33:15 + mini 03:33:16). Fingerprint tokens by hash instead of printing them:

```bash
python3 - <<'EOF'
import hashlib, os, re
PAT = re.compile(r"(\d{6,12}):([A-Za-z0-9_\-]{25,})")
for r in [os.path.expanduser("~/.hermes/config.yaml"), os.path.expanduser("~/.hermes/.env")]:
    if not os.path.exists(r):
        continue
    for m in PAT.finditer(open(r, errors="ignore").read()):
        print(os.path.basename(r), m.group(1), hashlib.sha256(m.group(0).encode()).hexdigest()[:12])
EOF
```

Run it on every host. Same `bot_id` + same `sha256_12` = duplicate consumer. A separate bot token (e.g. the mini's OpenClaw gateway uses its own `8544345099:*`) is *not* a conflict — check fingerprints before blaming another agent runtime. Fix is one token per host: disable the Telegram platform on the clone, or issue a second bot.

**Post-fatal signature: outbound alive, inbound dead.** After the fatal the gateway process often stays up (launchd does not restart it) while the Telegram platform is gone for the process lifetime: `cron.scheduler: Job '…': delivered to telegram:<id>` keeps succeeding, but there is no `Connecting to Telegram (attempt 1/8)` / `Connected … (polling mode)` line afterward and `gateway.log` stops receiving writes. Confirm with a live socket check — no established connection to a Telegram IP (149.154.16x.x / 91.108.x.x) from the gateway PID means inbound polling is down:

```bash
lsof -nP -p <gateway_pid> -iTCP | grep -i estab | grep -E "149\.154\.|91\.108\."
```

Recovery needs `hermes gateway restart` from a shell outside the gateway (blocked from inside). Report it as an outage; do not silently restart the gateway from a cron run — it kills the running job.

## Reading `hooks_auto_accept` / blocked commands

Agent attempts to restart the gateway from inside the gateway are hard-blocked (`Blocked: command or referenced script cannot restart, stop, or uninstall the gateway from inside the gateway process`). Those lines in the log are expected guard behavior, not failures — do not report them as incidents.

# Cross-host Telegram gateway conflict diagnosis

Session source: 2026-05-02 Telegram conflict investigation for `agent_paperclip_bot` on mini/maxiclaw.

Use this when Hermes/Gateway Telegram polling shows:

`Conflict: terminated by other getUpdates request; make sure that only one bot instance is running`

## Key lesson

`hermes gateway run --replace` only replaces a same-host Hermes gateway. It does **not** prevent another Mac/server from long-polling the same Telegram bot token.

Do not kill the currently receiving gateway until a replacement owner is verified live. A stopped conflict may leave the "wrong" host as the only live owner, but it is still carrying the active conversation.

## Read-only diagnosis sequence

1. Identify local LaunchAgent/gateway owner:

```bash
launchctl print "gui/$(id -u)/ai.hermes.gateway" 2>/dev/null | head -80
ps -axo pid,ppid,etime,stat,command | grep -E 'hermes.*gateway|gateway run' | grep -v grep
```

2. Check Hermes gateway status:

```bash
hermes gateway status
```

3. Inspect conflict window without printing tokens:

```bash
LOG="$HOME/.hermes/logs/gateway.log"
grep -n 'Telegram polling conflict\|terminated by other getUpdates' "$LOG" | tail -20
```

4. Verify whether conflicts are still active by watching the log briefly:

```bash
before=$(wc -l < "$HOME/.hermes/logs/gateway.log")
sleep 35
tail -n +$((before+1)) "$HOME/.hermes/logs/gateway.log" | grep -E 'Telegram polling conflict|terminated by other getUpdates' || true
```

5. Check Bot API metadata safely: read token locally but never print it. `getMe` and `getWebhookInfo` are safe read-only probes; webhook URL empty means polling mode.

6. Map likely cross-host owners from manager docs and SSH reachability. If SSH to expected owner is refused, label it unknown; do not assume it is stopped forever.

## Cleanup decision rule

- If conflict is active and both owners are visible, pick one owner and disable the other.
- If conflict is inactive and current host is receiving Telegram, do **not** stop it until the intended owner is verified receiving messages.
- If manager docs say main Mac should own Telegram but mini is live, either:
  - confirm main Mac gateway is healthy, then stop/disable mini; or
  - update manager topology and disable main so it cannot wake and resume polling.

## Safe cutover commands

After verifying the replacement owner is live:

```bash
launchctl bootout "gui/$(id -u)/ai.hermes.gateway" 2>/dev/null || true
launchctl disable "gui/$(id -u)/ai.hermes.gateway"
hermes gateway status
```

Then watch both hosts for two minutes. There should be zero new `Telegram polling conflict` lines.

## Reporting shape

Report:

- current observed owner and PID/LaunchAgent;
- first/last local conflict line and count;
- whether conflicts are active now;
- Bot API mode: polling vs webhook, pending update count, bot username/id with token redacted;
- cross-host verification status;
- exact owner decision needed.

Do not send Telegram test messages unless the task explicitly allows messaging. Do not print bot tokens.

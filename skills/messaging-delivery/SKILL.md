---
name: messaging-delivery
description: Push messages to Max's phone from CLI/cron via hermes send.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [messaging, telegram, whatsapp, hermes-send, phone-delivery, gateway]
    related_skills: [whatsapp-gateway-operations, hermes-agent-operations]
---

# Messaging Delivery (phone push from CLI/cron)

## When to Use

- Max says "send me ... on the phone", "text me ...", "send addresses to my phone"
- A cron job or script must deliver a message to Max's phone
- You need to know which Hermes messaging channel is actually live before promising delivery

## Core command: `hermes send`

`hermes send` pipes text to any configured platform with no LLM loop; bot-token platforms (Telegram/Discord/Slack/Signal) don't even need the gateway running.

```bash
hermes send --list                          # live targets (e.g. "telegram:Max Petrusenko  [183258200]")
hermes send --list telegram                 # filter by platform
hermes send --to telegram:183258200 "text"
hermes send --to telegram:183258200 --subject "Header" "body"
hermes send --to telegram:183258200 --json  # machine-readable result
```

Exit codes: 0 ok, 1 delivery/backend error, 2 usage error. Confirm `"success": true` (and grab the `message_id`) in `--json` output before telling Max it landed.

## Gateway-free fallback: direct Telegram Bot API (when hermes send fails)

`hermes send` routes through the Hermes gateway. On hosts where the gateway is
intentionally NOT running (e.g. the mini, where starting it would re-own the
WhatsApp number and fight the wacli loop), `hermes send` can fail SILENTLY for
every call — observed 2026-08-11→17: the tantra loop's escalate() logged
ESCALATE-FAIL 11/11 with no diagnostic. The deterministic fallback is the
Telegram Bot API directly, using creds already in `~/.hermes/.env`:

```bash
TKEY=$(grep '^TELEGRAM_BOT_TOKEN=' ~/.hermes/.env | cut -d= -f2- | tr -d '"')
TCHAT=$(grep '^TELEGRAM_HOME_CHANNEL=' ~/.hermes/.env | cut -d= -f2- | tr -d '"')
RESP=$(curl -s -m 15 -X POST "https://api.telegram.org/bot${TKEY}/sendMessage" \
  --data-urlencode "chat_id=${TCHAT}" --data-urlencode "text=${body}")
# success when "$RESP" contains '"ok":true' — check this, don't assume
```

Health-check with zero side effects: `GET /bot<token>/getMe` (returns
`"ok":true` + bot username). Verified live 2026-08-17 on the mini
(`agent_paperclip_bot`, chat 183258200). If a loop/cron must reach Max
reliably on a gateway-less host, use this shape instead of `hermes send` —
the loop pattern is in `whatsapp-gateway-operations` →
`references/wacli-cli-transport.md` ("Escalations" section).

## Matrix cron/gateway sends need the whole dep group, not just mautrix

- Symptom 1: `gateway.log` shows `Platform 'Matrix' requirements not met (pip install 'mautrix[encryption]')`
  and the gateway comes up with one fewer platform. Symptom 2: cron jobs with `deliver: matrix` report
  `delivery_failed` / `Matrix send failed: No module named 'mautrix'`.
- Check the real runtime, not the `hermes` launcher's interpreter: `hermes_bootstrap` activates a uv
  environment under `~/.hermes/installs/*/environments/*/venv` (NOT `tools/python-*/site-packages`, NOT
  `hermes-agent/venv`). Find it with `ls -d ~/.hermes/installs/*/environments/*/venv`.
- The declared group is `mautrix, asyncpg, aiosqlite, markdown, aiohttp_socks`. `mautrix` alone passes a
  naive import test while `pm.extras.missing('matrix')` still lists the other three and the adapter stays
  disabled. Verify: `venv/bin/python -c "import sys; sys.path.insert(0,'<hermes-agent>'); from pm import extras; print(extras.missing('matrix'))"` — must print `()`.
- `hermes pm install --extra matrix` refuses on macOS/py3.14 ("extras not supported by this
  Python/platform") because python-olm cannot build without libolm. Install the missing three directly:
  `uv pip install --python <runtime venv>/bin/python aiosqlite aiohttp-socks asyncpg` (prebuilt wheels,
  no compile). Installing into `tools/python-*` looks successful but does nothing for the gateway.
- No restart is needed for outbound: cron and `hermes send` fall back to an ephemeral adapter created per
  send. Prove it with `hermes send --to matrix --json "probe"` → `success: true` + `message_id`, then read
  back `/rooms/<id>/messages?dir=b&limit=3`. A gateway restart is only what restores *inbound* Matrix.

## Matrix ops-room fallback (this mini)

Telegram is disabled on the mini (`platforms.telegram.enabled: false`), so alerts go to Matrix using
creds already in `~/.hermes/.env` (`MATRIX_HOMESERVER`, `MATRIX_ACCESS_TOKEN`, `MATRIX_HOME_ROOM`):

```bash
curl -s -X PUT "$MATRIX_HOMESERVER/_matrix/client/v3/rooms/$(python3 -c "import urllib.parse;print(urllib.parse.quote('$MATRIX_HOME_ROOM',safe=''))")/send/m.room.message/txn-$(date +%s)" \
  -H "Authorization: Bearer $MATRIX_ACCESS_TOKEN" -H 'Content-Type: application/json' \
  -d '{"msgtype":"m.text","body":"..."}'
# success: 200 + event_id. Then prove it: GET /rooms/<id>/messages?dir=b&limit=3
```

`M_FORBIDDEN` + "User ... not in room <id>" is a membership loss, not a bad token: `/account/whoami`
still succeeds and `/joined_rooms` may even list the room. Fix with `POST /_matrix/client/v3/join/<room id>`
(idempotent, 200) and resend — never rotate the token over this. Membership can vanish mid-hour while
the bot was posting minutes earlier, so verify the send before claiming delivery.

## Channel discovery chain (verify, don't assume)

1. `hermes send --list` or `~/.hermes/channel_directory.json` — the live channel registry; a fresh `updated_at` means the gateway is active.
2. `~/.hermes/logs/gateway.log` — grep for `✓ <platform> connected` to see which adapters actually came up.
3. `wacli doctor` — WhatsApp auth state (`AUTHENTICATED` / `CONNECTED` flags).

Fleet reality (verified 2026-08-06): **Telegram is the dependable phone channel on the main Mac** — Max's DM is chat id `183258200`. WhatsApp is frequently NOT connected on the main Mac (empty `~/.hermes/whatsapp/session/`, wacli store unauthenticated) even when `whatsapp:` appears in config.yaml. Never promise "I'll WhatsApp you" without checking; deliver via Telegram and say so.

**Per-host, not global:** the mini (maxiclaw) is the opposite — 2026-08-07 the mini gateway log showed `✓ whatsapp connected` + `WHATSAPP_ENABLED=true` while `telegram adapter not connected yet` and Matrix packages missing. `hermes send --list` may show "no channels discovered yet" for a platform even when the adapter is up (channel_directory.json absent). The decisive check is the gateway log:
`ssh maxiclaw 'grep -E "✓|connected|Telegram" ~/.hermes/logs/gateway.log | tail -15'`
Look for `✓ whatsapp connected` / `✓ telegram connected`. Choose the delivery target per host, not from this skill's default.

## Cron delivery

- `deliver: origin` → the platform that created the job (only useful when the origin is a messaging surface).
- `deliver: telegram` → Max's Telegram; use for actionable alerts only.
- `deliver: local` → agent log only (watchdogs, probes).
- Script-only jobs (`no_agent: true`) deliver stdout verbatim; empty stdout = silent.

## "Let me know when this is done" — the completion watchdog

Max's "tell me when it lands" must survive the session ending, so do not promise to report from the
chat. Schedule the message: a `no_agent: true` job whose SCRIPT decides, and whose stdout is the
message. The pattern (all four parts matter):

1. **Silent until done.** The script prints NOTHING while the work is unfinished — with `no_agent: true`
   empty stdout sends nothing at all, so unfinished ticks cost Max no notification.
2. **Fire exactly once.** On the done path, write a state file (`~/.hermes/state/<job>.json`) and return
   early if it exists, or every later tick repeats the same message.
3. **Poll the ARTIFACT, not the process.** Check the thing that proves completion and is still readable
   later: the PR exists for that branch (`gh pr list --repo <o>/<r> --head <branch> --json number,url,state`),
   the archive manifest exists, the brain page matches. A pid, a session id, or an agent's own status
   string is not proof and does not survive.
4. **Bound it.** `repeat: 16` on `every 15m` covers a few hours and then stops on its own, so a job that
   never reaches "done" cannot ping forever.

```
cronjob_manage action=create name=<slug>-completion-watch
  schedule='every 15m'  repeat=16  deliver='telegram'
  no_agent=true  script=<script>.py
```

Run the script BY HAND before scheduling and require silence: a first tick that prints a baseline (or a
"still pending") message spams Max once. Same check catches a script whose "pending" branch is chatty.
When the user is also watching in the live session, prefer one channel only — if you report in-session,
remove the job (or let it fire once) rather than delivering the same news twice.

## Pitfalls

- WhatsApp sessions go stale and get re-paired — the durable lesson is the discovery chain, never a hard "WhatsApp is broken" claim.
- Config presence (`whatsapp:` channel, plugin enabled) is NOT proof of a live adapter; gateway.log + channel_directory.json are.
- Keep phone messages compact: a subject/header line with context, then the essential payload (address + phone + hours for lists), then one clear next action. No markdown tables on the phone.
- `wacli` local history and the Hermes WhatsApp gateway can be different accounts/sessions — wacli's chat list is not proof of the gateway's channels.

## References

- `references/phone-delivery-via-hermes-send.md` — field-tested sequence from 2026-08-06 (delivering coin-shop addresses to Max's Telegram DM), full diagnostic path.

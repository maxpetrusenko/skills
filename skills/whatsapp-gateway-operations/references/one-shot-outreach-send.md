# One-shot proactive sends from the studio number

When Max says "send <person> the message", the send is a scheduled one-shot from the studio
number, not a reply-loop action: the loop only answers inbounds, so a proactive first contact
needs its own script, its own guards and its own proof. Model it on the existing practitioner
batch script in `~/.hermes/scripts/` rather than writing the transport call from scratch.

## Precondition: make the recipient a known contact FIRST

An unknown number that writes back is processed in the CLIENT lane and answered like a visitor
(services, prices, booking flow). Add them to `tantra-roster.json` -> `known_contacts`
(`{name, phone, note}`; `phone` takes bare digits or a LID alias, mirroring the existing organiser
entries) in the SAME operation as the send. Proof: `practitioner_guard.py check --chat=<jid>
--text="..."` prints `handled`. Their reply then lands as needs-human with a Telegram alert
instead of an LLM client reply. The roster is re-read per loop cycle, so no restart is needed.

## Script shape

Write it to `~/.hermes/scripts/<lane>_<purpose>.py`, copy it to the host that owns the store,
and `python3 -m py_compile` it there. Four guards are load-bearing:

- **Quiet hours: send only 09:00-21:00 WITA.** Compute Bali time inside the script
  (`timezone(timedelta(hours=8))`) instead of trusting the host clock -- the mini runs EDT, so
  09:00 WITA is 21:00 the previous day there. A business message to a Bali contact at 00:40
  local is the failure this guard exists to prevent.
- **Once only.** A marker file under `~/.hermes/state/` PLUS an `already_sent()` re-read of the
  thread, so a retry after a partial failure cannot double-message.
- **Self-removing cron.** Install a temporary crontab line
  (`*/10 21-23 * * * /usr/bin/python3 <script> --send >> <log> 2>&1 # <tag>`) and have the script
  rewrite the crontab minus its own tag once the send is verified. A one-shot job that outlives
  its send fires again the next day.
- **Dry unless `--send`.** Without the flag the script prints the plan and the recipient suffix,
  which is how you prove it harmless during working hours.

## Verify, then notify

`wacli send text` exiting 0 is not proof of delivery. Re-list the thread and require a fresh
`FromMe: true` row carrying the message body. Check MULTIPLE candidate jids: the jid you passed,
any `@lid` / `@s.whatsapp.net` token echoed in the send stdout, and any store chat whose name
matches the person. The store keys a chat by LID when the contact prefers it, so a single-jid
check reports a false "unverified".

Alert on the outcome. `hermes send` needs the gateway, which is deliberately down on this host:
post to the Telegram Bot API directly using `TELEGRAM_BOT_TOKEN` + `TELEGRAM_HOME_CHANNEL` from
`~/.hermes/.env` (urllib is enough; never print the token). Notify on verified send, on non-zero
exit, and on "reported success but no outbound row yet" -- an unverified proactive send must
never be silent. Fire one self-test ping through the notify path before relying on it.

## Report shape

Give Max the send time in BOTH timezones, what triggers it, and what he will see if it fails.
A send that is QUEUED rather than done is a decision to surface in the first line, not to bury:
when the approved draft or the lane's policy says "after 9am Bali", say so and offer the
immediate alternative in one line.

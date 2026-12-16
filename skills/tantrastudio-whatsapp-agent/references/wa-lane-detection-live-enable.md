# WA lane detection & live-enable safety

Operational rules for the mini's WhatsApp reply agent (`wa-cli-loop.sh` cron +
`wa_pipeline.py`), beyond reply copy — see `tantra-reply` for the voice.

## Silent `no inbound chats` = check the tool JSON field casing, not the loop

`wacli`'s API is version-inconsistent:

- `chats list` returns **lowercase** keys (`jid`, `kind`, `name`) on 0.17.1.
- `messages list` returns **uppercase** keys (`MsgID`, `Text`, `FromMe`, `Timestamp`).

A parser reading `c.get('JID')` / `c.get('Kind')` silently drops EVERY chat
(`if not jid: continue`) → `CHATS` is empty → the loop logs
`poll: no inbound chats` every cycle while the store is full.

**Symptom:** agent connected (`AUTHENTICATED true`, `connected=true
state=persistent_owner`) and healthy, but never replies to anything — and the
live log is pure boilerplate (`WACLI-SYNC`/`WACLI-HEALTH`/`no inbound`/`cycle done`).

**Fix:** read BOTH cases in a helper (`parse_chats_list` in `wa_pipeline.py`)
and unit-test the lowercase shape. Keep chat-enumeration logic in the module
(not an inline heredoc) so it is importable and testable.

## `--dry-run` is NOT a safe preview — it consumes candidates

In the loop, a dry-run marks each candidate `sent` in the STATE file (no real
send, but the dedup then skips it), so a dry-run run poisons the next live run
for those mids. To gauge what enabling would do, enumerate candidates in a
separate read-only probe and count — do not dry-run.

## Before flipping a detection/reply fix live, count the blast

The 24h lookback + `no outbound after inbound` candidate filter can surface N
unanswered inbounds at once — real sends to real clients, some non-intent
threads. Enumerate candidates read-only first (per-chat `messages list`,
`FromMe=0`, within lookback, no outbound after it) and gate the enable decision
on that count; watch the first live cycles.

## The `~/.hermes/wa-cli-loop.env` override is what keeps lane 1 live

The crontab line still hardcodes `TANTRA_WORKFLOW_ADAPTER=dry-run`; an env file
sourced near the top of `wa-cli-loop.sh` with an empty value neutralizes it →
`$DRY_RUN=0` (real sends) and the handoff lane off. If that env file is deleted
or crontab reinstalled verbatim, the agent silently drops to no-real-sends.
Confirm the env override is present; do not rely on crontab state.

## Hermes does not drive the replies

The agent is owned by launchd `com.tantra.whatsapp-sync` (the persistent
`wacli --events sync --follow` sync supervisor) + the crontab `wa-cli-loop.sh`
poll loop. Reply content is LLM-drafted but gated by intent + policy. A bare
greeting (`Hi`) is held as PENDING-OWNER (never auto-sent) — to verify a real
`SEND`, the incoming message must carry tantra intent.

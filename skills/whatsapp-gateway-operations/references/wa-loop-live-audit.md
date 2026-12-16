# Live-lane audit: "check the conversations, what still fails"

Field-tested 2026-08-16 on the tantra number (wa-cli-loop.sh cron on the mini).
Use when asked to review live WhatsApp conversations / find what's broken on a
running wacli loop — read-only, no messages are sent.

## Access

- wacli is NOT on the non-login SSH PATH (zsh `command not found`). The loop
  exports PATH itself (`~/.local/bin:...`). For ad-hoc reads, skip the CLI and
  query the store DB directly: `~/.wacli/wacli.db` (sqlite3, tables: messages,
  chats, contacts, ...). The messages table has `chat_jid, chat_name, msg_id,
  sender_jid, sender_name, ts, from_me, text, media_type, ...`.
- Loop log: `~/.hermes/logs/wa-cli-loop.log` (appends "poll: cycle done" every
  tick). State: `~/.hermes/evals/tantra-whatsapp/cli-seen-v2.txt`
  (`chat<TAB>mid<TAB>status`, status ∈ sent|pending|draft-failed|silenced).
  Pending/owner log: `wa-cli-loop-pending.log`. Escalations: `wa-cli-escalated.txt`.

## CRITICAL: DB timestamps are UTC, loop log timestamps are LOCAL

The messages table stores Unix `ts`; when you format them as UTC (e.g.
`datetime.fromtimestamp(t, timezone.utc)`) while the loop log uses `date`
(local EDT on the mini), the SAME event shows 4h apart. A grep on the loop log
for "12:5x" missed every event that the DB showed at 12:53 — first conclusion
was "a ghost transport sent these replies" (false alarm; it was the loop, in
local 08:5x). Before suspecting a second transport, align timezones: either
print DB times in the loop's local TZ or add 4h to the log window.

## Health check ladder (cheapest first)

1. Loop alive: `tail -5 ~/.hermes/logs/wa-cli-loop.log` — expect per-minute
   `poll: cycle done`. Also confirm the cron exists and ONLY one:
   `crontab -l | grep wa-cli-loop` (the mini crontab is long; grep, don't page).
2. No second transport on the same number: `launchctl list | grep -i gateway`
   + `ps aux | grep -E "wacli|bridge"`. Hermes gateway must be NOT loaded
   (`hermes gateway status` → "not loaded") while the wacli loop owns the
   number. If a watchdog/monitor cron resurrected a bridge, that's the
   dual-transport disease (see SKILL.md).
3. State health: `awk -F"\t" '{print $3}' cli-seen-v2.txt | sort | uniq -c`
   — spikes of `draft-failed` or `pending` warrant a look. `pending` = owner
   must handle (escalation may or may not have reached him — check the
   escalated file + `grep -c ESCALATE-FAIL wa-cli-loop.log`).
4. Escalation health: `grep -c ESCALATE-FAIL wa-cli-loop.log` — if > 0, the
   owner-notification path is broken (hermes send needs the gateway; the fix is
   Telegram Bot API direct — see SKILL.md pitfall).

## Conversation review (find the failures)

```sql
-- chats active in 7d with in/out balance
SELECT chat_jid, chat_name, MAX(ts) as last_ts,
       SUM(CASE WHEN from_me=0 THEN 1 ELSE 0 END) as inbound,
       SUM(CASE WHEN from_me=1 THEN 1 ELSE 0 END) as outbound
FROM messages WHERE ts > ? GROUP BY chat_jid ORDER BY last_ts DESC;
```
Look for: `inbound > outbound` (unhandled lead — e.g. Wise: 1 in / 0 out,
an orphaned media message from before the lane existed, 5d stale, loop's 24h
lookback will never pick it up — flag to owner, don't auto-send), and huge
outbound/inbound ratios (Josh: 14 in / 109 out — long thread, check the tail
for loop-era replies vs old gateway-era research spam).

Per-chat transcript (chronological last ~10):
```sql
SELECT ts, from_me, text FROM messages WHERE chat_jid=? ORDER BY ts DESC LIMIT 10;
```
Then read reversed. Spot-check: rapid AGENT replies (burst spam), repeated
identical scripted replies (LLM drift / misroute), "I got your voice note but
couldn't make it out" nudges (audio lane), old gateway artifacts
("📬 No home channel is set", "Queued for the next turn" — those are Hermes
gateway outputs, historical noise after the transport kill, not loop bugs).

Correlate a suspicious transcript with the loop log on the chat JID:
`grep "<jid>" wa-cli-loop.log | grep "2026-08-16 08:"` — remember the log is
local time. `INBOUND` + `LLM-REPLY sent ... (id ...)` lines prove the loop did
it; absence + a DB from_me row means it came from another device (Max's phone)
or another transport.

## Gotchas

- Don't fight SSH quoting for checks: write the script locally, `scp` it to the
  mini, run it (`scp /tmp/x.py mini:/tmp/ && ssh mini 'python3 /tmp/x.py'`).
  A `python3 -c` with an apostrophe inside `ssh '...'` silently mangles (the
  deployment succeeded but the sanity check printed `print(gate silence:, ...)`
  and died — a "verify after deploy" step can false-fail or get skipped).
- `grep -P` is unavailable in BSD grep on the mini (`invalid option -- P`).
- The loop's `escalate` pings the owner; the `escalated` file dedupes per
  chat+mid — 11 entries = 11 stuck leads, and ESCALATE-FAIL count tells you
  whether Max ever saw them.

## Volume / cold-contact audit ("how many did we send, is it volume or new chats")

Run this when the number is blocked, logged out, or an outreach lane's output is
being questioned. Read-only, no sends.

Copy the store before querying — the live sync daemon holds it:

```bash
sqlite3 ~/.wacli/wacli.db ".backup /tmp/wacli-copy.db"   # never `cp` the live file
```

Then compute, per day, from `messages` (`chat_jid`, `ts`, `from_me`):

- outbound split `%@s.whatsapp.net` (1:1) vs `%@g.us` (groups);
- distinct 1:1 recipients, and how many of them replied at all;
- **cold share** — recipients with NO inbound in the prior N days before we wrote;
- **unnamed share** — recipients whose stored name is a group-membership artifact
  (`<Group> member 1234`): scraped members, i.e. people who never shared their number.

What the numbers showed on a bulk-outreach number (2026-10): a day of 155 outbound
messages passed with no restriction, while two runs whose "new chat" lane was ~95%
unnamed group members ended in a session kill a couple of hours into the run. The
trigger is COMPOSITION, not the gross count — first-contact messages to unnamed
strangers at ~8/hour, layered on weeks of cold outreach where roughly half the
recipients never replied once. When someone reports "maybe it's total messages,"
answer from these per-day splits; the default hypothesis (raw volume) is usually wrong.

A SECOND signature to watch for: a repeat kill at a LOWER gross count than the previous one.
That means the account is carrying a flag rather than sitting under a fresh threshold, so read
the days before the kill as the trigger set, expect the tolerance to keep shrinking, and say
so when the ask is "can we start again at a lower pace" — same composition at a gentler pace is
not a different risk if the composition is unchanged.

## `401 logged out from another device` — session kill, not a diagnosis

The daemon writes its events to the **err** log; the plain `.log` stays quiet:

```bash
grep -E "logged_out|stopping|disconnect|stream:error" ~/.hermes/logs/wacli-<port>-sync.err.log | tail -20
# {"event":"logged_out","reason":"401: logged out from another device"}  then  {"event":"stopping","reason":"logged_out"}
```

WhatsApp reports the IDENTICAL reason whether the session was invalidated server-side
(restriction/ban) or re-linked on another device, and a linked device never receives a
distinct "banned" reason. The log therefore cannot classify the event — the phone does:
check Settings → Linked devices (is this device still listed?), any in-app restriction
banner, and whether the phone itself can still send. Phone sends fine → only the linked
session died; phone also blocked → account-level, where re-pairing fails and repeated
attempts can extend the restriction.

Do not clear the sender's STOP file, re-pair, or resume the lane until that check is
done, and record the STOP timestamp first — it is the kill evidence. The sync supervisor
runs under KeepAlive, so it will restart and log out again on its own; that churn is
noise, not new information.

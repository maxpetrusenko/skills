---
name: whatsapp-tantra-lead-reminders
description: Use when monitoring WhatsApp for Tantra/massage leads, extracting phone numbers, drafting Max-style handoff replies, or running the twice-daily unreplied-lead reminder.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [whatsapp, tantra, leads, drafts, reminders, cron]
    related_skills: [whatsapp-customer-drafts, cron-scheduler]
---

# WhatsApp Tantra Lead Reminders

## WA Loop Architecture (v2, 2026-08-08)

The live auto-reply loop on the mini is `~/.hermes/scripts/wa-cli-loop.sh` (cron every 60s). v2 fixed the v1 "watched one hardcoded chat" bug:

- Watches ALL non-group DM chats via `wacli chats list` + per-chat `wacli messages list`; never touches groups, the own number (`19542759666@s.whatsapp.net`), Max's test chat (`122024466882596@lid`), or `status@broadcast`.
- Suppresses already-handled leads: if any outbound exists after the inbound, the lead is skipped (no double-replies).
- State files: `cli-seen-v2.txt` (chat<TAB>mid<TAB>status: sent|pending|draft-failed) and `cli-failed-v2.txt` (chat<TAB>mid<TAB>reply for real send retries). Dedup uses `grep -qF "chat\tmid\t"` (whole-prefix, NOT `-x`, or pending lines never match).
- Intent gate before LLM: no tantra-intent keyword → log PENDING-OWNER to `wa-cli-loop-pending.log`, never auto-reply (protects personal chats like ELENA).
- Bali policy (deterministic, before scripted dialogs): Balinese markers → BALI_REDIRECT; Indonesian markers → EXPAT "not taking new bookings in Bali right now"; English Bali/Ubud + booking words → EXPAT.
- LLM guard: reply must be >=15 chars and no code fences, else flagged draft-failed.
- v2.1 (2026-08-09): intent gate is now thread-aware. Before the LLM, it checks the current message keywords PLUS thread context: if the loop auto-replied to that chat within the last 12h, follow-ups ("I want 60min", "?") are treated as active-lead and answered. The DeepSeek prompt also gets the last 8 thread messages so follow-ups have context. Fresh threads with no intent stay PENDING-OWNER.
- Test mode: `DRY_RUN=1 LOOKBACK_HOURS=48 /bin/bash wa-cli-loop.sh` logs DRY-SEND without sending. Log: `~/.hermes/logs/wa-cli-loop.log`. Backup of v1: `wa-cli-loop.sh.bak-20260808`.
- **Stuck-lead escalation (2026-08-11, owner directive)**: when the loop cannot reply safely — no intent match (PENDING-OWNER), missing API key, LLM draft failed, or a guard-rejected reply ("pricing is fixed" etc.) — it NEVER guesses a client reply. It pings Max on Telegram (chat `telegram:183258200`) with a message marked `[tantra studio] STUCK — <reason> — no reply sent to the client.` plus chat name and the client text. Dedup via `~/.hermes/logs/wa-cli-escalated.txt` (chat<TAB>mid) so the 60s cron can't spam. Dry-run mode logs `ESCALATE (dry)` instead of sending. Delivery needs `python-telegram-bot` in the mini's hermes venv (`/Users/maxsmacmini/.hermes/hermes-agent/venv`) and `TELEGRAM_BOT_TOKEN`/`TELEGRAM_HOME_CHANNEL` in the mini's `~/.hermes/.env` (copied from the main Mac 2026-08-11). Test with: `hermes send --to telegram:183258200 "test"` on the mini (login shell).

## Overview

This skill covers Max's Tantra / massage lead workflow on WhatsApp: find inbound people who asked about Tantra/massage/bodywork, check whether Max has replied, extract a real phone number when WhatsApp stores the chat as a LID, and produce copy-ready drafts. It is intentionally draft-only: do **not** send WhatsApp messages unless Max separately asks for sending in the same turn.

The local deterministic watchdog script is:

```bash
~/.hermes/scripts/whatsapp_tantra_unreplied.py
```

It prints nothing when there are no unreplied recent leads, which keeps the twice-daily cron quiet. When it finds leads, it prints name, phone, timestamp, original message, and a draft.

## When to Use

Use this when Max asks to:

- check whether someone replied on WhatsApp about Tantra/massage;
- draft a response for a Tantra/massage lead;
- give the lead's phone number;
- monitor unreplied Tantra leads;
- update or troubleshoot the twice-daily reminder.

Do not use this for generic WhatsApp customer service unless the thread is about Tantra/massage/bodywork; use `whatsapp-customer-drafts` instead.

## Core Rules

1. **Draft-only by default.** Never send a WhatsApp message from this workflow unless Max explicitly asks to send.
2. **Phone numbers come from WhatsApp storage, not guesses.** For `@lid` chats, resolve via `~/.wacli/session.db` table `whatsmeow_lid_map`; for `@s.whatsapp.net`, use the numeric JID.
3. **Unreplied means inbound lead message after last outbound reply.** If Max has already sent any message after the lead's latest qualifying inbound message, suppress it from reminders.
4. **Keep replies short and human.** Max is not in Bali yet; the useful reply is a warm handoff to the local team.
5. **Do not expose automation language.** No “automated reminder,” no “template,” no “AI.”

## Commands

### Current quiet check

```bash
~/.hermes/scripts/whatsapp_tantra_unreplied.py
```

- Empty stdout = no unreplied leads.
- Non-empty stdout = send/return the output to Max.
- Default lookback: 96 hours.

### Debug/test with already-replied leads

```bash
~/.hermes/scripts/whatsapp_tantra_unreplied.py --no-sync --include-replied --lookback-hours 24
```

Use this to verify phone resolution and draft wording without forcing a live WhatsApp sync.

### Manual SQL phone resolution

```bash
# Resolve a LID to phone
sqlite3 ~/.wacli/session.db "select pn from whatsmeow_lid_map where lid = '109100843188314';"

# Recent chat messages
sqlite3 ~/.wacli/wacli.db "
select datetime(ts,'unixepoch','localtime'), from_me, chat_name, text
from messages
where chat_jid = '<jid>'
order by ts desc
limit 20;"
```

### Live WhatsApp refresh

The script performs a bounded best-effort refresh with `wacli sync --once --idle-exit 12s --timeout 45s`. If debugging manually:

```bash
wacli sync --once --idle-exit 12s --timeout 45s
```

## Draft Style

Default draft:

```text
Hey <Name> — thanks for reaching out 🙏

I’m not in Bali yet, but I can connect you with my team there. They’ll take good care of you and guide you through the experience.

Let me pass your details to them and someone will reach out shortly.
```

For couples, use “both of you.” If they mention dates/availability, include “and availability”:

```text
Hey Paul — thanks for reaching out 🙏

I’m not in Bali yet, but I can connect you with my team there. They’ll take good care of both of you and guide you through the experience.

Let me pass your details and availability to them and someone will reach out shortly.
```

## Twice-Daily Cron

Use a script-only cron (`no_agent=True`) so it stays silent when there are no unreplied leads:

- Name: `WhatsApp Tantra lead reply reminder`
- Schedule: `0 10,18 * * *`
- Delivery: origin / Telegram DM
- Script: `/Users/maxpetrusenko/.hermes/scripts/whatsapp_tantra_unreplied.py`
- no_agent: true

If Max wants different times, update the cron schedule. Do not create duplicate jobs; list cron jobs first before updating/removing.

## Troubleshooting

- **No phone number for `@lid`:** check `whatsmeow_lid_map`; if no mapping exists, run a sync and retry. If still missing, show the LID/JID as fallback.
- **Duplicate reminders:** the job repeats until Max replies in the chat. That is intended. If it is too noisy, add a state file to suppress repeated reminders per lead per day.
- **Missed lead:** expand `--lookback-hours` or add keywords in the script. Current keywords include `tantra`, `tantric`, `massage`, `bodywork`, `yoni`, `lingam`, `couple`, and `session`.
- **Wrongly included lead:** narrow keywords or require a business tag; do not hardcode a one-off contact exclusion unless Max asks.
- **wacli sync fails:** query the existing DB and report the sync caveat only if Max asks why a current message is missing.

## Verification Checklist

- [ ] Running the script in normal mode prints nothing when all leads are replied.
- [ ] Running with `--include-replied` shows a known replied test lead and resolves the phone number.
- [ ] The cron job is active and scheduled twice daily.
- [ ] No WhatsApp messages are sent by this workflow.

---
name: contact-provenance-tracing
description: Use when asked who got a contact, or whether a message was sent.
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [provenance, contacts, whatsapp, leads, evidence, crm, sqlite]
    related_skills: [whatsapp-customer-drafts, local-device-forensics, gbrain]
---

# Contact / Lead Provenance Tracing

Trace whether a contact, lead or phone number was actually handed to someone — and to whom — across WhatsApp local stores, agent state and logs, recipient rosters, prod app DB, email and the brain. The deliverable is who (if anyone) received it, the proving artifact, and the blocker if nobody did.

## When to Use

Max asks any of:

- “who did we share this number with?” / “which practitioner got this lead?”
- “did anyone actually reach out to this person?”
- “did we send <person> a message about <topic>?” / “did that ever go out?” — including when Max approved a draft himself and cannot remember whether it was sent. The answer is often “drafted, never sent”, and it must be proven, not recalled.
- “where does this name/number appear?”
- a client complains nobody contacted them, and the question is whether a handoff really happened.

This is an evidence-gathering task, not a chat-reading task.

## The One Rule

**A transfer is proven only by an outbound artifact addressed to the recipient** — a message in the recipient's thread, a ping/DM, an assignment row, an email, or a screenshot of the client's thread sent into the recipient's chat. Warm client-facing lines such as “someone will reach out shortly”, “I'll match you with a practitioner” or “shared your contact info with the practitioner” are scripted agent text; a lane can be disabled while those lines keep going out. Never report a handoff from the client thread's wording alone.

**Absence of text is not absence of a share.** Leads get handed over as screenshots, and an image carries no `text`, `display_text` or `media_caption`. A sweep of every SQLite store, the prod app DB, email and the brain can return zero while the handoff demonstrably happened. Report such a zero as “no text record”, then go hunt the images (`references/screenshot-handoff-search.md`) before telling Max nobody received it.

**A DRAFT IS NOT A SEND, AND SOME MESSAGES ARE NOT OURS TO SEND.** When the message was composed *for* Max, the composition record lives in the agent transcript layer, never in the message store — and it can sit there indefinitely because the plan was for Max to send it from his own phone. So “did we send X a message about Y?” has three possible findings, not two: drafted, approved, sent. Grep the transcript layer for the name, read the composing turn and its own instruction line (it normally states which phone the send belongs on), then confirm against that surface's store. The correct verdict shape is “drafted, approved, never sent — waiting on Max's phone”, with the draft text reproduced for him; do not upgrade a draft to a send because the intent was clear.

## Procedure

1. **Resolve the identifier before searching text.** A phone number is not stored the way the user typed it. Search every variant together: bare digits, digits without country code, spaced/dashed form, and the WhatsApp JID form (`<cc><number>@s.whatsapp.net`). Query `text`, `display_text`, `media_caption` and `filename` — a shared contact card (vCard) or voice note carries no searchable body text, so “not found in `text`” is not “never shared”.
2. **Name the identity, then the store.** The business WhatsApp store lives on the host that runs the automation (`ssh mini`, `~/.wacli`); the main Mac also carries `~/.wacli` and `~/.wacli-tantra`, which are separate stores and frequently unauthenticated. Check both before concluding anything.
3. **Walk the ladder in order** (stop when an artifact answers the question):
   1. WhatsApp message store(s) — the recipient's thread and the sender's.
   2. The broker's outbound chats with the humans being brokered to, **across every app**: a second WhatsApp store, or a Telegram userbot account. Manual shares live here, and they are usually images, so run the media sweep (`references/screenshot-handoff-search.md`) rather than a text query.
   3. Agent state + logs on the host that runs the automation (`~/.hermes/state.db`, `~/.hermes/logs/`, workflow/state dirs, alert JSONL).
   4. Recipient roster / routing config — proves who *could* have received it, whether a match existed, and whether the pipeline ever counted the match (a manual share leaves `rotation.matchCount` at 0).
   5. Prod app DB — the CRM/assignment record.
   6. Email (both accounts) and the brain.
   7. Past Hermes sessions — earlier sweeps of the same question are already in `state.db`.
4. **Report finding first, then evidence, then the blocker.** Say plainly “nobody received it”, list which sources were checked and returned zero, name the mechanical reason (lane off, no roster candidate), then offer the unblock as a choice Max makes. Always name the evidence type — “shared, proven by a screenshot in Telegram at <time>” and “no text record anywhere” are different findings, and only the second one can be wrong.
5. **Draft, never send.** When the ask ends in “send them the summary” and the recipient is still unassigned, the pronoun is ambiguous: return both labeled drafts — client-facing “what to expect” and recipient-facing handoff brief — plus a fallback for the no-match case, and state that nothing was sent.
6. **Bound every store before you call a zero.** Print the store's own coverage — `min(ts)`, `max(ts)`, total rows — together with the row count for the thread in question, and put the window in the report. A thread holding a single inbound message while the store spans years is a *finding* (no outbound was ever recorded), not a broken query; without the window printed, that same zero is indistinguishable from a store that only syncs the last week.
7. **Match the finding to the surface that would carry the send.** A business-side heads-up goes out from the business number's store, not Max's personal one, and the two stores live in different places (business store on the host running the automation, e.g. `ssh mini` + `~/.wacli`; this Mac also carries `~/.wacli` and `~/.wacli-tantra`). Checking only the personal thread and reporting “not sent” is wrong when the send was the automation's to make — the automation's own send report (in its transcript, workflow log or alert JSONL) is the artifact that names every recipient it actually reached, and it will list the recipients it skipped. Read the per-recipient ROWS of that log (one line per name with its exit code), never the script's intended recipient list: the batch script's `WHO` list says who was supposed to get it, and the log says who did.

## Commands That Work

Identity and message lookup (run on the host that owns the store):

```bash
# contacts: columns are jid, phone, push_name, full_name, first_name, business_name, system_name — there is NO `name` column
sqlite3 ~/.wacli/wacli.db "select jid, phone, full_name, push_name from contacts where jid like '%<frag>%' or phone like '%<frag>%';"

# inbound/outbound trail for one chat, oldest first
sqlite3 ~/.wacli/wacli.db "select datetime(ts,'unixepoch','localtime'), case when from_me=1 then 'ME' else 'THEM' end, substr(replace(text,char(10),' | '),1,400) from messages where chat_jid like '%<frag>%' order by ts asc limit 100;"

# LID chat -> real phone
sqlite3 ~/.wacli/session.db "select pn from whatsmeow_lid_map where lid = '<lid>';"
```

Prove a handoff by searching for outbound pings *to the recipient side*, not replies to the client (adapt the pattern to the lane):

```bash
sqlite3 ~/.wacli/wacli.db "select datetime(ts,'unixepoch','localtime'), chat_jid, chat_name from messages where text like '%are you available%' or text like '%New lead%' order by ts desc limit 30;"
```

Zero recent rows = no handoff, whatever the client was told. Compare the last ping's date to the lead's inbound date; don't just eyeball the list.

When the recipient side lives in another app (Telegram userbot, a second WhatsApp account), the text lane shows nothing even though the share happened — go to `references/screenshot-handoff-search.md`.

The same lookups over the CLI, when the store is local to this host:

```bash
# chat list; match on the JID — some rows print an empty name
wacli chats list --json

# body search across every chat, all directions (also matches display_text/caption)
wacli messages search "<term>" --limit 200 --json --read-only

# one thread, newest first; add --asc for oldest first
wacli messages list --chat "<jid>" --limit 50 --json --read-only

# Telegram: a recipient with no row here was never messaged on that account
tdl chat ls

# the compose layer — what an agent drafted, what Max approved, which send job ran:
#   scan ~/.claude/projects/**/*.jsonl and ~/.codex/** for the name, keep timestamp + role + text
```

A note in the transcript layer such as “None of them went to <name>, his message is still waiting on you to send from your phone”, or a weekly retro line reading “drafted; not yet sent”, is a first-class artifact — quote it and name the file. Read the composing turn in full: its recipient list and its instruction about which phone the send belongs on are usually both there. `scripts/scan-agent-transcripts.py` does the scan (`--days N --term <name>` over `~/.claude/projects`, `~/.codex` and `~/.hermes`), printing timestamp, role, file and snippet.

Prior Hermes sessions (column is `timestamp`, NOT `created_at`):

```bash
sqlite3 ~/.hermes/state.db "select session_id, role, datetime(timestamp,'unixepoch','localtime'), substr(replace(coalesce(content,''),char(10),' '),1,300) from messages where content like '%<frag>%' order by timestamp;"
```

Whole-database sweep of a Postgres-backed app (supabase/CRM): generate the queries from the catalog instead of hand-listing columns, then execute them.

```sql
-- generator; run with psql -t -A -f, then execute the emitted lines
SELECT format('SELECT %L AS loc, count(*) FROM %I.%I WHERE %I::text ILIKE %L;',
              table_name || '.' || column_name, table_schema, table_name, column_name, '%<frag>%')
FROM information_schema.columns
WHERE table_schema = 'public'
  AND data_type IN ('text','character varying','jsonb')
ORDER BY 1;
```

Run it as: write the generator to a local `.sql` file, `scp` it to the host, `docker cp` it into the DB container, run it and capture stdout to a second file, filter to lines starting with `SELECT`, then execute that file. Building the SQL locally avoids nested ssh+psql quoting hell; `docker exec <db> psql -U postgres -d postgres` is the execution path on the self-hosted supabase host.

## Pitfalls

- **Never `grep -r` over `$HOME`, `~/.hermes`, a repo root or `~/Desktop/Projects` to hunt a number or name.** The trees are huge (greps time out) and macOS silently skips protected folders, so a “no match” is meaningless. Query SQLite stores directly and bound every search to a named directory.
- **Validate the query before reporting absence.** Re-run the sweep with a control term known to exist in that store; if the control also returns zero, the pipeline is broken, not the data. State which sources were checked and returned zero.
- **A query whose output does not parse was REJECTED, not empty.** Flags differ per subcommand — `wacli messages search` takes no `--from-me` (that belongs to `list`), and the wrong flag exits non-zero with EMPTY stdout, after which a JSON parser dutifully reports `hits: 0`. A silent zero from a pipeline is a false absence: check the exit code and the subcommand's `--help` before it reaches the report.
- **One inbound row in a thread is an answer, not a broken query.** A recipient whose entire thread is a single message from them, with nothing outbound, is the proof that no send ever happened on that account — report it as such rather than assuming the store is partial. Say the store's date window so the claim is checkable.
- **Do not trust `strings`/`grep` hits inside the brain's PGLite data files** (`brain.pglite/base/*`, `pg_wal/*`): short digit strings collide with stored hex hashes and produce convincing false positives. Confirm via the brain CLI, which is not on `PATH` — it lives at `~/.agent-fleet/bin/gbrain`.
- **A zero in the app DB does not mean the automation has no record.** The WhatsApp/business lane often keeps its own state outside the app (roster JSON, workflow-state dir, alert JSONL, seen/routed receipts) on the host that runs it. Check the host, not just the deployed app.
- **Check the recipient roster for a match before echoing any promise of one.** Read `active` and `services`/capability together; a request for a specific gender plus a service no active entry carries is unmatchable, and that gap is the real answer.
- **Resolve a recipient's number from whichever store HAS a thread, even when the send belongs to the other store.** The number is often discoverable only in Max's personal WhatsApp store, while the send has to go out from the business store that has never spoken to the person (zero matching chats there). Take the E.164 from the store that has the thread, then drive the send against the store that owns the sending number; a hit in one store is not evidence about the other, and "no chat found" in the business store is a finding about that lane, not a missing number.
- **“Unreplied” is not “no contact”.** A lead can have scripted replies and still no human/practitioner action; separate agent text from human handoff in the report.
- **An accepted handoff is not a completed contact.** A recipient replying “yes, I'll take it / writing now” in their own DM has agreed, not acted. Verification is the recipient's outbound addressed to the client, with a timestamp; if there is none, the finding is “handoff made, contact never happened”, which is the answer Max actually needs.
- **Anchor every media sweep to a date window** derived from the case, not from a “recent” list: the lead's inbound timestamp, the moment the automation promised a reach-out, and the date the client complained about nobody contacting them. A share made at handoff time sits within hours of one of those anchors; sweeping only the latest messages finds only shares made today.

## References

- `references/tantra-studio-lead-sources.md` — the concrete Tantra Studio source map: roster, ping format, workflow-state, routing receipts, lane switch, and where the handoff breaks.
- `references/screenshot-handoff-search.md` — finding a handoff that exists only as screenshots: chat listing, media sweep, filtered download, local OCR, and the identifier-variant grep.
- `scripts/scan-agent-transcripts.py` — read-only sweep of the agent transcript layers (`~/.claude/projects`, `~/.codex`, `~/.hermes/cache/delegation`) for a name, mtime-bounded, printing timestamp, role, file and snippet — the evidence for “drafted / approved / never sent” when nothing reached a message store.

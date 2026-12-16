# Desktop-App Stitch Transport (ChatStorage inbound + bridge outbound)

The transport that WORKED 2026-08-07 when a Baileys bridge session was a ghost
(could send but never received inbound) AND WhatsApp refused fresh QR pairs
for the number. Do not re-pair forever — stitch the two devices that each
work half-way.

## When to use

- Bridge `/health` = connected, `/send` succeeds (user confirms receipt), but
  `/messages` stays `[]` and no `upsert` events log, no matter how many times
  the user texts.
- ChatStorage diagnostic proves the ACCOUNT received the inbound (see the
  ghost-session pitfall in SKILL.md), but a fresh QR pair fails to complete
  (QR rotates, no scan event, no creds written) or the phone says
  "can't link new devices".
- The native WhatsApp desktop app on the gateway host still RECEIVES inbound
  into ChatStorage even when the app is EXPIRED (shows the "This version of
  WhatsApp has expired" update dialog) — receiving keeps working, only
  sending/pairing are blocked.

## Architecture

```
You text 954-275-9666
  → WhatsApp desktop app (gateway host) RECEIVES into ChatStorage.sqlite
  → wa-stitch-loop (cron every 30s) polls ChatStorage for new inbound
  → deterministic policy gate (silence/send/allow)
  → DeepSeek draft with tantra-reply persona (CLI curl)
  → Baileys bridge /send delivers outbound (this session CAN send)
```

Inbound source = the desktop app's SQLite store. Outbound sink = the bridge
websocket. Neither depends on the bridge receiving inbound, so the ghost
session is irrelevant to this path.

## Inbound detection (ChatStorage schema)

macOS WhatsApp.app stores messages in:
`~/Library/Group Containers/group.net.whatsapp.WhatsApp.shared/ChatStorage.sqlite`

Key columns on `ZWAMESSAGE` (CoreData table):
- `ZISFROMME` (0 = inbound, 1 = outbound)
- `ZTEXT`, `ZSTANZAID` (dedupe key), `ZPUSHNAME` (sender display name)
- `ZFROMJID` — inbound sender JID; on modern WhatsApp this is the LID form
  (`122024466882596@lid`), match with `LIKE '%<lid>%'` OR the phone form
- `ZMESSAGEDATE` (epoch-ish sortable timestamp)

Query shape:
```sql
SELECT ZSTANZAID, ZFROMJID, ZPUSHNAME, ZTEXT, ZMESSAGEDATE
FROM ZWAMESSAGE
WHERE ZISFROMME = 0 AND ZTEXT IS NOT NULL AND length(ZTEXT) > 0
  AND (ZFROMJID LIKE '%122024466882596%' OR ZFROMJID LIKE '%17865436688%')
ORDER BY ZMESSAGEDATE DESC LIMIT 10;
```

Dedupe with a `stitch-seen.txt` file of processed `ZSTANZAID`s. The desktop
app writes inbound rows as they arrive, so polling every 30s gives ~30s reply
latency (two cron lines: `* * * * *` + `* * * * * sleep 30; ...`).

## Sending: always use the LID JID

The bridge knows the contact as `122024466882596@lid` (see lid-mapping
pitfall). Send to the LID, not the phone JID:
```bash
curl -s -X POST http://127.0.0.1:3000/send \
  -H "Content-Type: application/json" \
  -d "$(python3 -c "import json,sys; print(json.dumps({'chatId':sys.argv[1],'message':sys.argv[2]}))" "$chat_id" "$reply")"
```

## Pitfalls (both cost real time)

1. **Never interpolate reply text into a `python3 -c "...json.dumps({'message':'''$reply'''})..."` one-liner.** Apostrophes/quotes in the reply text break the payload (`SyntaxError: invalid syntax`), and the loop still "sends" because bash tolerates the empty/broken python output — you get fake success. Pass values as argv (`sys.argv[1]`, `sys.argv[2]`) or build the payload to a temp file with a heredoc, then `curl --data-binary @"$TMP"`.

2. **Top-level `return` in a python heredoc fed to `python3 -` is a SyntaxError (`'return' outside function`).** Wrap the gate logic in `def main():` and call `main()` at the end of the heredoc. The error repeats once per processed message and looks like a transport failure when it's just the helper.

3. **The desktop app HARD-LOCKS ChatStorage.sqlite while it runs — `sqlite3`, `cp`, `ditto`, `.backup`, `immutable=1`, and `nolock=1` all hang or fail.** The app (WhatsApp, PID with multiple FDs on the DB) holds the file in a state where ANY read attempt blocks: interactive `sqlite3` queries time out, `cp` dies with `Interrupted system call`, even Python `sqlite3.connect("file:...?immutable=1&mode=ro")` hangs at connect because the WAL journal is locked. This is NOT fixable with flags — the loop must not depend on reading the live file.

4. **A poll loop that suppresses sqlite stderr will silently lie with `poll: no new inbound`.** Under cron, the loop's sqlite3 call fails FAST (locked) with stderr sent to `/dev/null`, so the loop logs "no new inbound" every tick while the user's messages sit unread in the locked DB. That is the exact "Hermes doesn't see it even when connected" symptom. Diagnostics:
   - Run the loop's EXACT query by hand WITHOUT `2>/dev/null` — if it hangs or errors `database is locked`, the app is the problem, not the query.
   - `lsof <ChatStorage.sqlite>` shows the app's FDs.
   - The WAL file (`ChatStorage.sqlite-wal`) keeps growing — the app IS receiving, the read path is just blocked.
   - Never trust "poll: no new inbound" as proof of no messages; make the loop log sqlite failures distinctly (e.g. `poll: DB-LOCKED`) and retry next tick instead of treating a failed read as an empty read.

## Verified outcome (2026-08-07)

- Bridge session `registered: False` but sends deliver fine (red-herring flag).
- Fresh QR pair: QR rotates, no scan event, session dir stays empty.
- Desktop app expired (update dialog) but still received inbound into
  ChatStorage — confirmed the account + number were healthy.
- Stitch loop processed the user's "Hi" + 4 prior test messages, drafted
  correct Presence Atelier replies via DeepSeek, sent via bridge; log showed
  `LLM-REPLY: ... sent N chars`. Desktop ChatStorage confirmed the outbound
  rows existed in the account history.

## Scripts

`~/.hermes/scripts/wa-stitch-loop.sh` (deployed to mini 2026-08-07) is the
full loop: sqlite3 query → seen-dedupe → gate() heredoc (main()-wrapped) →
draft_reply() (temp-file payload) → bridge /send. Two cron entries every
minute (offset 30s) for sub-minute latency. All cron scripts must live under
`~/.hermes/scripts/` (Desktop is TCC-blocked for cron — see SKILL.md pitfall).

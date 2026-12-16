# Finding a handoff that exists only as screenshots

Brokers (Max among them) share a lead by sending a picture, not a paragraph. The recipient's chat then looks empty to every text query: the message has a `file` and no `text`. This is the procedure that finds it, and the reason a text-only sweep must never be reported as “nobody got it”.

## Steps

1. **List the broker's chats in the app that carries the handoff** (the Telegram userbot here; `telegram-tdl-cli` covers the read/send side of the same tool):

   ```bash
   tdl chat ls -o json > /tmp/tg_chats.json     # [{id, type, visible_name, username}, ...]
   ```

   The list is ordered most-recently-active first, so a share sent in the last hours sits in the first few dozen entries. Private chats dominate the count (~1000); groups and channels are noise for a 1:1 handoff.

2. **Recency sweep: pull the last few messages of the top ~45 chats**, sequentially (`tdl` locks its bolt DB — parallel calls silently write nothing):

   ```bash
   tdl chat export -c "$id" -T last -i 4 --all --with-content -o "/tmp/tg_scan/$id.json"
   ```

   Then filter in Python to messages whose `date` falls in the target window **and** that carry a `file`. That list is the candidate set. The same `-T last -i 4` sweep over practitioner-looking chats — filter the chat list on tantra/massage/healer keywords plus every roster name — catches shares older than today.

3. **Sweep a named window per candidate chat** when the case has a date anchor (lead arrived, promise made, client complained). Export more depth (`-i 80 --with-content`) and keep the image messages inside the window:

   ```python
   [m for m in d['messages'] if m.get('file')
    and datetime(2026,9,1) <= datetime.fromtimestamp(m['date']) <= datetime(2026,9,6)]
   ```

4. **Download only the messages you need.** `tdl download` accepts the same JSON shape as `export`, so write a filtered file containing just those message ids and point the download at it — far cheaper than pulling a whole chat's media:

   ```python
   keep = [m for m in d['messages'] if m.get('id') in ids]
   json.dump({'id': d['id'], 'messages': keep}, open('/tmp/dl_x.json', 'w'))
   ```

   ```bash
   tdl download -f /tmp/dl_x.json -d /tmp/tg_dl
   ```

   Filenames land as `<chatid>_<msgid>_<file>.jpg`, so provenance survives the download.

5. **OCR locally and grep the identifier variants.** Local OCR is deterministic and free; a vision call per image does not scale past a handful. `tesseract` is installed at `/opt/homebrew/bin/tesseract`:

   ```bash
   for f in /tmp/tg_dl/*.jpg; do
     tesseract "$f" - 2>/dev/null | grep -E "70603|24727|Shristi|\+91|91 " && echo "^^ $f"
   done
   ```

   Grep every variant from the One Rule (`70603 24727`, `7060324727`, `+91 70603 24727`, the bare name, the JID digits) — a WhatsApp header shows `+91 70603 24727` while a contact card shows `~Name`, so one variant is never enough.

6. **Confirm direction and story before reporting.** Read the surrounding text messages of the hit chat, not just the hit, for the offer, the acceptance, and any later “I'll write to her”. That is what turns “the number is in this chat” into “he took it and never contacted her”.

## Notes and pitfalls

- A hit on the number in the broker's chat proves the share; it does **not** prove the client was contacted. Look for the recipient's own outbound to the client.
- Two screenshots sent minutes apart are usually two different leads (the second often captioned “here's another”) — OCR each file individually instead of assuming one caption covers both.
- `tdl`'s JSON carries no `out` flag, so take direction from content: the broker's own words (offers, “I'll take it”, translations) versus the recipient's replies. Russian-language threads among Bali practitioners are normal; language is not a filter for who is who.
- The chat-list order is a recency heuristic, not a guarantee — when the case hinges on it, sweep the named practitioner/roster chats explicitly rather than trusting the top-N slice.
- A manual handoff is often recorded nowhere else: no CRM row, `rotation.matchCount` still 0. That is normal for a screenshot share and is not evidence it did not happen.

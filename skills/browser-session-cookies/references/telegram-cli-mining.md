# Mining Telegram chats via tdl CLI

tdl (Telegram Downloader, `/opt/homebrew/bin/tdl`, ~/.tdl/data bolt storage) is
the logged-in Telegram session on this machine. Use it to read/search the user's
chats without a browser.

## Inventory
```bash
tdl chat ls          # list chats: ID, Type, VisibleName, Username, Topics
```
Groups show topics (e.g. УБУД | ЧАТ topic 66538 = Жилье). Note: group display
names may be Russian; topic ids are numeric.

## Export messages
```bash
# JSON written to -o. NOTE: file is ONE JSON object {"messages":[...]}, not
# line-delimited despite the .jsonl convention — parse with json.load, not line-by-line.
tdl chat export --chat <chatId> --topic <topicId> -T last -i 400 --all --with-content -o /tmp/chat.jsonl
```
- `-T last -i N` = last N messages (default type `time` needs an input range and
  yields nothing without it).
- `--all` includes non-media messages; `--with-content` includes text.
- Message fields: `id`, `type`, `file` (media filename), `date` (epoch), `text`.

## Sender identification
```bash
tdl chat export --chat <chatId> --topic <topicId> -T id -i <msgId> --raw -o /tmp/raw.jsonl
```
`--raw` gives the MTProto dict: `msg['raw']['FromID']['UserID']` = poster's
Telegram user id. Map to name/username:
```bash
tdl chat users --chat <chatId>    # exports users; may be rate-limited to a few
```
Rate limits are common ("Occasional suspensions are due to Telegram rate
limitations") — pause between exports.

## Download listing/media photos
```bash
tdl download -u "https://t.me/c/<chatId>/<msgId>" -d /tmp/tg_media
```
Media in a topic posts as a group (`file` fields like `5892990169055433305.jpg`).
Downloaded files land as `<chatId>_<msgId>_<filename>`.

## Known housing-relevant chats (Aug 2026, Ubud/Bali)
- 1816698199 УБУД | ЧАТ — topic 66538 Жилье (housing)
- 1500496955 Secret Talks — topic 24149 Жилье на Бали (housing, active)
- 1278052827 Бали Объявления, 1640458610 Бали Объявления 🇮🇩, 1292776775 Бали Чат Маркет
- 1159805676 Активный Убуд, Бали — mostly events; occasional housing
- 1338231200 Бали Чат Убуд — mostly news/spam; housing redirects to @balichatarenda

## Pitfalls
- Grep the JSON in Python, not shell: one giant JSON object.
- Topic exports only contain messages posted in that topic.
- Housing posts often have minimal text ("6млн все включено!") — the details
  live in photos; download them and analyze with analyze_photos_gemini.py.
- Phone numbers in Telegram posts are usually full/unmasked (unlike FB).

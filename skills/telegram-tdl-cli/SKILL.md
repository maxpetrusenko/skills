---
name: telegram-tdl-cli
description: "Use when reading/sending Max's Telegram DMs via tdl CLI."
version: 1.0.0
platforms: [macos]
metadata:
  hermes:
    tags: [telegram, tdl, userbot, dm, messaging, bali]
    category: gateway
---

# Telegram via tdl CLI (userbot)

Read and send Telegram DMs using Max's real Telegram account (userbot), not the Hermes bot.

## When to use
- "check my tg dm / private dm", "read telegram chats", "who messaged me on telegram"
- Sending follow-up messages from Max's account to other people/chats (approved per task)

## Setup / state
- Binary: `tdl` (Homebrew), session already logged in at `~/.tdl/` (bolt DB + data.kv). Do NOT re-login.
- Max's user id: `183258200` (Saved Messages / "me" peer = that id; "me" name does NOT resolve).
- Full chat list: `tdl chat ls > /tmp/tg_chats.txt` (~1000+ chats; format: ID Type Name Username Topics).

## READ: export messages from a chat
```bash
tdl chat export -c <chat_id_or_username> -T last -i 40 --all --with-content -o /tmp/tg_exports/<id>.json
```
- `--with-content` gives the message TEXT (required); without it you only get file refs.
- JSON: `{"id": <peer>, "messages": [{"id", "type", "date" (unix), "text", "file"}]}` — text messages only.
- The export does NOT set an `out` flag on Max's own messages — do not verify sends via `out`; verify by text.
- Run exports SEQUENTIALLY (`for id in ...; do tdl chat export ...; done`). Parallel xargs on the same bolt DB causes silent failures (files never written).

## SEND: send a text message as Max (clone-forward trick)
tdl has no `send`; use `forward --mode clone` with `--edit`:

1. Build a source JSON with the TARGET chat id and ONE real message id from that chat (use the max id from its export), and the text you want to send:
```python
out = {"id": <chat_id>, "messages": [{"id": <real_msg_id>, "type": "message", "date": 1786285000, "text": "YOUR FOLLOW-UP TEXT HERE"}]}
json.dump(out, open("/tmp/fu_<chat_id>.json", "w"))
```
2. Send (edit arg = quoted JSON string; read it back from the file):
```bash
tdl forward --from /tmp/fu_<chat_id>.json --to <chat_id> --edit "$(python3 -c "import json;print(json.dumps([m['text'] for m in json.load(open('/tmp/fu_<chat_id>.json'))['messages']][0]))")" --mode clone
```
3. Verify: re-export the chat, check the text is the newest message. (`--dry-run` also works.)

### Pitfalls (learned the hard way)
- **The text to send MUST live in the JSON file's `messages[].text`.** The bash loop reads the edit text FROM the file. If you put a placeholder ("src") in the file and only kept the real text in a Python dict, you will send "src" to real people. Build the file with the final text, then loop over the file.
- `--edit` is an expression: plain multi-word strings fail ("unexpected token"); pass a QUOTED string: `--edit '"text with spaces"'`.
- `--mode clone` sends a fresh message with NO "Forwarded from" attribution (verified). Default `direct` mode forwards with attribution — avoid for follow-ups.
- Send sequentially (same bolt DB lock issue as exports).
- Message ids: the source message id must EXIST in the source chat (tdl fetches it; fake ids error "get message").
- No delete in tdl — if you send junk, send a corrected follow-up and tell Max; he can delete bubbles from the app.
- Screen Recording TCC is denied on this Mac: `screencapture`, `peekaboo see`, `computer_use` vision/som all return empty. Telegram Desktop exposes NO accessibility content either (custom-drawn; AX tree only shows menus). So the tdl path is the ONLY way to read/send Telegram here. If tdl is somehow not logged in, ask Max to run `tdl login` once.

## Example flow (Bali bike rental DMs, 2026-08-09)
1. `tdl chat ls | grep -iE "rent|bike|scooter|motor"` → candidate private chats
2. Export each, parse text, rank (price/month, keyless, delivery, deposit, helmet)
3. Follow-up missing prices via clone-forward; verify each by text
4. Doc at `~/Desktop/Projects/bali-bike-rental-candidates-2026-08-09.md`

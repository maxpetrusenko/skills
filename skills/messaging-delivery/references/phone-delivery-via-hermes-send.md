# Phone delivery via hermes send — field-tested 2026-08-06

Task: after a coin-selling research session (where to sell American Eagles near 33315), Max asked: "once complete send me addresses to hermex on the phone."

## Diagnostic path that worked

1. `wacli doctor` → STORE /Users/maxpetrusenko/.wacli, AUTHENTICATED false, CONNECTED false → wacli cannot send without re-pairing. Dead end, move on.
2. Config check: `whatsapp:` channel + `hermes-whatsapp` plugin present in ~/.hermes/config.yaml — but `ls ~/.hermes/whatsapp/session/` was EMPTY and gateway.log startup showed NO whatsapp adapter connected (only telegram, discord, matrix-failed, webhook).
3. `cat ~/.hermes/channel_directory.json` → only live platform: `telegram` with DM "Max Petrusenko" id `183258200`.
4. `hermes send --list telegram` → confirms target line: `telegram:Max Petrusenko  [183258200]`.
5. Send with subject + body:
   `hermes send --to telegram:183258200 --json --subject "Coin shops near 33315 (silver ~\$62/oz)" "BEST: get a free online quote first ..."` 
   → `{"success": true, "platform": "telegram", "chat_id": "183258200", "message_id": "3373"}`.

## Lessons

- The channel directory + gateway log tell you what is live; config.yaml only says what is configured.
- `hermes send` needs no running gateway for Telegram — it reuses bot credentials from ~/.hermes/.env.
- Phone message format that worked: subject header with context (spot price), numbered list of addresses each with phone + hours, one-line strategy note, tax/cash caveat. Compact, no tables.
- Mini hostname (`maxsmacmini`) did not resolve from the main Mac; don't assume the mini is reachable by short name for gateway checks — check local channel_directory.json first.

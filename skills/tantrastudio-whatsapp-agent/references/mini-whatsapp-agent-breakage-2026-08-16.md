# Mini WhatsApp Agent Breakage #4 — dual-agent collision (2026-08-16)

Evidence doc for the session that diagnosed "our agent broke replying to
people on tantra studio" (review only, no fixes applied at session end).
Companion to `mini-whatsapp-agent-breakage-2026-08-13.md`.

## Symptom vs reality

- User: "agent broke replying to people."
- wa-cli-loop log looked HEALTHY: `poll: cycle done` every 60s, lockdir
  working, no errors — but ZERO `INBOUND` lines for ~45h (last real one:
  2026-08-14 04:54:33).
- The loop was NOT dead. It was blind: every lead already looked handled.

## Root cause chain

1. **Two transports on the same number.** The Hermes gateway + Baileys
   bridge (`node bridge.js --port 3000` in tmux `wa-bridge`, started
   Thu 5PM) ran `WHATSAPP_MODE=bot WHATSAPP_ALLOWED_USERS=*` open-DM on the
   SAME 954-275-9666 the wa-cli-loop serves. Two linked devices on one
   number (whatsmeow_device row: `19542759666:5`, platform iphone).
2. **Loop starvation via history.** The gateway's outbound replies sync
   back into wacli.db as from_me=1 rows. The loop's candidate filter drops
   any inbound that has an outbound AFTER it (`last_out_ts > ts` →
   "owner already handled"). Gateway replies → loop skips → no INBOUND log.
3. **Wrong persona answering.** gateway.log shows the MAIN agent replying
   to a lead (Josh, 57175393186020@lid) with web-research answers:
   15:54 (1675 chars), 16:47 (926), 16:58 (1658), 20:01 (1445), 20:04
   (1674), 20:08 (432). wacli.db captured the actual sent text containing
   LEAKED TOOL LOGS: `⚙️ mcp*scrapling*get...`, `🔍 Searching the web for
   "Darren Cyrus" "Bear Soul Wellness"`. Automation-language leak straight
   to a client — violates tantra-reply hard rule.
4. **Both transports dead at the same instant.** gateway.log mtime stops
   at 2026-08-15 20:08:36; wacli.db max message ts = 2026-08-15 20:08:36;
   bridge log flapping `Connection closed (reason: 428). Reconnecting in
   3s...` + `ERR_MODULE_NOT_FOUND: link-preview-js` (non-fatal noise).
   After that: radio silence from every lane.
5. **Self-healing never ran.** `wa-monitor.sh` + `wa-bridge-watchdog.sh`
   cron entries point at `/Users/maxsmacmini/Desktop/Projects/manager/
   scripts/` → every tick `Operation not permitted` (macOS cron TCC trap
   on ~/Desktop paths — documented in whatsapp-gateway-operations). The
   monitor DID fire `hermes -z` fix attempts 8+ times, all `Terminated:
   15` at the 600s timeout. Gateway runs as detached fallback (launchd
   plist exists but NOT loaded) → zero supervision, no auto-restart.

## Read-only probe recipes (all safe, no sends)

```bash
ssh mini
# 1. Loop alive but blind? Last INBOUND vs chats list LAST timestamps.
grep -E "INBOUND" ~/.hermes/logs/wa-cli-loop.log | tail -n 3
wacli chats list --store ~/.wacli | head -25
#    (chat LASTs newer than last INBOUND = loop ignoring live traffic)

# 2. Who is actually answering? gateway.log activity + mtime.
grep -E "inbound message: platform=whatsapp|Sending response .* to " \
  ~/.hermes/logs/gateway.log | tail -n 12
ls -la ~/.hermes/logs/gateway.log        # mtime = last gateway action

# 3. Last synced message across the whole store.
sqlite3 ~/.wacli/wacli.db \
  "select datetime(max(ts),'unixepoch','localtime') from messages;"

# 4. Bridge health + reconnect flapping.
curl -s -m 5 http://localhost:3000/health
tail -n 5 ~/.hermes/logs/wa-bridge.log   # look for reason 428 loop

# 5. Cron self-healing dead? TCC trap check.
tail -n 6 ~/.hermes/logs/wa-monitor-cron.log
tail -n 6 ~/.hermes/logs/wa-bridge-watchdog-cron.log
#    "Operation not permitted" = cron entry points at ~/Desktop path.

# 6. Loop script integrity (transient 'command not found' = mid-copy).
ls -la ~/.hermes/logs/wa-cli-loop-cron.log
```

## Verification pitfalls hit while probing

- **zsh = expansion**: `echo ===X===` inside `ssh mini 'zsh -lc "..."'`
  fails (`==X=== not found`). Use quoted markers (`echo "NOW: ..."`) or a
  scp'd bash script. Long heredocs with nested quotes also break — write a
  `.sh` to /tmp, scp to mini, `bash /tmp/x.sh`.
- **wacli not on non-login PATH**: cron script exports its own PATH
  (`/opt/homebrew/bin:$HOME/.local/bin:...`); `bash /tmp/x.sh` via ssh
  does NOT — export PATH first or wacli is "command not found".
- **`wacli doctor` shows CONNECTED false during an in-flight loop sync** —
  the loop holds the store lock up to 90s/cycle; don't read CONNECTED as
  "transport dead" while `LOCKED true, pid=...` is the loop's own sync.
- Do NOT run a manual `wacli sync` while the cron loop holds the lock
  (store lock conflict). Read wacli.db directly for the same info.

## Decision pending (fix direction, chosen at session end)

1. Kill the gateway lane for 954: stop tmux `wa-bridge` + gateway
   whatsapp adapter → leave ONLY wa-cli-loop on the number (it then sees
   fresh inbound first and the suppression mechanism disappears).
2. Repair monitor/watchdog cron paths to `~/.hermes/scripts/`.
3. Only then consider the 428 question (bridge session may be
   rate-limited by two devices on one number).

## RESOLVED 2026-08-16 (fixes applied + audio added)

All three directions applied, plus voice-note support:

1. **Bridge lane killed.** `tmux kill-session -t wa-bridge` + `pkill -f
   "bridge.js --port 3000"`; port 3000 free, no bridge processes. The
   `wa-bridge-watchdog.sh` and `wa-monitor.sh` crons were REMOVED from the
   mini crontab (they existed to resurrect/monitor the bridge — with the
   bridge gone they only recreate the dual-transport). Only
   `wa-cli-loop.sh` (every 60s) owns 954. Gateway config keeps whatsapp
   `enabled: false`.
2. **Watchdog/monitor cron paths** — moot; crons removed rather than
   repointed (loop health = the `wa-cli-loop.log` cycle lines; a future
   monitor should watch that, not the bridge).
3. **428** — not seen since the bridge removal; the dual-device conflict
   was the likely driver.
4. **NEW — voice-note (audio) support in wa-cli-loop.sh:**
   - wacli stores voice notes with `media_type='audio'` AND a literal
     `'[Audio]'` placeholder in `Text` (verified: messages list JSON
     exposes `MediaType`; do NOT key off empty text).
   - Collector flags `MediaType in (audio, ptt, voice)` → emits `[AUDIO]`
     marker rows.
   - Main loop: `wacli media download --store ~/.wacli --chat <jid> --id
     <mid> --output ~/.hermes/audio_in` → curl whisper
     (`https://llm.maxpetrusenko.com/v1/audio/transcriptions`, model
     `whisper`, Bearer `LLM_GATEWAY_API_KEY` from `~/.hermes/.env` —
     added 2026-08-16) → transcribed text replaces the marker and flows
     through the normal gate/scripted/LLM path. Transcription failure or
     download failure → gentle "could you type it instead?" nudge + mark
     handled (+ escalate if the nudge send fails).
   - Pre-flight verified: whisper endpoint works from the mini (16kHz wav
     → clean transcript); `wacli media download` syntax correct (old Jun
     rows 403 = expired WhatsApp media, expected; fresh notes work).
   - **MULTI-LANG (2026-08-16 round 2):** the gateway now serves
     `whisper-multi` (ggml-small.bin, multilingual) next to `whisper`
     (base.en); `-l auto` is forced so whisper detects + transcribes in the
     source language and returns `{text, language, language_confidence}`
     (parsed from stderr `auto-detected language: xx (p = ...)`). The temp
     file extension is sniffed from magic bytes (OggS→.ogg etc.) — whisper
     picks its decoder by extension. **whisper.cpp in this build cannot
     decode ogg/opus** (0 frames) — the loop normalizes with ffmpeg
     (`ffmpeg -y -loglevel error -i in -ar 16000 -ac 1 out.wav`, installed
     on mini 2026-08-16 via brew) before STT.
   - Loop language layer (both voice AND text): voice → whisper's detected
     language; text → Cyrillic→ru, ASCII→en, else qwen3 classify. Non-EN is
     translated to English via local ollama qwen3:8b (think:false —
     qwen3 default reasoning mode returns empty `content`) for the
     gate/scripted/intent matching; the final reply is drafted in the
     client's language (DeepSeek gets `The client wrote in <lang>. Reply in
     <lang>.`). Deterministic policy replies stay English. Scripted English
     replies are suppressed for non-EN (forced to LLM draft).
   - Whisper-multi verified: RU voice → Russian transcript + language ru
     (p=0.988); EN → en. qwen3 translate: RU→EN clean; classify+translate
     via `LANG|TRANSLATION` format for unknown scripts.
   - Max's own test chat (`122024466882596@lid`) was REMOVED from
     `SKIP_CHATS` for the flow test (his texts now reach the loop);
     restore the skip after testing unless he wants it open.
   - Backups on mini: `wa-cli-loop.sh.bak{1,2,3}-20260816`; manager copy
     synced at `~/Desktop/Projects/manager/scripts/wa-cli-loop.sh`.
   - **MEMORY FIX (2026-08-16 round 3):** the draft builder fed DeepSeek
     `msgs[-8:]` on wacli's raw NEWEST-first order → thread context was the
     8 oldest of the last 10, missing the previous reply + current message,
     reverse-ordered. "Hi. Did you listen to audio" got a fresh greeting.
     Fix: sort ascending by Timestamp before `[-8:]`. SECOND fix: scripted
     canned replies (GREET etc.) now get an active-thread override — if the
     agent replied in the chat within 12h, scripted → LLM draft so the
     conversation memory is used. Backups `wa-cli-loop.sh.bak-memory-*`,
     `.bak-thread-*`. Symptom to watch: follow-ups starting with "hi"
     greeting fresh = regression of this fix.
   - **AUDIO-REFERENCE REPROCESS (2026-08-16 round 4):** text follow-ups
     like "did you listen to audio" / "listen to audio above" triggered the
     LLM to apologize ("the audio isn't coming through") because it never
     had the audio content. Now: if a text message references audio, the
     loop finds the chat's most recent from_me=0 media_type=audio note
     (`sqlite3 wacli.db`), downloads + converts + transcribes it via the
     shared `audio_transcribe()` fn, and grounds the reply in the real
     transcript. PROVEN end-to-end on the 02:24 note: Ogg Opus 48k →
     ffmpeg → whisper-multi → "Hi, I would like to join as a tantra
     practitioner teacher. So what should I tell you?" (en, p=0.73).
     Backup `wa-cli-loop.sh.bak-audioref-20260816`.
   - **REGRESSION TESTS (2026-08-16 round 4):** `test-audio-lane.sh` at
     `~/.hermes/evals/tantra-whatsapp/` (mini) + review copy
     `tantraStudio/docs/evals/test-audio-lane.sh`. 14 checks: collector
     MediaType flagging, language heuristic, audio-reference regex, and
     whisper-multi transcription against EN + RU fixtures
     (`fixtures/en-sample.wav`, `ru-sample.wav`). Run after ANY audio/loop
     change: `bash ~/.hermes/evals/tantra-whatsapp/test-audio-lane.sh`
     (needs the gateway up + LLM_GATEWAY_API_KEY in mini ~/.hermes/.env).

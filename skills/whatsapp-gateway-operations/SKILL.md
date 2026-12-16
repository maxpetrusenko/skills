---
name: whatsapp-gateway-operations
description: Use when configuring, pairing, troubleshooting, or operating Hermes WhatsApp gateway adapters, especially Baileys/wacli-style local bridges, dedicated agent numbers, QR pairing, group mention gating, and safe gateway restarts.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [whatsapp, gateway, hermes, baileys, qr-pairing, tmux, messaging]
    related_skills: [hermes-agent, whatsapp-customer-drafts, hermes-agent-operations]
---

# WhatsApp Gateway Operations

## Overview

Use this skill for operational WhatsApp connectivity work, not for drafting customer replies. The job is to safely connect or repair a WhatsApp transport for Hermes: inspect current gateway ownership, configure bot/self-chat mode, run QR pairing, verify credentials, restart or reload the gateway without killing hot work unnecessarily, and prove the adapter responds as expected.

WhatsApp is external/user-visible. Read-only inspection and local config diagnostics are fine under standing ops consent; outbound messages, group posts, destructive resets, and production gateway restarts need explicit scope or a careful drain/restart decision.

## When to Use

Use when the user asks to:

- pair a WhatsApp number with Hermes;
- show or regenerate a WhatsApp QR code;
- configure a dedicated agent WhatsApp number;
- add Hermes to a WhatsApp group and respond only on mention;
- troubleshoot missing `creds.json`, Baileys bridge failures, gateway adapter status, or QR expiry;
- inspect WhatsApp gateway mode, allowlists, mention patterns, or group policy;
- verify that WhatsApp inbound/outbound gateway plumbing works.

Do not use for:

- writing WhatsApp customer replies — use `whatsapp-customer-drafts`;
- casual local WhatsApp history lookup unless the task is gateway transport state;
- bulk or proactive messaging.

## Core Workflow

1. Identify the gateway owner.
   - On Max's fleet, the always-on mini commonly owns messaging gateways; do not assume the current laptop is the gateway runtime.
   - Check the live host and Hermes install shape before changing anything.

2. Inspect before editing.
   - Verify `hermes`, `node`, `tmux`, and the WhatsApp bridge directory.
   - Check whether the session already has `creds.json`.
   - Redact secrets when showing `.env` or config excerpts.

3. Configure mode and safety gates.
   - For a dedicated agent number, prefer `WHATSAPP_MODE=bot`.
   - For personal self-chat automation, use the existing self-chat pattern if already configured.
   - DMs should usually be allowlisted to the user first.
   - Groups should usually require mention/reply gating to avoid noisy autonomous replies.
   - Typical explicit mention patterns include `@maxsagent` and `@hermes`.

4. Pair with a durable interactive lane.
   - QR pairing needs a live terminal long enough for the user to scan.
   - Prefer `tmux` on the gateway host so the QR survives SSH disconnects.
   - If nested SSH quoting gets brittle, stop fighting shell quotes: write a tiny helper script locally or remotely, then run it.
   - Capture the tmux pane and/or log so the QR can be pasted back to the user.

5. Verify pairing.
   - Check for `~/.hermes/whatsapp/session/creds.json` or the configured session path.
   - Confirm the pair-only bridge exited successfully or reported connected.
   - Only then set/confirm `WHATSAPP_ENABLED=true`.

6. Restart or reload gateway carefully.
   - Prefer Hermes gateway commands over killing processes directly.
   - If other hot gateway sessions may be running, use the fleet's maintenance/drain coordinator when available.
   - Verify `hermes gateway status` and adapter health/logs after restart.

7. Test behavior.
   - DM test from the allowed user.
   - For group usage, verify that unmentioned messages do not trigger responses and mentioned messages do.
   - For a group such as a farm/client chat, explain the exact invocation format and the scope boundary.

## Safe Pairing Pattern

For dedicated agent-number group testing, see `references/agent-number-group-test-and-pairing.md` for the field-tested phone-number pairing, deterministic PATH, pair-only cleanup, and isolated test-group verification sequence.

On the gateway host, the shape is:

```bash
SESSION="$HOME/.hermes/whatsapp/session"
BRIDGE="$HOME/.hermes/hermes-agent/scripts/whatsapp-bridge"
mkdir -p "$SESSION" "$HOME/.hermes/logs"
cd "$BRIDGE"
WHATSAPP_MODE=bot WHATSAPP_ALLOWED_USERS=<user-phone-e164-no-plus> \
  node bridge.js --pair-only --session "$SESSION" 2>&1 | tee "$HOME/.hermes/logs/whatsapp-pair.log"
```

For remote pairing, put that inside a tmux session and capture the pane:

```bash
tmux kill-session -t whatsapp-pair 2>/dev/null || true
tmux new-session -d -s whatsapp-pair -x 110 -y 45 'zsh -lc "<pairing-command>"'
sleep 8
tmux capture-pane -t whatsapp-pair -p -S -200
```

If quote escaping starts consuming the task, use a helper script instead of clever one-liners. See `references/remote-whatsapp-qr-pairing.md`.

### Phone-Number Pairing Fallback

If QR pairing is flaky or the user is pairing a dedicated agent phone remotely, use WhatsApp's phone-number pairing flow instead of repeatedly regenerating QR codes. Run a small Baileys helper in tmux, request a pairing code for the agent number, have the user enter it under WhatsApp → Linked Devices → Link with phone number instead, then keep the helper alive until connection opens and creds are saved.

Important: `creds.json` proves only that credentials exist. It does not prove the session is currently valid. Always verify the bridge `/health` reports `status: connected`. If the bridge log says `Logged out. Delete session and restart to re-authenticate.`, archive the session directory and pair again rather than repeatedly restarting Hermes.

For the full field-tested sequence, including group proof and monitor pitfalls, see `references/phone-number-pairing-and-group-test.md`.

For the 2026-08 pairing saga (VoIP 405 rejection signatures, Baileys ESM helper placement, open-DM dual-config, Doppler credential hunt), see `references/voip-pairing-and-cred-hunt-2026-08.md`.

For the end-to-end live-agent run (open-DM config, 0.5s latency tuning, durable tmux + safe watchdog, reply-voice grounding via a tantra-reply skill), see `references/mini-live-agent-runbook.md`.

For the client-facing auto-reply lane on the tantra number — hardcoded keyword routing, onboarding flow, Bali/geo hard-block policy, language policy (Balinese = hard stop), retry pacing, escalation-to-owner email flow, practitioner onboarding lane, and the golden-path eval harness pattern (golden.json + rubrics.json + run_evals.py with deepseek judge) — see `references/tantra-wa-auto-reply-lane.md`.

For the **live-lane audit workflow** (query `~/.wacli/wacli.db` directly — wacli is not on the non-login PATH; DB timestamps are UTC while the loop log is local EDT, align before suspecting a second transport; state-file health checks; transcript spot-checks for burst spam / LLM misroutes / dead leads) — see `references/wa-loop-live-audit.md`. Re-runnable probes: `scripts/wa-chat-report.py` (chat activity + in/out balance) and `scripts/wa-transcript.py <jid...>` (chronological transcripts). That reference also carries the **volume / cold-contact audit** (per-day outbound splits, distinct recipients, cold share, unnamed group-member share — the composition metric that actually predicts a restriction) and the **`401 logged out from another device` triage** (events land in the err log, the reason string cannot distinguish a ban from a re-link, the phone decides, and a sender STOP file is not cleared until it has).

For the **stable CLI transport** (the answer when a gateway-spawned Baileys bridge keeps dying under adapter supervision): run the ALREADY-PAIRED bridge standalone in tmux + a cron poll loop over `/messages`→gate→`/send` (`wa-tantra-loop.sh` + `wa-bridge-watchdog.sh`), and the wacli notes (dedicated `--store`, QR-only auth, **wacli is NOT a dead-end — after a completed scan the pure-CLI loop `wa-cli-loop.sh` (sync → messages list → gate → DeepSeek draft → `wacli send text`) became the FINAL WINNING transport with real delivered message IDs**; `--idle-exit` needs duration units like `15s` — use `300s` so the scan doesn't time out; `wacli messages list --json` is PascalCase (`data.messages[]` with `MsgID`/`SenderJID`/`Timestamp`/`FromMe`/`Text`) so lowercase-key parsers silently return nothing; `AUTHENTICATED` from `doctor` ≠ usable session — verify with `wacli sync` (stale wrong-account stores EOF with a websocket read error); inspect `whatsmeow_device` jid/lid in `session.db` before assuming a found store belongs to the agent number — the mini's `~/.wacli` was Max's personal 6688 session; a stale `store is locked ... pid=<dead-pid>` clears by archiving the store dir and starting fresh; copy the binary between Macs instead of `brew install` (formula drifts to an unrelated cask); **never `timeout`-kill `wacli sync` — a killed sync leaves a stale store lock that makes the next `wacli send` fail (`store is locked ... pid=<dead-pid>`); retry sends 3x clearing `$STORE/LOCK` between attempts, retry DeepSeek drafts 3x with backoff, guard the loop with a mkdir-based lock (macOS has no `flock`) + mark messages seen FIRST — see `references/wacli-cli-transport.md` for the duplicate-reply fix (mark-seen-after-send caused one message to be answered 3–5x by overlapping cron runs)**) — see `references/wacli-cli-transport.md`. For voice-note (audio) inbound: wacli stores them as `MediaType: audio` + a literal `[Audio]` Text placeholder (key on MediaType, NOT empty text), download via `wacli media download`, ffmpeg-normalize to 16k wav, transcribe via the gateway's `whisper-multi` (multi-language, `-l auto`, returns detected language), then run the normal gate — plus the full multi-language layer (Cyrillic/qwen3 detect, qwen3 `think:false` EN translation, reply in client's language) — see `references/wacli-voice-note-stt.md`.

For a **proactive one-shot send from the studio number** (Max says "send <person> the message" and there is no existing chat): add the recipient to the roster's `known_contacts` FIRST or their reply gets answered in the client lane; then quiet hours (09:00-21:00 WITA computed in-script, never from the host clock), a once-only marker plus a self-removing crontab line, verification across MULTIPLE candidate jids (the store keys a chat by LID), and a direct Telegram Bot API alert on both success and failure — see `references/one-shot-outreach-send.md`.

For the **desktop-app stitch transport** (the answer when the bridge session is a ghost that can send but never receives AND fresh QR pairs keep failing): poll the native WhatsApp desktop app's `ChatStorage.sqlite` for inbound (ZWAMESSAGE rows — works even when the app is EXPIRED/update-blocked, receiving keeps working), run the policy gate + DeepSeek draft, and send outbound via the bridge `/send` to the LID JID. Cron every 30s. Includes the two JSON/heredoc pitfalls that cost real time (reply-text interpolation breaking `json.dumps` one-liners; top-level `return` in gate heredocs) AND the ChatStorage hard-lock reality (the running app blocks every read path — sqlite3/cp/ditto/immutable=1 all hang — so a stderr-suppressed poll loop silently logs `no new inbound` while messages sit unread; log DB-lock failures distinctly and never trust an empty poll as proof of no messages) — see `references/desktop-app-stitch-transport.md`.

For the **health API + monitor + Hermes self-healing escalation** triad (health JSON script + `*/2` monitor that restarts the bridge on first failures and escalates to a rate-limited `hermes -z` diagnostic/fix one-shot on persistent failure; plus the loop-log-touch liveness gotcha and the end-to-end verification pattern without a second phone) — see `references/health-monitor-self-healing.md`.

To turn terminal-art QR output (wacli/Baileys `--json`) into a scannable PNG without qrencode: `scripts/render-block-qr.py <art-file> <out.png>` (decodes ██▀▄ block art → PGM → sips PNG).

For a **wacli QR pairing that ends in a PNG you can hand to the user** — free the store lock by booting out the sync supervisor, `wacli auth logout`, then `wacli auth --qr-format text --timeout 300s` and pipe the one-line `https://…` payload into `qrencode -o qr.png -s 12 -m 4` — see `references/wacli-pairing-qr.md`. It carries the two traps that cost a cycle each: `--timeout` rejects a bare number (`300s`, not `300`), and `brew install qrencode` fails with a proxy TLS error unless the proxy env is unset for that command.

To run the stable CLI transport against an already-paired standalone bridge (cron-friendly, idempotent fetch→gate→draft→send loop): `scripts/wa-poll-loop.sh` — the pattern that survived when the gateway adapter kept killing its spawned bridge (needs a per-lane `POLICY_GATE_PY`, `DEEPSEEK_API_KEY`, and `$PERSONA`).

For the 2026-08-17/18 single-agent-router hardening batch — POLICY_REPLIES exemption from the active-thread LLM override (deterministic answers must fire even in active threads), FIND-vs-JOIN and TEACH-vs-SESSION intent lanes, chat archiving after booking+rating (archived-chats.txt), deeper LLM context window (20 msgs × 600 chars), hybrid agent routing for research-y asks (agent_route → `hermes -z` one-shot with hold line + fallback), LID contacts have no phone locally, and the UTC-vs-local log timestamp trap — see `references/loop-hardening-2026-08-17.md`.

## Two WhatsApp Transports on Max's Fleet

A WhatsApp "agent number" on Max's stack can be served by two DIFFERENT transports — do not assume they are interchangeable:

1. **Hermes gateway (Baileys/wacli) on the Mac mini (`maxiclaw`)** — owns `+1 (954) 275-9666` via a linked WhatsApp Business session (`~/.hermes/whatsapp/session/creds.json`). This is the "hermes controls the number" path. Check: `ssh maxiclaw 'zsh -lc "hermes gateway status"'`; `WHATSAPP_ENABLED` in `~/.hermes/.env`; bridge `/health` must report connected (creds.json alone does NOT prove a live session). NOTE: state has FLIPPED over time — hardened off 2026-05-26 (`WHATSAPP_ENABLED=false`, allowlist pointed at retired 786), but 2026-08-07 live check showed it RE-ENABLED and connected (`WHATSAPP_ENABLED=true`, gateway.log `✓ whatsapp connected`) with open DM policy. **As of 2026-08-16 the gateway whatsapp adapter is DISABLED again and the number is served SOLELY by the wacli CLI loop (`wa-cli-loop.sh` cron on the mini, every 60s); the Baileys bridge (port 3000) + its watchdog/monitor crons were killed** — running both on the same number caused the loop to go blind (gateway outbounds marked inbounds "owner handled") and leaked wrong-persona replies to clients. Never trust a dated status note here — always verify the live gateway log + env on the host before choosing a delivery target (see `messaging-delivery` per-host guidance).
2. **Meta WhatsApp Cloud API (graph.facebook.com)** — used by server-side apps (e.g. the TantraStudio app on the Contabo VPS). Requires a Meta developer app, a business number registered with Meta, an access token + phone number ID. Token/phone-ID pairs live in Doppler `api_keys` (mirrored into Coolify env).

If the auto-reply lives in a server app that uses the Cloud API, pairing the Hermes gateway does nothing for it, and vice versa. Decide the transport first; "the agent didn't reply" is usually a missing-transport problem, not a drafting problem.

**NEVER run two transports on the SAME number at once.** The CLI loop's candidate filter drops any inbound that has an outbound AFTER it (it reads "owner already handled"); a second transport (gateway adapter, standalone bridge, desktop-app stitch) that replies to the same number writes outbound rows that suppress the loop's inbounds — the loop looks healthy (`poll: cycle done` every 60s) while ignoring ALL live traffic, and the other transport may answer with the wrong persona. Symptom: loop log cycles clean but has zero `INBOUND` lines for hours. Fix: pick ONE owner per number; when killing a transport, remove its watchdog/monitor crons in the same operation.

## Verifying Meta Cloud API Credentials Before Wiring Them

Do not assume a found `WHATSAPP_ACCESS_TOKEN` + `PHONE_NUMBER_ID` pair belongs to the number you want. Verify against the Graph API (read-only, safe — no message is sent):

```bash
# Inventory every WA-related key in Doppler without printing values:
doppler secrets download -p api_keys -c dev --format json --no-file \
  | python3 -c "import json,sys; d=json.load(sys.stdin); [print(k, len(str(v))) for k,v in sorted(d.items()) if 'WHATSAPP' in k.upper() or 'META' in k.upper()]"

# Confirm which number a token+phone-id pair is bound to:
curl -s "https://graph.facebook.com/v25.0/<PHONE_NUMBER_ID>?access_token=<TOKEN>"
# → verified_name, display_phone_number, code_verification_status (EXPIRED = unusable)
```

Findings from 2026-08 (tantra studio wiring): Doppler `api_keys` **dev** held `WHATSAPP_NETLIFY_BOT_WHATSAPP_ACCESS_TOKEN` + `PHONE_NUMBER_ID` bound to `+1 305-680-6122 "ShahdagFix"` with `code_verification_status: EXPIRED` — a legacy Netlify bot, NOT the tantra number, and dev-only. The tantra number 954-275-9666 had NO Cloud API credentials; it is the Hermes gateway session on the mini. CLI note: `doppler secrets get` with `--format json` or `--only-names` silently returns empty on this CLI version; use `doppler secrets download ... --format json --no-file` for inventory.

## Group Mention Policy

Default group posture for Max-style agent numbers:

- `WHATSAPP_GROUP_POLICY=open` only if mention gating is also enabled.
- `WHATSAPP_REQUIRE_MENTION=true`.
- Mention patterns should include the actual nickname users will type, e.g. `@maxsagent`.
- DMs stay allowlisted where possible.

This lets Max add the agent to existing WhatsApp groups without the bot replying to every message.

## Pitfalls

- **SENDING AS THE OWNER FROM THE CLI STORE: `wacli send text` REPORTS A DIFFERENT JID THAN THE ONE YOU PASSED — VERIFY IN THE THREAD, NOT FROM THE RESPONSE.** The owner-corrective case (a lead was told something wrong and Max wants it fixed in his own voice) is a manual send against the same store the reply loop uses: `wacli send text --store ~/.wacli --to <jid> --message "<text>"` on the gateway host. wacli is not on the non-login PATH, and nested SSH+shell quoting breaks long message text, so drive it as `ssh mini 'PATH="/opt/homebrew/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin" python3 -' <<'PY'` with the send inside. The response reads `Sent to <number>@lid (id <MID>)` — the LID form of the chat, NOT the `@s.whatsapp.net` jid you passed; that is not a wrong-recipient signal, so do not re-send. Prove it landed by re-listing the chat (`wacli messages list --store ~/.wacli --chat <jid> --limit 10 --json`, PascalCase keys) and finding the new `FromMe: true` row with that MID and the expected body. **Read the whole thread BEFORE composing**: a corrective message sits on top of the bot's own wrong replies, so name them ("my assistant sent you … that was wrong") instead of restating the fact, and resolve the chat jid from `wacli chats list` first (lowercase `jid`/`name` keys — the two list commands do not share a key convention). No STATE edit is needed for a manual owner send: the loop's candidate filter drops any inbound that has an outbound after it, so the thread counts as owner-handled by itself.
- **`wacli messages list` returns messages NEWEST-FIRST — sort before slicing.** Any code doing `msgs[-8:]` on the raw result silently keeps the 8 OLDEST of the window, drops the previous reply + current message, and feeds the LLM reverse-chronology → "agent has no memory" symptom. Sort ascending by `Timestamp` first (the collector does; history builders must too). Verified 2026-08-16 on the tantra loop: "Hi. Did you listen to audio" got a fresh GREETING because the thread context missed the agent's own prior reply.
- **wacli `chats list` emits LOWERCASE keys (`jid`/`kind`/`name`) while `messages list` emits PascalCase (`MsgID`/`Text`/`FromMe`).** The two list commands do NOT share a key convention, so never write one parser shape for both. A `chats list` parser written to the `messages list` shape (`c.get('JID')`, `c.get('Kind')`) returns empty `jid` on every row, and `if not jid: continue` drops EVERY chat → `CHATS` comes out empty → the loop logs `no inbound chats` every 60s forever while real messages sit unprocessed. Fix: read both cases in the chats parser (`c.get('jid') or c.get('JID')`, same for `kind`). When a loop looks healthy but logs `no inbound chats` continuously, inspect the actual `chats list --json` key case BEFORE blaming dual-transport suppression — the two root causes produce the identical log.
- **Deployed host agent scripts drift far ahead of `git HEAD` — patch the deployed file IN PLACE, never scp the repo copy over it.** `~/.hermes/scripts/wa_pipeline.py` on the mini was ~891 lines ahead of `git HEAD` (uncommitted live logic: extra routing regexes, identity replies, `_msg_id` normalization). Measure first: `diff <(git show HEAD:scripts/x.py) <(ssh host 'cat ~/.hermes/scripts/x.py') | grep -c '^[<>]'`. If it differs, back up the deployed file, insert/append your change into the DEPLOYED copy, and verify import/behavior there; replacing it with the repo version silently reverts all that live logic. The deployed `wa-cli-loop.sh`, by contrast, can legitimately equal `HEAD` (the loop script is kept in sync) — check each file separately, don't assume one drift pattern.
- **WhatsApp rotates the minimum wacli client version — an outdated build hard-fails with `Client outdated (405)`, and while EXISTING linked sessions keep working, NEW links need the current release.** Check the tap formula for the latest and install the release binary directly (`brew` refuses the untrusted `openclaw/tap`; `brew install wacli` has hit an unrelated cask). A phone-side "Check your connection and try again" is not a wacli string — it means the link handshake did not complete (stale QR and/or an old client). See `references/wacli-cli-transport.md`.
- **A linked-device store with no sync supervisor lapses server-side (weeks idle) → `AUTHENTICATED false` + 0 `whatsmeow_device` rows.** Keep each number alive with a KeepAlive launchd `wacli --events sync --follow`. If the user asks "did you log me out?": a lapsed companion is NOT their primary — re-linking doesn't touch the phone — and the store's mtime + device-row count tell you whether it had already lapsed before your commands ran (diagnostic reads bump the mtime; that is not a logout).
- **`wa-cli-loop.sh --dry-run` consumes the backlog — it marks every candidate `sent` in STATE.** A dry-run/log-preview pass run before you want to enable real sends actually exhausts the candidates: the cron loop's dedup (`grep -qF "$chat\t$mid\t" "$STATE"`) then skips those mids, so they can never be sent for real afterward. If the end goal is live sends, do NOT dry-run the backlog first; if the goal is a preview, understand the candidates are consumed (restore/clear STATE or accept the loss).
- **The number's connection and its poll/reply loop are owned by DIFFERENT supervisors, and neither is Hermes.** launchd `com.tantra.whatsapp-sync` (KeepAlive) runs `tantra_whatsapp_sync_supervisor.sh`, which `exec`s `wacli --events sync --follow` — that is the persistent connection/sync owner (it holds the store lock, so any other `wacli doctor` shows `CONNECTED false / locked_by_other_process`). A separate crontab `* * * * *` line runs `wa-cli-loop.sh` for poll/classify/reply. Neither is Hermes-driven; the loop keeps the number replying even when the Hermes gateway stays down. When asked "does Hermes control it?", answer no (cron + launchd + deterministic scripts), and don't try to "restart Hermes" to fix a reply problem.
- **Before enabling a fixed detection path on a live reply agent, COUNT the backlog first.** A broken detection leaves an unanswered backlog in the lookback window; the fix makes the next cron cycle attempt to reply to ALL of them at once (real sends to real clients, some non-tantra threads). Enumerate candidates (chats list → inbound within `LOOKBACK_HOURS` with no outbound after it) and eyeball the intent mix before flipping it live; surface the blast size to the owner rather than silently firing a batch.
- **Voice notes in wacli: MediaType is the signal, not empty Text.** `wacli messages list --json` stores voice notes with `MediaType: "audio"` and a literal `'[Audio]'` placeholder in `Text` — keying off empty text misses them and the raw `'[Audio]'` string reaches the LLM. Download with `wacli media download --store <dir> --chat <jid> --id <msgid> --output <dir>`, transcribe via the local LLM gateway whisper endpoint (`https://llm.maxpetrusenko.com/v1/audio/transcriptions`, Bearer `LLM_GATEWAY_API_KEY`), then feed the transcript through the normal gate. Old WhatsApp media 403s on download (URLs expire) — expect that for stale rows, fresh notes work.
- **whisper.cpp decoders + multilingual: three gotchas.** (1) It picks the decoder by FILE EXTENSION — a wav-named temp file containing OggS bytes decodes nothing (0 frames, empty transcript). Sniff magic bytes and name the temp file accordingly. (2) This build cannot decode ogg/opus at all — normalize with ffmpeg to 16k mono wav before STT. (3) Without `-l auto` it silently defaults to `en` even on a multilingual model; with `-l auto` it prints `auto-detected language: xx (p = 0.99)` to STDERR. The gateway serves `whisper` (base.en) + `whisper-multi` (ggml-small.bin) and returns `{text, language, language_confidence}`. qwen3:8b on the local gateway does translation/classification but returns EMPTY `content` unless `"think": false` is passed (ollama qwen3 reasoning mode).
- **Bridge watchdog/monitor crons that outlive their transport recreate the disease.** When you kill a bridge/gateway lane to return a number to a CLI loop, remove the watchdog+monitor crons in the SAME operation or they'll resurrect the bridge within minutes (observed 2026-08-16: bridge restarted 4 min after kill, re-creating the dual-transport suppression that blinded the loop).
- **`hermes send` REQUIRES the gateway transport — owner escalations silently fail when the gateway is intentionally down.** The wacli loop's escalate() used `hermes send --to telegram:...` and every call failed (11/11 ESCALATE-FAIL, 08-11→08-16) while the gateway was stopped to honor the one-owner-per-number rule; stuck leads (draft-failed, no-intent, practitioner-intake) never reached Max. Fix (deployed in wa-cli-loop.sh, verified msg delivery 2026-08-16): call the Telegram Bot API directly — read `TELEGRAM_BOT_TOKEN` + `TELEGRAM_HOME_CHANNEL` from `~/.hermes/.env` and `curl -X POST https://api.telegram.org/bot${TOKEN}/sendMessage --data-urlencode chat_id=... --data-urlencode text=...`; confirm `"ok":true` in the response. Health-check with `getMe` (no side effects) before sending. Gateway-free, works alongside the wacli transport, no re-owning WhatsApp.
- **Multi-message bursts get one reply PER message — no batching.** The wacli loop answers each unhandled inbound individually; a client sending 3 messages in 20s gets 3 separate canned/LLM replies in a wall of text (observed 2026-08-16: "Sure" + "massage for 3 guests" + "What are the prices?" → 3 replies, the group-request detail lost in a generic tantra intro). Known limitation, not yet fixed — if it bites, batch N messages within ~60s into one conversation turn.
- Do not claim WhatsApp is paired just because bridge dependencies exist. Pairing is proven by credentials plus a connected bridge/gateway.
- Do not treat `creds.json` alone as proof of a valid session. Stale/logged-out Baileys sessions still have creds; verify bridge `/health` is connected and inspect bridge logs for `Logged out`.
- **Archive a logged-out session before re-pairing.** The bridge prints `❌ Logged out. Delete session and restart to re-authenticate.` — `mv ~/.hermes/whatsapp/session ~/.hermes/whatsapp/session-stale-<date>` and `mkdir` a fresh one, then pair. Restarting against logged-out creds loops forever (connection `close (408)` timeouts).
- **WhatsApp refusing the pairing at registration stage = number-class problem, not config.** Baileys logs `not logged in, attempting registration...` then `close (405) Connection Failure` in the noise handshake, and the phone shows "can't link new devices" — that is WhatsApp's server refusing a new linked device for that number. VoIP/VoIP-backed numbers (Tello etc.) commonly hit this: WhatsApp treats the pairing as fresh registration, which VoIP numbers cannot complete. QR expiry also causes "can't link", but 405-at-registration is the VoIP/account signal. Diagnose the number (real mobile SIM vs VoIP, linked-device limit) before burning cycles re-pairing.
- **405 can ALSO be stale Baileys, not the number — check the version pin FIRST.** A bridge whose `node_modules/@whiskeysockets/baileys/package.json` version is older than the `package.json` pin (observed: rc9 installed vs rc13 pinned) gets rejected by WhatsApp's noise handshake with the same `close (405) Connection Failure` + `not logged in, attempting registration...`. WhatsApp rotates the protocol; old Baileys 405s. Fix: `cd <bridge-dir> && npm install` to sync, verify `node -e "console.log(require('./node_modules/@whiskeysockets/baileys/package.json').version)"`, then re-pair. Do not archive/re-pair the session or blame the number until the version matches the pin.
- **If phone-number pairing (requestPairingCode) 405s, try QR before concluding the number is bad.** On 954-275-9666 (Tello), the phone-code path hit 405 at registration but QR pairing (`bridge.js --pair-only --pair-json`) succeeded after the Baileys bump. The reverse of the usual fallback guidance is also true.
- **`✓ whatsapp connected` in gateway.log does NOT prove a bridge is alive.** The adapter logs connected at spawn; the child can die right after and the gateway keeps believing it's up. When health checks go empty, verify independently: `curl -s localhost:3000/health`, `ps aux | grep "bridge.js --port 3000"`, `lsof -i :3000`. If the same bridge runs fine manually (test with `timeout 12 env WHATSAPP_MODE=bot WHATSAPP_ALLOWED_USERS="*" node bridge.js --port 3000 ...`) but dies under the gateway, it's an adapter-lifecycle problem — consider the wacli CLI transport (`references/wacli-cli-transport.md`) instead of debugging adapter supervision.
- **A native WhatsApp desktop app on the gateway host occupies the linked-device slot and conflicts with the bridge.** The phone's "can't link new devices" persisted until the macOS WhatsApp.app on the mini was quit/killed. Check `ps aux | grep WhatsApp.app` and kill it before pairing; keep it closed while the bridge runs (same number, two devices from one host = conflict).
- **Open-DM requires an explicit allow-all opt-in, not just `dm_policy: open`.** The gateway refuses to start with `Platform ... open policy without allow-all opt-in` unless `GATEWAY_ALLOW_ALL_USERS=true` (and/or `WHATSAPP_ALLOW_ALL_USERS=true`) is in `.env`. Add both when the requirement is "any number can text the agent".
- **Watchdog restarts must never kill a healthy bridge.** v1 watchdog that restarted when the tmux session name was missing killed a healthy bridge and created an orphan-gateway collision. v2 rule: only act when BOTH the bridge `/health` fails AND no `gateway run` process exists; restart with `hermes gateway run --accept-hooks --replace`; check `/health` again ~25s later. See `references/gateway-watchdog-and-baileys-drift-2026-08.md`.
- **Pairing helpers must run from the bridge dir, not /tmp.** Baileys is ESM-only: `require('@whiskeysockets/baileys')` throws `ERR_REQUIRE_ASYNC_MODULE`, and an ESM helper at /tmp throws `ERR_MODULE_NOT_FOUND` because ESM resolves node_modules relative to the script path, not cwd. Copy the helper into `scripts/whatsapp-bridge/` and run it there with `import { makeWASocket, ... } from '@whiskeysockets/baileys'`.
- **Open-DM policy requires edits in BOTH config.yaml and .env, and dedupe.** The adapter reads `platforms.whatsapp.extra.dm_policy` AND `WHATSAPP_DM_POLICY`; leaving one as `allowlist` blocks unknown senders. Set `dm_policy: open` in both and ensure a single `WHATSAPP_ENABLED=true` line — a stale duplicate `WHATSAPP_ENABLED=false` after a newer `true` silently wins in most parsers.
- **Never leave `WHATSAPP_ALLOWED_USERS` empty for an open bot — empty = reject ALL inbound, silently.** The Node bridge's `allowlist.js` (`matchesAllowedUser`) treats an empty/absent allowlist as the secure default: NO ONE allowed (observed 2026-08: "no replies" from every tester while bridge `/health` showed connected and `/messages` returned `[]`; the bridge logged `ignored: allowlist_mismatch` per message, which is easy to miss). This bites when you "clear the allowlist" to open DMs. The explicit open-bot value is the literal `*`: set `WHATSAPP_ALLOWED_USERS=*` in `.env` (and/or `WHATSAPP_ALLOW_ALL_USERS=true`). After editing, RESTART the gateway so the spawned bridge process picks up the new env — the running bridge keeps its old env until respawn. Verify with `ps eww -p <bridge-pid> | tr ' ' '\\n' | grep WHATSAPP_ALLOWED_USERS` (should show `=*`). Sanity script: `scripts/test-whatsapp-gateway.sh` on the gateway host checks health, allowlist env, gateway/tmux, creds freshness, and send.
- **A standalone bridge started WITHOUT env vars defaults to self-chat mode and silently drops ALL inbound.** `node bridge.js --port 3000 --session ...` with no `WHATSAPP_MODE` runs in `self-chat` mode: the startup log prints `Self-chat mode — only your own messages to yourself are processed.` and every inbound from another number is dropped before it ever reaches the poll loop (`{"event":"ignored","reason":"self_chat_mode_rejects_non_self"}`). This looks identical to "bridge is connected but agent never replies." ALWAYS start the standalone bridge (and any watchdog/restart script that spawns it) with the full env: `WHATSAPP_MODE=bot WHATSAPP_ALLOWED_USERS=* WHATSAPP_DM_POLICY=open node bridge.js ...`. Verify the startup log shows `mode: bot` + `Allowed users: *`, not the self-chat banner.
- **macOS cron CANNOT execute scripts under `~/Desktop` — TCC blocks it with "Operation not permitted".** The Desktop directory is `drwx------@` (TCC-protected); cron's sandboxed context cannot traverse it. A cron job that runs `/bin/bash ~/Desktop/Projects/.../script.sh` fails every tick with `Operation not permitted` while the SAME command works from an interactive shell — the loop silently never runs. Put cron-executed scripts in `~/.hermes/scripts/` (or any non-Desktop, non-TCC path) and rewire the crontab. Diagnostic: add a trivial `* * * * * /bin/date > ~/.hermes/logs/cron-test.log` to confirm cron itself works; if the test fires but the script errors, it's the path/TCC. (Observed 2026-08: wa-tantra-loop cron errored for ~1h from Desktop; after moving to ~/.hermes/scripts it fired every minute.)
- **`registered: False` in `creds.json` is a RED HERRING for a QR-paired LINKED device — do not archive/re-pair a session because of it.** For linked devices (WhatsApp → Linked Devices → Link a Device), `creds.registered` reflects the PRIMARY phone's registration state, not the linked session. Observed 2026-08: a session with `registered: False` delivered messages fine (user confirmed receipt); a misread of this field caused a working session to be archived and an unnecessary re-pair started. Verify liveness by actual delivery or bridge `/health` connected, not by the `registered` flag.
- **Contacts arrive as LID JIDs (`123456@lid`), not phone JIDs — check the bridge's `lid-mapping-*.json` files before concluding a send is lost.** Baileys addresses contacts by their privacy-scoped Linked ID in bot mode; inbound `chatId`/`senderId` will look like `122024466882596@lid`, and the session dir holds `lid-mapping-<phone>.json` (phone → LID) and `lid-mapping-<lid>_reverse.json` (LID → phone). A `/send` to the phone JID (`17865436688@s.whatsapp.net`) can return `success: true` at the bridge while delivery to the LID form is what actually lands. When debugging "sent but not received", resolve the contact's LID from the mapping files and test `/send` against the LID JID; also verify the bridge is in bot mode (self-chat drops inbound before you ever see a chatId).
- **Sends work but inbound never arrives → the bridge session may be a GHOST linked device; check the desktop app's ChatStorage to prove the account received.** Symptom: `/send` returns `success: true` (rides the websocket), user confirms receiving your test messages, but `/messages` queue stays `[]` and the bridge logs zero `upsert` events no matter how many times the user texts. This happens when the account's ACTIVE primary/linked device is the native WhatsApp desktop app (or the phone) and the bridge session is a half-paired/duplicate linked device that WhatsApp won't push inbound to. Verified diagnostic: query the desktop app's message store on the gateway host — if the user's inbound appears there, the ACCOUNT receives fine and the BRIDGE session is the problem, not the number:
  ```bash
  sqlite3 "$HOME/Library/Group Containers/group.net.whatsapp.WhatsApp.shared/ChatStorage.sqlite" \
    "SELECT * FROM ZWAMESSAGE ORDER BY ZMESSAGEDATE DESC LIMIT 5;"
  ```
  (macOS WhatsApp.app stores inbound in ChatStorage.sqlite; ZWAMESSAGE rows show text + chat JID.) If the inbound is there but the bridge never queues it, archive the ghost session (`mv session session-ghost-<ts>`), start a fresh `--pair-only` QR pair while the desktop app stays running as the primary, and verify INBOUND (not just `/health` connected) before trusting the bridge. If fresh QR pairs ALSO fail to complete (QR rotates, no scan event, no creds written) or the phone still says "can't link new devices", stop re-pairing — use the **desktop-app stitch transport** instead: poll ChatStorage for inbound + send outbound via the bridge (`references/desktop-app-stitch-transport.md`). The desktop app receives into ChatStorage even when EXPIRED/update-blocked. Do not mistake `registered: False` for this — see the red-herring pitfall; liveness = actual delivery/inbound, not flags.
- **Reply latency is the adapter's text debounce, not polling.** Default `text_batch_delay_seconds: 5.0` (split 10s) delays dispatch to the agent; the bridge poll is already 1s. For near-immediate replies set `gateway.platforms.whatsapp.extra.text_batch_delay_seconds: 0.5` + `text_batch_split_delay_seconds: 1.0`, then restart the gateway. Remaining latency is just the LLM call.
- **Hard policy rules (geo blocks, language hard-stops, private-number refusal) must be enforced in a deterministic pre-gate, NOT the system prompt.** The LLM drifts on policy even with explicit skill instructions — observed 2026-08: replied in Balinese to a Balinese message (hard-stop violation), replied in Indonesian to a blocked +62 sender, and offered bookings to +62 expats, probabilistically across eval runs. Build a small gate module (`gateInbound({phone,name,text})` → silence/send/allow) and call it in `bridge.js` right before `messageQueue.push(event)`, opt-in via env flag. Use the LLM for voice/flow; use code for policy. See `references/tantra-wa-auto-reply-lane.md` for the full gate implementation + the eval-harness calibration lessons (judge flakiness, multi-run best-pass, sender-context pass-through, silence-lane internal-log exemption).
- **Do not substitute simulated inbounds for a real end-to-end test when the user asks to verify the live agent.** Max is explicit: "don't simulate." A scripted gate→draft→send exercise (synthetic message through the loop pipeline, or injecting into the bridge) proves the pipeline code, NOT that the number actually receives/responds. When the task is "verify it works," drive the REAL inbound path (have the user text the number, or use the desktop-app ChatStorage to watch a genuine inbound arrive), then confirm physical delivery — bridge `/send` returning `success: true` is local resolution, not delivery. The only real delivery proofs: the user's phone receipt, or the desktop app's ChatStorage showing the outbound row (from-me) in the account history.
- **Before declaring a reply-verification blocked on a phone, sweep the WHOLE fleet for a second authenticated WhatsApp identity you could send from.** Ask "verify the agent actually replies live" needs a REAL inbound from an INDEPENDENT sender — no simulated message and no self-message. To rule out closing it autonomously, read `~/.ssh/config` for every reachable host, probe each for a wacli binary + store, and `wacli doctor --store <dir>` for `AUTHENTICATED`; also `find` for any `session.db`/`wacli.db` store (other users, containers, non-default paths) and doctor each. On this fleet ONLY the mini's business store is authenticated; the main Mac's `.wacli` and `.wacli-tantra` (and the mini's `.wacli-tantra*`) are all `AUTHENTICATED false`. Once the only live identity is the target number itself, the task is genuinely blocked on a handset. wacli has **no `pair` command** and `auth` works only by QR scan from a real phone (no dev/test-recipient mode), so you cannot mint a second identity without a device. And `wacli send text` refuses the linked/business account (`send text to the linked account itself is not supported... can acknowledge self-messages without delivering them`) — even if a flag forced it, a self-message is not a real client inbound and cannot prove the reply loop. See `references/health-monitor-self-healing.md` for the fleet-sweep recipe and the two close-out paths.\n- **Verification honesty: bridge-level success is never enough to claim the agent "works."** Log lines like `LLM-REPLY: sent` or `success: true` from `/send` only mean the bridge accepted the message. The user will (correctly) ask "how do you verify that?" — be ready to state the actual proof (user's phone, desktop ChatStorage from-me rows, a real inbound that produced a real reply) and say plainly when you have NOT verified physical delivery yet. See `references/health-monitor-self-healing.md` for the loop-log-touch liveness gotcha and the end-to-end verification pattern without a second phone.\n- Do not convert a blocked approval into a workaround race. If a command is denied by the approval guard, stop and get scope/approval, then proceed plainly.
- Do not paste secrets from `.env`. Redact access tokens and API keys.
- **Patching shell scripts that contain `Authorization: Bearer $KEY` lines: NEVER copy the redacted `***` from read_file/search tool output into patch old_string/new_string.** The display redactor masks secret-looking tokens, but the FILE contains `$KEY` — a fuzzy patch can match anyway and silently replace the real `$KEY` with a literal `Bearer ***`, breaking every API call (observed 2026-08-17: the loop's DeepSeek draft curl lost its key this exact way; the patch diff was the first tell). After any patch near a secret line, verify with counts, not eyeballs: `grep -c '\*\*\*' file` must be 0 and `grep -c '\$key' file` ≥ 1 — grep/terminal output may ALSO mask, so counting patterns is safer than reading them. The patch tool's own diff output shows the true old line.
- **LLM draft acceptance needs a truncation guard, not just a min length.** DeepSeek returned "Great, you're in U" (18 chars, mid-word, no punctuation) which passed the loop's old ≥15-char guard and went out to a client (2026-08-17). Accept drafts that are ≥40 chars OR short-but-complete (end with `.?!…`); and make the POST-retry check use the SAME criterion — a stale shorter check after retries exhausts still sends the truncated reply (the fallback should be the polite ACK).
- **Bulk first-contact messaging is what gets a number killed — the COMPOSITION of the sends, not the daily total.** Measure before resuming any cold lane: a day of 155 outbound messages passed untouched, while runs whose "new chat" lane was ~95% unnamed group-member scrapes (`<Group> member 1234` — people who never shared their number, greeted by no name) ended in a session kill two hours in. Cold share and unnamed share, not the volume cap, are the risk; ~8 sends/hour of first-contact strangers plus a history where half the cold contacts never replied is the same signal seen from the other side. See `references/wa-loop-live-audit.md`.
- **`401: logged out from another device` is a session kill, not a ban verdict — and the recovery differs.** WhatsApp sends the identical reason for a server-side restriction and for a re-link on another device, and a linked device never receives a distinct "banned" reason, so neither the daemon log nor the store can answer it. Read it off the phone first: Linked Devices list, an in-app restriction banner, and whether the phone itself can still send. Phone fine → only the linked session died (re-pair is safe); phone also blocked → account-level, where re-pairing fails and repeat attempts can extend the restriction. Do not clear the sender's STOP file or re-pair before that check, and record the STOP timestamp first — it is the kill evidence. See `references/wa-loop-live-audit.md`.
- Do not send WhatsApp messages as a connectivity test unless the user approved the exact recipient/text or the task is explicitly a test send.
- QR codes expire. If the user waits too long, regenerate from the same tmux/helper pattern; if QR keeps failing remotely, switch to phone-number pairing.
- `wacli` local history and the Hermes WhatsApp gateway may be different accounts/sessions. Keep local read tooling separate from the agent-number gateway session.
- Avoid brittle nested SSH/tmux quoting for multi-step gateway flows. Write helper scripts, set full PATH inside them, copy them to the gateway host, and run the script. For a remote python check, don't fight quotes at all — pipe the code via stdin heredoc, which has NO nested-quote problem: `ssh host 'python3 - <<PY\nimport sys\n...\nPY'`. (`python3 -c "..."` inside an outer `ssh '...'` breaks the moment the inner code contains a single quote — observed 2026-08-16: the sanity check silently became `print(gate silence:, ...)` and Python died with SyntaxError while the deployment itself succeeded, so a "verify after deploy" step can false-fail or — worse — get skipped after a misleading error.)
- Remote SSH/tmux scripts should set a deterministic PATH or use the absolute Node binary; post-pairing failures from a missing `node` usually mean only the automation environment failed, not the WhatsApp session.
- If the safety/approval guard blocks stopping bridge/gateway processes, stop and ask for approval; do not route around it with an alternate command.
- `wacli` local history and the Hermes WhatsApp gateway may be different accounts/sessions. Keep local read tooling separate from the agent-number gateway session.

## Verification Checklist

- [ ] Correct host/gateway owner verified.
- [ ] Existing credentials checked before pairing.
- [ ] Bot/self-chat mode selected deliberately.
- [ ] DM and group policies/mention patterns verified.
- [ ] QR pairing run in a durable terminal (`tmux` or equivalent).
- [ ] `creds.json` or equivalent credentials verified after scan.
- [ ] Gateway restarted/reloaded only after pairing and with hot-session caution.
- [ ] Adapter health/logs checked.
- [ ] User receives exact group invocation instructions.

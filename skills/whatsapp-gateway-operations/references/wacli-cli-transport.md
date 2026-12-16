# Stable CLI transport: wacli poll loop (2026-08) — FINAL WINNER

## UPDATE (2026-08-07 late): the pure wacli CLI loop ended up being the WINNING transport

Earlier sections below describe wacli as a dead-end and the standalone bridge as
the answer. That flipped at the END of the same day: once a fresh QR scan
actually completed (long window, see below), wacli on the mini became the
primary agent loop and **sent real, delivered messages**:

- `wacli chats list --store ~/.wacli` showed the tantra DM (`19542759666@s.whatsapp.net`)
  AND the 6688 LID chat (`122024466882596@lid`) with fresh timestamps from that day.
- `wacli messages list --store ~/.wacli --chat "122024466882596@lid" --limit 40 --json`
  returned ALL of Max's inbound "Hi" messages (the agent's replies show `FromMe: true`).
- `wacli send text --store ~/.wacli --to "122024466882596@lid" --message "..."` returned
  `Sent to 122024466882596@lid (id 3EB07DB1F63626154B724B)` — a REAL sent message ID.
- The full loop (`wa-cli-loop.sh`) ran end-to-end: sync → messages list → gate →
  DeepSeek draft → `wacli send text`, and logged multiple `Sent to ... (id ...)` lines.

So the durable lesson is NOT "wacli is broken." It is: **wacli QR auth CAN succeed
and gives a fully-CLI read+send transport with zero bridge/gateway dependency —
but only when the scan completes.** The earlier failures were:
(1) the mini's `~/.wacli` was MAX'S PERSONAL 6688 session, stale and invalidated
    server-side (the EOF on `sync`), and
(2) QR scans kept timing out before they registered (`--idle-exit 90s` was too
    short; the 6688 store was locked; a fresh `~/.wacli-tantra` store had a stale
    `store is locked ... pid=<dead-pid>` error until archived and recreated).
The GOAWAY/whatsmeow-version theory was never the actual blocker — the same
binary sent real messages after a completed scan.

## Why the pure-CLI loop is the right shape

Max's direction (2026-08-07): use a CLI transport — Hermes fetches conversations
and replies via CLI calls, no gateway adapter supervising a child process and no
desktop-app ChatStorage reads (the running WhatsApp.app locks ChatStorage so hard
that sqlite3/cp/ditto/immutable=1 all hang; see `desktop-app-stitch-transport.md`
for that dead-end). The pure wacli loop is the cleanest instance of that shape.

Final architecture (mini, `maxiclaw`), verified working:
- wacli binary copied from pro (`scp /opt/homebrew/bin/wacli maxiclaw:/opt/homebrew/bin/wacli`)
- store `~/.wacli` (the one that ended up linked to the right conversation after the fresh scan)
- cron `* * * * *` → `wa-cli-loop.sh`:
  1. `timeout 45 wacli sync --store ~/.wacli` (pull fresh; short window, exits on idle)
  2. `wacli messages list --chat "122024466882596@lid" --limit 40 --json` → parse
  3. per-message deterministic policy gate → DeepSeek draft (tantra-reply persona, curl)
  4. `wacli send text --to "$CHAT" --message "$reply"`
  - idempotent via `~/.hermes/evals/tantra-whatsapp/cli-seen.txt`
- Scripts under `~/.hermes/scripts/` for cron (macOS TCC blocks `~/Desktop`).
- Old bridge-loop and ChatStorage-stitch crons were REMOVED; bridge watchdog/monitor
  crons kept as fallback.

## wacli JSON shape (PascalCase — parser gotcha)

`wacli messages list --json` returns `{"success":true,"data":{"fts":false,"messages":[...]}}`
with **PascalCase keys**: `ChatJID`, `ChatName`, `MsgID`, `SenderJID`, `Timestamp`
(RFC3339 like `2026-08-08T02:51:24Z`), `FromMe` (bool), `Text`, `DisplayText`,
`MediaType`, `Snippet`. A parser written for lowercase keys (`id`, `text`,
`from`) silently returns NOTHING → loop logs "no new inbound" while messages sit
unread. Filter inbound with `FromMe == false` (agent's own sends have
`SenderJID: ""` too, so check FromMe, not just sender). Sort by `Timestamp`
before dedupe.

## wacli auth that actually works (window + lock handling)

- Use a LONG idle window: `wacli auth --store ~/.wacli --idle-exit 300s`. The 90s
  window timed out before the user scanned; 300s landed. QR rotates every ~60s —
  render the QR promptly and tell the user it's valid for the full window.
- If `wacli auth` fails with `store is locked (another wacli is running?): resource
  temporarily unavailable (pid=N)` and pid N is dead: `pkill -f wacli`; the LOCK
  may not appear in `ls` (held in sqlite metadata). If it persists, ARCHIVE the
  store (`mv ~/.wacli-tantra ~/.wacli-tantra-stale-<ts>`) and create a fresh one —
  a fresh store dir is the reliable unlock.
- `wacli auth --json` still prints terminal-art QR; render with
  `scripts/render-block-qr.py`.
- After scan, verify with `wacli doctor --store` (AUTHENTICATED true) AND
  `wacli chats list --store` showing the expected conversation with FRESH
  timestamps — then `wacli send text` a test to confirm real delivery.

## wacli facts (verified 2026-08 on pro + mini; keep for reference even though the live line uses the bridge poll loop)

- Binary: `/opt/homebrew/bin/wacli` (pro only; NOT on mini). Built from
  `github.com/steipete/wacli` v0.6.0 on whatsmeow — the whatsmeow version is the
  source of the GOAWAY/websocket auth failures seen on the Tello number.
- Store: `--store <dir>` global flag, default `$WACLI_STORE_DIR` or `~/.wacli`.
  A dedicated store (`~/.wacli-tantra`) keeps an agent number isolated from any
  personal/other store. Created with `mkdir -p` before auth.
- Auth: `wacli auth` is **QR-only** — there is NO session-import flag, so an
  existing WhatsApp desktop session (e.g. the mini's Group Containers
  ChatStorage.sqlite + Axolotl.sqlite) cannot be reused by wacli. Auth needs a
  fresh QR scan from the phone → Linked Devices. `wacli auth --json` still
  prints terminal-art QR (see `scripts/render-block-qr.py` to turn it into a
  PNG for display).
- Read: `wacli chats list`, `wacli messages list --chat <jid>`, `wacli messages
  search`, `wacli contacts search` (read-only — safe by default).
- Write: `wacli send text` / `wacli send file` (outbound, user-visible — needs
  explicit scope).
- Gotcha: `wacli auth list` is NOT a listing command — it STARTS an auth flow
  and prints a QR. `wacli auth status` is the real status check. If auth is
  already running, the store is locked (`store is locked ... pid=...`) — kill
  the stray auth first.
- `wacli doctor` shows store path, LOCKED, AUTHENTICATED, CONNECTED, FTS5.
  Unauthenticated but with a stale `session.db` from weeks ago is the typical
  "looks configured but is not" state — check `AUTHENTICATED`, not file presence.
- **`AUTHENTICATED: true` does NOT mean the session is usable — verify with `wacli sync`, not `doctor`.** Observed 2026-08 on the mini: `wacli doctor --store ~/.wacli` reported `AUTHENTICATED  true` (local keys present) but `wacli sync` immediately failed with `[Client/Socket ERROR] Error reading from websocket: ... failed to read frame header: EOF` and `Messages stored: 0`. The stored device had been invalidated server-side (the phone's linked-device list changed since the session was created). AUTHENTICATED only reflects local creds; the server still rejects the connection. If `sync` EOFs, re-auth via QR — don't trust `doctor`.
- **Never assume which number a found wacli store belongs to — inspect `session.db` first.** The mini's `~/.wacli` (created 2026-06) turned out to be MAX'S PERSONAL 6688 session, not the tantra line: `sqlite3 ~/.wacli/session.db "SELECT jid, lid FROM whatsmeow_device"` → `17865436688:17@s.whatsapp.net` / `122024466882596:17@lid`. The `wacli.db` chats even showed the 6688 thread saved as "Luv". Before assuming a stale store is the agent number, check `whatsmeow_device` (jid/lid) AND cross-check a known chat (`wacli chats list --query <agent-number>`). A store from the wrong account explains "the CLI can read messages" being misleading — it reads the wrong side of the conversation.
- **`wacli auth` duration flags need units.** `--idle-exit 12` fails with `invalid argument "12" for "--idle-exit" flag: time: missing unit in duration "12"`. Use `--idle-exit 15s` (or `25s`). QR output is terminal-art regardless of `--json`; render via `scripts/render-block-qr.py`.
- **Installing wacli on a second Mac: copy the binary, don't `brew install`.** On the mini, `brew install wacli` resolved to an unrelated cask (`wizcli`) — the formula name has drifted. The pro had a working `/opt/homebrew/bin/wacli` (v0.6.0); `scp /opt/homebrew/bin/wacli maxiclaw:/opt/homebrew/bin/wacli` gave a working binary on the mini (same Apple Silicon arch).

## The runtime store-lock race: sync vs send (final 2026-08 fix)

The poll loop's `wacli sync` holds the store lock while it connects/syncs.
`wacli send text` on the SAME store fails with `store is locked (another wacli
is running?): resource temporarily unavailable (pid=N)` if a sync is still
finishing — or if a `timeout`-killed sync left a STALE lock from a dead pid.

Observed end-state (2026-08): loop logged `SEND-FAIL ... (wacli send failed)`
even after a successful DeepSeek draft; manual `wacli send` right after showed
`store is locked ... pid=<dead-pid>`. The loop's `timeout 45 wacli sync` was the
culprit — killing sync mid-flight leaves the stale lock.

Fix pattern that made delivery stick:
- **Remove the timeout on `wacli sync`** in the loop (it exits on idle after
  connecting; a killed sync poisons the store lock for the next send).
- **Retry the send up to 3x**, and on lock failure clear the stale lock:
  `pkill -f "wacli sync"`, `sleep 2`, `rm -f "$STORE/LOCK"`, then retry.
- **Mark a message seen FIRST (before drafting), NOT only after a successful send — and guard the whole loop with a process lock.** The earlier advice
  "mark seen only after a successful send" caused the duplicate-reply bug:
  overlapping cron runs (the loop's sync phase can outlast the 60s cron tick)
  both read the same un-marked message, each drafted a DIFFERENT reply, and the
  user got the same message answered 3–5x with inconsistent drafts (observed:
  "11am tomorrow looking for female" → 116-char reply, 91-char reply, then a
  broken 10-char "Hi! Thanks"). The durable fix is TWO parts:
  1. **One loop instance at a time** — macOS has no `flock` binary, so use a
     mkdir-based lock: `mkdir "$LOCKDIR" 2>/dev/null || exit 0` (with a stale
     lock clear if `find "$LOCKDIR" -mmin +10` matches a crashed run, and
     `trap 'rmdir "$LOCKDIR"' EXIT`).
  2. **Mark seen immediately** when processing starts (`echo "$mid" >> "$STATE"`)
     so any overlapping run skips it. Transient draft/send failures are covered
     by the 3x retries INSIDE the same run; a message that fails all retries is
     logged for the daily escalation digest rather than re-processed next tick
     (which is what caused the duplicates).
- **Retry DeepSeek drafts 3x with ~3s backoff** before giving up — the API
  has transient empty responses; a single-shot draft fails occasionally.
- **Prefer scripted dialog replies over free-form LLM drafting for common intents.** Free-form DeepSeek drafts on a reply loop produced wildly inconsistent
  quality (699-char good replies down to 10-char broken ones) and felt
  "cut off and broken" to the user. The final loop matches inbound against a
  curated intent list (greet / tantra / book / nervous / boundary / price /
  location / practitioner / off-topic) and sends the exact reviewed script
  verbatim; DeepSeek is the fallback ONLY for messages no intent matches.
  Scripts live in `tantraStudio/docs/tantra-wa-dialogs.md` — the user reviews
  and edits these before they go live. Test the matcher with a table of sample
  inputs before deploying (e.g. "hi"→GREET, "happy ending?"→BOUNDARY, "write
  me python code"→OFFTOPIC, Balinese text→falls through to the policy gate).
  Mark a scripted reply as seen immediately after send (scripts are static, so
  no retry needed).

## Stable poll-loop shape (fetch → gate → reply via CLI)

No bridge, no gateway dependency:

1. `wacli chats list --json` (or `messages list` on known JIDs) → find new
   inbound since last poll (track last-seen timestamp/message id).
2. Run the deterministic policy gate on `{phone, name, text}` (geo/language
   hard rules — see `references/tantra-wa-auto-reply-lane.md`); silence/send
   decisions bypass the LLM entirely.
3. For `allow`: generate the reply via the agent skill (e.g. tantra-reply,
   deepseek-v4-flash) using the gateway's persona + sender context.
4. `wacli send text --chat <jid> --message "<reply>"`.
5. Run as a cron / Hermes cron loop with a short interval (1-2 min); no
   long-lived process to supervise.

The eval harness and policy gate from the bridge path stay valid — only the
transport changes. The poll loop is what makes wacli "stable": a crashed poll
just runs again next tick.

## 2026-08-17 hardening: truncation, escalations, agent route, archiving

### Timestamp correlation: wacli DB is UTC, loop logs are LOCAL

Auditing "did the loop actually send this?" by grepping `wa-cli-loop.log` fails
if you use the wacli DB timestamps: the `messages.ts` column is epoch UTC, the
loop's `log()` lines use local time (mini = America/New_York, UTC-4 in Aug).
A transcript showing 12:53 UTC aligns with loop-log lines at 08:53 local. I
spent a cycle convinced a ghost transport was replying because the loop log
showed nothing at the UTC time. Convert before correlating — always.

### Full-message guarantees for model replies (truncation-proofing trio)

DeepSeek produced both empty drafts (transient, 3x retry already covers) and a
MID-WORD truncation: `"Great, you're in U"` (18 chars, no punctuation) passed
the old `>=15` length guard and went out to a client (2026-08-17). Three-layer
fix in `wa-cli-loop.sh`:
1. **No `max_tokens`** — removed entirely; tantra replies are short, the model
   gets its full output budget, so a token cap can never cut a reply.
2. **`finish_reason` parsed** — `length` is the definitive "cut at cap" signal;
   force `GOOD=0` and retry regardless of length/punctuation.
3. **GOOD guard**: accept only `>=15 chars` AND (`>=40 chars` OR ends with
   `.?!…`). Legit short replies ("Ubud?") pass; dangling truncations retry. If
   all 3 attempts fail → polite ACK, never a cut message. Also: after the
   retry loop, gate the ACK decision on the same GOOD flag (the old
   `[ -z "$reply" ] || [ ${#reply} -lt 15 ]` would still send a 18-char cut).

### FIND-vs-JOIN practitioner misroute (LLM drift under active-thread override)

`"No, I'm looking for a male practitioner in the MD, DC, VA area"` got the
JOIN-the-network welcome TWICE — the loop's active-thread override routes all
scripted replies to the LLM in threads the agent replied to within 12h, and the
LLM over-applied the join pitch to a client SEARCHING for a practitioner.
Fix (deterministic, in `wa_pipeline.py`):
- `FIND_PRACTITIONER_WORDS` lane checked BEFORE `PRACTITIONER_WORDS` (looking
  for / find / near me / searching → referral "let me know city + preferences,
  I'll find someone" reply).
- `POLICY_REPLIES` frozenset (BOUNDARY, NUMBER_REFUSAL, ESCALATION_*, FIND,
  EXPAT, BALI_REDIRECT) exempts deterministic policy answers from the
  active-thread → LLM override — the LLM drifts on them, code must win.

### Escalations: `hermes send` needs the gateway; use the Bot API directly

The loop's escalate() used `/usr/local/bin/hermes send --to telegram:...` and
EVERY attempt failed (11/11 ESCALATE-FAIL from 08-11) because the Hermes
gateway is intentionally NOT loaded on the mini (starting it would re-own the
WhatsApp number and fight the wacli loop) — and `hermes send` needs the
gateway. Fix: direct Telegram Bot API, no gateway:
```bash
TKEY=$(grep '^TELEGRAM_BOT_TOKEN=' ~/.hermes/.env | cut -d= -f2- | tr -d '"')
TCHAT=$(grep '^TELEGRAM_HOME_CHANNEL=' ~/.hermes/.env | cut -d= -f2- | tr -d '"')
RESP=$(curl -s -m 15 -X POST "https://api.telegram.org/bot${TKEY}/sendMessage" \
  --data-urlencode "chat_id=${TCHAT}" --data-urlencode "text=${body}")
# success when "$RESP" contains '"ok":true'
```
Verified live 2026-08-17 (msg_id delivered). Bot = `agent_paperclip_bot`,
chat = Max's DM 183258200.

### Agent-route hybrid (one-shot Hermes for research-y asks)

`wa_pipeline.agent_route(text)` (narrow regex: search/look up/research/compare/
recommend/specializ/difference between/best option/which one/anyone who/find
someone who/help me decide/what do you recommend/how does it work/is it safe/
trauma/evidence/studies/science behind) routes a message to a full agent run:
1. Send hold line first ("Let me look into that for you — give me a minute 🙏").
2. `AGENT_REPLY=$(/opt/homebrew/bin/timeout 100 /usr/local/bin/hermes -z "$PROMPT" --cli 2>/dev/null | tail -1)`
   — `-z` is the one-shot prompt flag (NOT `-p`); `--cli` makes the FINAL LINE
   of stdout the reply text; a trivial run took ~56s wall on the mini.
3. Prompt carries the persona facts + last 20 msgs of thread; instruct "produce
   ONLY the reply text, never invent practitioners/prices".
4. If reply <15 chars or timeout → fall back to the raw API draft below. The
   agent has full tools on the mini — keep the prompt pinned and the reply
   guarded; consider `--safe-mode` if stricter.

### Archiving after booking + rating (short tantra lifecycle)

`archived-chats.txt` (one JID per line) is loaded into the chat-enumeration
skip set, so archived chats are never processed again. A chat is archived when
the session-complete regex fires (client says they had the session / it was
amazing / thank you so much / booking was great / felt so good). Trade-off:
post-archive follow-ups ("can I book another?") are ignored — that is the
intended lifecycle per Max, but be careful extending the regex (don't archive
on "thank you for the info" pre-booking).

### Context window

LLM draft history = last 20 messages (fetch limit 30), each truncated to 600
chars (was 8×200). Audio rows still surface as "[Audio]" until the STT lane
stores transcripts.

### Known-unfixed: multi-message bursts

3 inbounds in ~20s ("Sure" / "I want massage for 3 guests" / "What are the
prices?") get 3 individual canned replies — a wall of uncoordinated text and a
generic reply that misses the group-pricing intent. Flagged for a batching rule
(one turn per N messages in 60s); NOT implemented as of 2026-08-17.

## Diagnosing "gateway says connected but bridge is dead"

- `gateway.log` `✓ whatsapp connected` means the adapter THOUGHT it connected;
  it does not prove a bridge is still alive.
- Check independently: `curl -s localhost:3000/health`, `ps aux | grep bridge.js
  --port 3000`, `lsof -i :3000`.
- A bridge that works manually (`timeout 12 env WHATSAPP_MODE=bot WHATSAPP_ALLOWED_USERS="*" node bridge.js --port 3000 ...`) but dies under the gateway = adapter lifecycle issue, not a config/number problem. Consider wacli CLI transport instead of debugging adapter supervision.

## Client version & linked-device lifecycle (keep wacli current)

WhatsApp rotates its minimum client version. A wacli release that authenticated
and sent fine months earlier can start HARD-FAILING on connect with
`Client outdated (405) ... client version: 2.3000.x` — a server-side rejection,
not a config error. Observed: v0.6.0 got the hard 405; a newer build connected and emitted QRs, while a NEW link from it still failed to complete. Installing the current release is the corrective path — verify the link actually completes before calling it fixed.

- **Existing linked sessions persist on an older client; NEW links do not.** The
  mini's business session kept sending on an old build while a fresh link from
  the same build would not complete. If a link fails but an existing session
  works, suspect the client version, not the number.
- **Run the current release for any link/pair.** Read the latest from the tap
  formula (`grep -E 'version|url' /opt/homebrew/Library/Taps/openclaw/homebrew-tap/Formula/wacli.rb`),
  then install the release binary directly — `brew` refuses the untrusted
  `openclaw/tap`, and `brew install wacli` has resolved to an unrelated cask
  before. Download:
  `https://github.com/openclaw/wacli/releases/download/v<ver>/wacli_<ver>_darwin_arm64.tar.gz`,
  extract, place at `/opt/homebrew/Cellar/wacli/<ver>/bin/wacli`, point
  `/opt/homebrew/bin/wacli` at it, verify `wacli --version`.
- A pairing the phone rejects with **"Check your connection and try again"** is
  WhatsApp's PHONE-side message, not a wacli string; it means the link handshake
  did not complete — a stale QR, or a client the server will not pair. Re-run
  with the current client and scan the live QR promptly (a rendered PNG goes
  stale: the ref rotates every ~30-60s, so re-render the latest block in a loop
  or have the user scan the live terminal).

## A linked-device store with no sync supervisor lapses and gets logged out

A companion (linked-device) store stays valid only while something keeps it
syncing. Left to sit with no `wacli --events sync --follow` supervisor, it gets
unlinked server-side after weeks idle and then reads `AUTHENTICATED false` with
**zero rows in `whatsmeow_device`**. Diagnose:
`sqlite3 <store>/session.db "select count(*) from whatsmeow_device"` (0 = logged
out) plus the store's own mtime (when it last synced). Keep each number alive
with a KeepAlive launchd job running `wacli --events sync --follow --store <dir>`
(mirror the mini's `com.tantra.whatsapp-sync`).

Two cautions:
- **A lapsed companion store is not the user's primary account — but the user
  may not know that.** A linked-device logout/re-link does NOT touch the phone or
  other devices; say so plainly when asked "did you log me out?". Establish from
  the store (mtime + 0 device rows) that it had already lapsed BEFORE your
  commands ran — diagnostic reads can bump the store mtime, so do not read that
  as evidence you caused the logout.
- **Treat a personal-number store as sensitive.** `wacli auth` opens a live QR
  pairing session and writes the store; run it only when the intent is to link
  that number. On Max's fleet the pro's `~/.wacli` is his personal 6688 store —
  do not run auth/link flows against it without explicit direction.




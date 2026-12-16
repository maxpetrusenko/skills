# Health API + monitor + Hermes self-healing escalation (2026-08, tantra WA line)

The user asked for exactly this triad on the WhatsApp transport:
"add health api, and poll it + monitor to restart gateway if fails + hermes call to
fix if issue found." It generalizes to any always-on agent transport (bridge,
gateway, poll loop) that must self-recover without a human.

## Components (all on the mini / gateway host, scripts in manager/scripts)

1. **Health API** — `wa-health-api.sh`: emits JSON with an aggregate status:
   - `status`: `healthy` | `degraded` | `down`
     - healthy = bridge `/health` connected AND loop last-activity ≤ 180s
     - degraded = bridge connected but loop stale / queue backed up
     - down = bridge not connected
   - bridge: connected, uptime_s, queue_length (from bridge `/health`)
   - loop: last_activity_s (mtime of the loop log), seen_messages (count in
     seen-ids file)
   - issues_pending (count in issues.json)
   Deterministic shell + python; no web server needed — cron polls the script.

2. **Monitor** — `wa-monitor.sh` (cron `*/2 * * * *`): reads health JSON, keeps a
   state file of consecutive failures + last-fix timestamp.
   - healthy → reset failure counter, no-op
   - failures ≤ 2 → restart the bridge via the watchdog script
   - failures > 2 AND > 30 min since last fix → escalate: run
     `timeout 600 hermes -z "<diagnostic prompt>"` — a Hermes one-shot that gets
     the health JSON + failure count and is told to diagnose (bridge process,
     tmux session, creds, logs), fix, verify `/health`, and report.
   - rate-limits the Hermes escalation (30 min) so a broken transport doesn't
     spawn infinite agent sessions.

3. **Watchdog** — `wa-bridge-watchdog.sh` (cron `*/5 * * * *`): restarts the
   STANDALONE bridge in tmux if `/health` fails; auto-runs evals after recovery.
   The monitor calls this for the first failures; the watchdog also runs
   independently as a slower safety net.

4. **Poll loop** — `wa-tantra-loop.sh` (cron `* * * * *`): fetch `/messages`,
   gate, draft, send (see `wacli-cli-transport.md` for the loop shape).

## Gotcha: health needs the loop to touch its log even when idle

If the poll loop exits silently when the queue is empty, the loop log mtime
stays stale and the health API reports `last_activity_s: -1` → falsely
`degraded`/`down`. Fix: the loop logs `poll: idle` (or `poll: N msg(s)`) on
EVERY run, so the health API can distinguish "loop is running, nothing to do"
from "loop hasn't run". Always make the health signal reflect liveness, not
work completed.

## Verification pattern (end-to-end without a second phone)

The user wanted a real "send from personal CLI on pro → mini's Hermes" test.
The honest result: the pro wacli is NOT authenticated (QR-only, needs a scan),
and the pro WhatsApp desktop app was blocked by an expired-version dialog
("This version of WhatsApp has expired") — so the last-mile inbound round-trip
could not be automated from 6688 that session. What CAN be verified without a
second phone:
- outbound send from the tantra bridge to the personal number: `POST /send`
  with `{chatId, message}` → `{"success":true,"messageId":...}` (proven)
- draft path: standalone python test that loads `DEEPSEEK_API_KEY` from
  `~/.hermes/.env` the same way the loop does, curls DeepSeek with the
  tantra-reply persona + sender context, and prints the draft (proven — warm,
  grounded reply)
- policy gate unit tests (7/7 pass: +62 Indonesian name → silence, +62 expat →
  no-bookings, Balinese → redirect, normal → allow)
- health API: `status: healthy`, bridge uptime, loop age 0s
The remaining gap (real inbound phone message → agent reply to that phone) is a
manual confirmation — say so plainly instead of claiming full round-trip proof.

## DeepSeek draft via curl (CLI, no SDK)

The loop drafts with plain curl to `https://api.deepseek.com/chat/completions`:
- system = persona (tantra-reply SKILL.md head) + "Reply as a short WhatsApp
  message. One clear next step. No markdown. No code."
- user = `Sender phone: ...\nSender name: ...\n\nUser message: <text>`
- model `deepseek-v4-flash`, max_tokens 300, temperature 0.4
- key read from `~/.hermes/.env` (regex `^DEEPSEEK_API_KEY=(.+)$`, strip quotes)

## Cautions

- The `hermes -z` escalation runs a full agent session — rate-limit it (30 min
  window in the state file) and give it the health JSON so it doesn't start
  blind.
- The monitor's state file (`wa-monitor-state.json`) must reset on healthy; a
  stale failure counter otherwise escalates after a single transient blip.
- The health API script is the single source of truth for status; the monitor
  must parse IT, not re-derive status independently (avoids drift between the
  two).

## Fleet sweep: is there a second sender identity before declaring a blocker?

When the ask is "verify the agent actually replies live," you need a real
inbound from an INDEPENDENT sender. Before declaring it blocked on a phone,
prove no second authenticated WhatsApp identity exists anywhere in the fleet:

- Read `~/.ssh/config` for every reachable host (this Mac, the mini, and
  others; watch for a host-key mismatch on a VPS and skip untrusted hosts).
- On each, check for a wacli binary + store: `which wacli`, `ls -d ~/.wacli*`.
- `wacli doctor --store <dir>` → read `AUTHENTICATED` (mask JIDs/phone numbers
  in output — never print them into a transcript or file).
- `find` for any `session.db`/`wacli.db` store under other users, containers,
  or non-default paths, and doctor each.

wacli constraints that block autonomy: **no `pair` command**, `auth` requires a
QR scan from a real phone only, and there is **no dev/test-recipient mode**. So
you cannot mint a second identity without a device. `wacli send text` also
REFUSES the linked/business account (`send text to the linked account itself is
not supported...`) — and even if a flag forced it, WhatsApp acks a self-message
without delivering it, so it is NOT a real client inbound and cannot prove the
reply loop.

Result on Max's fleet: only the mini's business store is authenticated
(the main Mac's `.wacli` and `.wacli-tantra`, and the mini's `.wacli-tantra*`,
are all `AUTHENTICATED false`). So the reply loop genuinely needs a handset.

## Two close-out paths when no second identity exists

1. User texts the number from their own phone (any real message); the agent
   live-watches the loop log (`tail -n 0 -F ~/.hermes/logs/wa-cli-loop.log` on
   the gateway host) and confirms a real `SEND [...]` line (NOT `DRY-SEND`)
   with the agent's reply text. Run the watcher in the background and poll it;
   do not blur a `DRY-SEND` with a real send.
2. User pairs a spare WhatsApp number into a fresh wacli store (one QR scan),
   then the agent drives `wacli send text --store <new-store> --to <business-
   jid> --message "..."` from it to close the loop autonomously.

Report the honest state (everything verified except the real round-trip) rather
than fabricating a `SEND` line or claiming delivery you did not observe.

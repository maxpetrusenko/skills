# CI sender operations (WhatsApp outreach)

The sender is a live, self-driving pipeline. Most "start sending" requests need a
status read, not a kick.

## Who owns what

- The CI sender runs on the **main Mac**: `~/Desktop/CI/scripts/sender/`, sending
  from the WhatsApp account in `~/.wacli` (`17865436688`). Prove it with
  `wacli auth status` before answering any "is WA up / can we send" question.
- The mini's stores (`~/.wacli`, `~/.wacli-tantra`) are the **Tantra / 9666**
  side. They go logged out independently of CI. A dead mini session is NOT
  evidence the CI lane is blocked, and booting out
  `com.tantra.whatsapp-sync` does not touch CI sends.
- Answer "which host / which number" from a live `wacli auth status` on that
  host, never from memory — the two numbers look interchangeable in chat and
  are not.

## What drives a send day

- Two Hermes cron jobs tick every 10 minutes inside the 09:00–21:00 ET window
  (`ci-daily-new-prep-*`, `ci-daily-new-send-*`). Both must be `enabled`.
- `ci_daily_gate.py` decides per tick: plan exists, `new_count < caps.new`,
  then the STOP policy (clears benign daemon-heartbeat STOPs, kickstarts the
  sync daemon, leaves WhatsApp-level STOPs — ban / logout / rate limit /
  failed send — for Max with an alert).
- Progress: `state/state-<date>.json` → `new_count`, `brakes`, `last_send`.
  `state/run-<date>.log` lines `SENT new:<phone> <name> … new_count=N` are the
  ground truth; `done` also records skips so `len(done)` overstates sends.
- Caps come from the day's plan json: `caps: {new: 25, group: 5, imessage: 0}`
  plus `group_gap_min: 15` and 1–3 min gaps between new chats.
- **Do not kick a second run while one is in flight.** Read `new_count` and the
  tail of the run log first; two senders racing produce the daemon
  rapid-send warning and a STOP.

## STOP file

- `~/Desktop/CI/STOP` gates every send. Record its content and mtime before
  touching it — it is kill evidence, not clutter.
- Benign/heartbeat STOPs are cleared by the gate on its own; WhatsApp-level
  ones wait for Max, and the `401 logged out from another device` triage in
  `whatsapp-gateway-operations` decides whether re-pairing is even safe.
- A 0-byte STOP still *exists*: treat `size == 0` as "not written", or the
  sender believes it is already gated and stays silent forever.

## The sync daemon and its two external brakes

- `com.max.wacli-6688-sync` (launchd, `KeepAlive`) writes `~/.wacli/HEARTBEAT`. A *hung*
  daemon keeps its pid, so KeepAlive never fires; and `launchctl kickstart -k` is a silent
  no-op when launchd has dropped the job (`service inactive / removing service`). Print the
  job first and fall back to `launchctl bootstrap gui/<uid> ~/Library/LaunchAgents/<label>.plist`.
- The sender's own guard cannot brake a wedged sender: the brake lives inside the process
  that is stuck. Two checks now live outside it — `com.max.ci-wa-health` (launchd, every
  5 min, runs `automations/wa_health.py` over `ssh localhost` because launchd is TCC-blocked
  on `~/Desktop`) brakes with STOP and restarts the daemon, and the 10-min send gate brakes
  at a 900 s stale heartbeat and only resumes once heartbeat < 120 s, daemon up >= 300 s and
  STOP >= 600 s old.
- **A fresh heartbeat alone is not health.** After a kickstart the file is seconds old while
  the store is still opening. Never heal a daemon STOP on the tick that restarted it: that
  race is what resumed live sends at 13:00:15 into a half-started store.
- Hermes cron dispatch itself can be held: it logged zero executions 09:46–11:12 on
  2026-11-06 (`~/.hermes/cron/dispatch_held.json` holds the hold timestamp,
  `~/.hermes/cron/executions.db` proves the gap, `jobs.json` the schedules). Any check that
  only lives in a cron job is blind exactly when the machine misbehaves — keep one watchdog
  on launchd.
- Diagnostic order for "heartbeat stale": `launchctl print gui/$(id -u)/com.max.wacli-6688-sync`
  → `cat ~/.wacli/LOCK` (pid + `acquired_at`) → `pmset -g log | tail -40` →
  `log show --predicate 'eventMessage CONTAINS "wacli"'` → the gap in
  `~/.hermes/logs/wacli-6688-sync.err.log`. Time the gap against `state/run-<date>.log`.

## Revoked session: `401 logged out from another device`

The launchd job now execs `~/.hermes/scripts/wacli_sync_daemon.sh` (source in the
repo), not `wacli` directly. On `wacli auth status` → `authenticated:false` the
wrapper writes `~/Desktop/CI/state/wa-needs-pair`, `launchctl bootout`s its own
job and exits 0; inconclusive probes (locked store, panic) leave the job alone.

- **A `KeepAlive` plist pointed at a dead credential is a spawn bomb.** wacli exits
  in ~50 ms on 401 and launchd respawns every 15 s: 28 spawns in 7 min on 2026-11-13
  (18 781 such lines total in the log from repeated incidents), a store `LOCK` rewritten each time, and the real event buried. Never
  "fix" this by lowering `ThrottleInterval`.
- **Diagnose from evidence, not the reason string.** `on_connect:false` = a
  server-pushed `events.LoggedOut`; a duplicate-credential clash shows up as
  `stream_replaced` instead. Confirm terminal state with
  `wacli doctor` (`AUTHENTICATED false`) and an empty `whatsmeow_device` row;
  then prove no second store holds the same number before blaming yourself:
  `for d in ~/.wacli*; do sqlite3 $d/session.db 'select jid from whatsmeow_device;'; done`
  and the same on mini/uniclaw (`19542759666` is Tantra, not CI).
- **Only the phone can re-pair.** `wacli --store ~/.wacli auth --phone 17865436688`,
  then WhatsApp → Linked devices → Link with device number. `wacli auth logout`
  is useless here (it needs an authenticated session); the store is already clean.
  Do not run it as a ritual.
- **Re-pair must self-heal, or the lane stays dead.** The logout STOP only clears
  on a `connected` event, and nothing used to bootstrap the daemon after a repair.
  The gate now watches `wa-needs-pair`: unpaired → one alert/day with the command,
  no restart; `authenticated:true` → drop the marker, bootstrap the job, and the
  existing rule clears STOP on the next tick (`gate-notify.log`: "WhatsApp paired
  again", then "re-paired, daemon connected").
- **Recurrence is the real signal.** Four logouts before 2026-10-14, again on
  10-26 and 11-13, each after a burst of cold 25/day DMs at 1–3 min gaps. The
  revoke text is generic, so the honest report separates "what is proven"
  (session revoked server-side, no local duplicate) from "what is likely"
  (volume trigger) and leaves the cap change to Max.

## Alerts: one per incident, then escalate to a repair task

- `write_stop()` re-alerting on every tick while STOP existed is what produced
  the repeating "STOP written … All sends halted" pages. One condition, one
  page.
- Pattern that works, applied in both `ci_sender.py` and `ask_replies.py`:
  1. compute `first = not exists(STOP) or size(STOP) == 0`;
  2. write the reason only when `first`;
  3. alert only when `first`, log `STOP already present, staying quiet` otherwise;
  4. on `first`, spawn ONE `hermes -z` repair task with the reason, the repo
     path, and an explicit "do not send any WhatsApp messages while repairing".
- Dedupe the escalation by `sha1(reason)[:12]` with a 6h cooldown, state in
  `~/.hermes/scripts/state/ci/automations/repair-escalations.json`. Same reason
  inside the window → suppress, don't queue another agent.
- The sender runs every 10 minutes, so a syntax error stops real outreach:
  `python3 -m py_compile <file>` after every patch and keep a timestamped
  `.bak-<ts>-<tag>` beside it. Restore automatically if the compile fails.

## Group lane

- Find the next event with `scripts/luma events` first (it uses Max's own
  browser login). Only fall back to the browser when that is unavailable: the
  calendar page (`luma.com/miamicontactimprov`) prints upcoming events as text,
  but its cards are not `a[href]`, so clicking a container does not navigate.
  `api.lu.ma/calendar/get-items?...` answers bare `curl` with a rate-limit body;
  the same call from inside the calendar page (`fetch(url, {credentials:'include'})`)
  returns the entries, and `api.lu.ma/event/get?event_api_id=evt-...` answers
  anonymously for a single event — use those two shapes, not the raw curl loop.
- The plan json carries `event`, `luma_slug` and a `groups` list; `groups: 0`
  means nothing is queued and no amount of "send them" will dispatch.
- **Prove the event is in the future before inviting groups.** Fetch the luma
  page and look for ISO timestamps:
  `grep -oE '20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2})?([.][0-9]+)?Z'`.
  A slug scraped off the site can be last week's class — sending a stale date
  to a dozen groups is worse than waiting for the right one.
- Group sends respect `caps.group` (5/day) and `group_gap_min` (15 min), so
  "all the groups we can" means five today unless Max raises the cap.
- Invite copy lives in `03-messages/`; check the date inside it before reuse.
- Registry filter that matches "all the groups we can": `Platform` starts with
  `whats` AND `Can Max post` contains `yes` AND `Fit` is `high` in
  `02-groups/all-groups.csv`. That set is small (four groups at the time of
  writing); the 146 Telegram rows are a different lane with a different cap and
  a demonstrated 429 — never fold them into one "groups" count in a report.

## Send failures: one rejected message is not a dead account

Since 2026-11-03 a send failure is classified before anyone halts anything
(`channels.classify_wa_error` → `autopause.should_retry_send` /
`send_failure_action`):

- `rejected:<n>` — wacli returned `"error":"server returned error <n>"`, i.e. WhatsApp
  acked and refused *that stanza*. One retry 90 s later, then the item is skipped and
  reported; the run continues. Ack `421` is this class: it hit one group while 30 sends
  in the same session had just succeeded.
- `auth` — not authenticated / logged out / device not configured / not a participant /
  ban-restriction / rate-limit text (and ack `429`, `463`): STOP at once, no retry.
- `transient` — store lock, refused socket, ack timeout: one retry, same as a rejection.
- Anything else (`unknown`) is skipped, not retried.

STOP needs a real cause: auth-class output, or `send_failures` (3) consecutive failed
sends in one run — and that streak STOP reads `auto-pause: …`, which `ci_daily_gate`
never auto-clears. Verify a change without sending anything:
`python3 test_send_failure_policy.py` (classification + policy) and
`DRY_RUN=1 python3 ci_sender.py --date <day> --max 3` (the real loop, no network).
A single skipped item stays in `done` as `failed`; re-queue it only deliberately, by
deleting that key from `state-<day>.json`, because the reject was an ack (nothing was
delivered) and a retry after a *silent* failure could double-post.

## Re-inviting past attendees

- Luma guest lists are **email-only**. The phone comes from the sender's own
  history: names in `state/state-*.json` → `done[*].name` / `.phone`, plus every
  `03-messages/ledger/sent-*.jsonl` row with `name` + `phone`. Normalize with
  NFKD + strip non-alphanumerics before matching or `Marta S. (Perry)` never
  joins its ledger row.
- Expect a low join rate: ~90 parsed attendees yielded 16 phones. Report the
  unmatched remainder as a data gap ("74 have email only") instead of implying
  coverage that does not exist.
- Language: stored `lang` → any Cyrillic line mentioning the name in
  `03-messages/` or `05-crm/` → name script. Do not blast English at an
  RU-speaking room.
- Warm copy = `replies.intro_text(lang)` + `replies.details_text(lang, date, slug, coupon)`;
  the coupon link carries the discount, so use `details_text` for DMs and plain
  `luma.com/<slug>` for group posts.

## One-off sends against the live sender

When a wave is not part of the daily loop (past-attendee re-invite, a single
blast), drive the same plumbing instead of calling `wacli` directly:

1. `sys.path.insert(0, "~/Desktop/CI/scripts/sender")`, then import `channels`,
   `guard.Guard`, `replies`.
2. Pre-flight: `Guard(lambda w: None, lambda *a: None).heartbeat_ok()` must be
   `True`, and `STOP` must be missing or 0 bytes. Abort loudly otherwise.
3. Send with `channels.wa_send({"jid": "<phone>@s.whatsapp.net", "text": ...})`
   — it holds the cross-process flock and the 60s gap, so it cannot race the
   daily loop.
4. Append the same row shape to `03-messages/ledger/sent-<date>.jsonl`
   (`lane`, `name`, `jid`, `mid`, `text`) so tomorrow's `contacted()` excludes
   them.
5. Run it with `--send`/dry-run as an argv flag so the target list can be
   printed and checked before anything leaves the machine.

**Export PATH in any shell that runs this.** `channels.wa_send` shells out to
bare `wacli`; from an ssh session the subprocess env has no Homebrew bin, and
the failure is a `FileNotFoundError: 'wacli'` deep in the traceback that looks
like a broken sender:
`export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH`.

**A wave that stops printing is usually not stuck.** Each send waits for the
global 60s gap and then runs `wacli send text --timeout 4m`, so 15–20 DMs take
30–45 minutes and the log only advances after each ack. Confirm with
`pgrep -fl wacli` — a live `send text --to <jid>` child means it is working;
kill only when there is no child and no log movement.


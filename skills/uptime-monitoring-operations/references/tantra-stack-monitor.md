# Tantra Studio stack monitor (built 2026-09-15)

A worked implementation of this skill's doctrine for a four-surface stack. Copy the shape for
any small site + app + agent estate.

## Trigger

A visitor hit `The reply took too long. Please try again.` in the production website chat while
every CI check was green. The gates asserted the funnel contract; nothing measured
visitor-visible latency or availability, and the app logged nothing per request, so the turn
could not be attributed afterwards. "How did it pass CI/CD?" has the same answer every time:
no monitor was measuring the thing that broke.

## Shape

One script, two vantage points, one owner per surface.

- `scripts/tantra_stack_health.py` in the app repo is the source of truth for both runs.
- **On-box, every 5 min**: the mini's own crontab (`*/5 * * * * /usr/bin/python3 .../tantra_stack_health.py >> ~/.hermes/logs/tantra-stack-health.log`). Multi-host: the mini is a
different host from the app (Contabo) and the site (Cloudflare Pages), so its checks are
public-DNS/TLS checks of things it does not host. Deep and fast: it also owns the WhatsApp
lane, which only exists on that box.
- **Off-box, every 30 min**: `.github/workflows/stack-health.yml` on the Contabo build runner,
so an outage is still reported when the mini itself is the casualty (rule 2). It runs the same
script with `--ci`: no state file, no alerting, exit 1 on any failure, plus a Telegram step on
`failure()` using repo secrets.

## The checks, and why each one exists

| Check | Target | Fails when |
|---|---|---|
| `site.home` | `https://tantrastudio.app/` | not 200, or brand marker absent |
| `site.chat_asset` | `/assets/chat.js` | not 200 - no widget means no agent at all |
| `app.status` | `https://app.tantrastudio.app/api/status` | not 200/JSON, `ok` false, no `counts`; logs threads+messages+sendMode so the log is a history |
| `app.shell` | `/` | not 200/30x |
| `agent.intake` | real POST to `/api/public/chat` | no `questionId` or empty reply - the deterministic ladder, no provider call |
| `agent.answer_first` | same thread, a mid-intake question | not 200, empty reply, or slower than 14s (the widget gives up at 20s). This is the model lane and the slowest thing in the stack |
| `wa.loop` | tail of `~/.hermes/logs/wa-cli-loop.log` | no cycle marker within 300s |
| `wa.wacli` | last `WACLI-HEALTH` line | `connected=true` absent |
| `wa.watchdog` | `~/.hermes/logs/wa-loop-liveness.log` | its last run is older than 600s - a dead watchdog is silence, not safety |
| `vps.disk` | ssh to the app host | root fs >= 90% |
| `vps.swap_activity` | `pswpin`/`pswpout` sampled twice, 4s apart | pages moving (activity, never fill) |

## Rules that made it work

- **Alert delivery is the Telegram Bot API called directly**, not `hermes send`: on the mini the
  gateway is not the WA transport and `hermes send` fails silently (see `messaging-delivery`).
- **Two consecutive failures before alerting**, one message on DOWN, one on RECOVERY, state in
  `~/.hermes/state/tantra-stack-health.json`.
- **Proving the alert path needs a seeded prior failure.** The self-test first fired nothing:
  the synthetic check had `fails=1` and the two-strike rule suppressed it. `--force-alert-test`
  now seeds `{"fails": 1, "alerted": false}` for `selftest.forced` so the run crosses the
  threshold; `--force-alert-recover` then proves the all-clear. Both directions were signed by
  a Telegram `message_id` in the response, which is the provider-side proof to quote.
- **Host-specific checks must SKIP, not fail, on other hosts.** The WA checks return `ok=None`
  when the host does not own `~/.hermes/scripts/wa-cli-loop.sh`; CI then reports
  `skipped: /home/ghrunner does not own the WA lane` instead of a false red, and a genuinely
  missing lane on the owning host is still a failure.
- **Bound the probe's footprints in production.** Every probe writes real rows to the prod
  store. A per-run visitor id adds ~96 threads/day; a per-DAY visitor id (`health-probe-<YYYYMMDD>`)
  keeps it to one thread, still mid-intake, so the model path is still exercised.
- **`--ci` must never look at the state file**, or a scheduled CI run and the mini watchdog
  fight over strike counts.

## Pitfalls found while building it

- **launchd cannot execute a script under `~/Desktop` (macOS TCC): exit code 126,
  `Operation not permitted`.** Measured on the mini: `com.max.agent-fleet-health` points at
  `~/Desktop/Projects/manager/scripts/agent-fleet-health-check`, has been failing 3x/day, and
  logs the only trace of it. When auditing monitors on this estate, check every launchd job's
  second `launchctl list` column for 126 and read its `ProgramArguments` for a Desktop path -
  that is monitoring that is OFF, not monitoring with a blind spot.
- **A long-lived supervised process can report a stale non-zero last exit code** while running
  fine (the WA sync owner: `state = running`, `last exit code = 1`). Read `launchctl print`
  (`state`, `pid`) before calling it broken.
- **A site can be fast from one network and slow from another.** `site.home` measured 111ms from
  the mini and 10.1s from the GitHub builder in the same minute; the pass/fail check stayed green
  because it only asserts status + marker. Quote both numbers rather than "the site is slow".
- **The app's own WhatsApp provider can be off while a WhatsApp agent is live** (measured
  `providers.whatsapp: false`, zero `channel=whatsapp` threads in the store, while the mini's
  wacli lane cycles every minute). "The WA agent" is not one surface - name which host owns it
  before monitoring or changing it.

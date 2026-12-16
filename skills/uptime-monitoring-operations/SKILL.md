---
name: uptime-monitoring-operations
description: Use when setting up or auditing uptime monitoring.
---

# Uptime monitoring operations

How to stand up or audit availability monitoring for a set of hosted services. Concrete self-hosted recipes (Uptime Kuma) live in `references/kuma-operations.md`. A worked four-surface implementation (marketing site + app + website chat agent + WhatsApp lane, on-box and off-box) with the alert-proof recipe is in `references/tantra-stack-monitor.md`. Cadence for a fixed-period gate — running an item only when the artefact it gates actually moved, plus the trigger-proof test and the decision table — is in `references/periodic-gate-cadence.md`. Triaging "a failure email arrived and we deployed nothing" (CI crons and host timers) is in `references/scheduled-failure-email-triage.md`.

## Non-negotiable rules

1. **A monitor with no notification destination is decoration, not monitoring.** Configure the alert channel and PROVE it delivers before claiming the work is done. Delivery evidence is a message status from the provider's own API, or the user confirming receipt, never "channel saved" or "test button clicked". A silently channel-less setup means every check has been dashboard-only and the user has never once been told anything; on any monitoring review, check this first.

2. **Do not monitor a host only from that host.** A checker running on the box it watches cannot report that box being down, because it dies with the patient. Keep the on-box checks (fast, detailed) AND add at least one check from a different, always-on machine, hitting the **public hostname over real DNS/TLS**. Route the check over a private overlay network (e.g. Tailscale) and it cannot see an external outage at all: it is testing the tunnel, not the service.

3. **Monitors for retired things are worse than no monitors.** A check pointing at an app that no longer exists is permanently red and buries the real alerts. Before removing one, confirm with the platform that the target is genuinely dead (e.g. its app status is `exited`) rather than deliberately stopped for maintenance.

4. **When you retire or move a hostname, grep the monitoring config for it, and any webhooks or redirect URLs too.** A monitor quietly left pointing at a retired host flips permanently DOWN the moment alert delivery starts working, and pages about a service that is perfectly healthy. Treat "remove a domain" as a cross-system change, not a DNS-only edit.

5. **Add recovery notifications, not just failure ones.** Alert once when it goes down and once when it recovers. Without the recovery message "is it fixed yet?" is unanswerable, and the user learns to distrust the channel.

6. **Require consecutive failures before alerting**, two in a row or similar, so a single network blip does not page anyone, plus a state file so it does not re-alert every run.

7. **A push monitor's heartbeat window must be comfortably LARGER than the reporter's cadence** — 3x is a good default. A reporter on `*/5` against a 300s window is a coin flip every cycle, because Kuma evaluates "no heartbeat" at the same instant the push arrives. See the race below.

8. **A monitor is decoration until it has been tested against the failure it claims to catch.** Two of these rules were learned from one incident where 1500+ alert emails were sent about services that were never down.

9. **Test it against the HEALTHY state too, and confirm its success path is reachable.** A check
   whose probe can never return success reports a permanent outage and buries the real alerts:
   a probe reading a raw device path as a non-privileged user, a check whose target no longer
   resolves from the checker's vantage point, an expired token. One built that way logged
   hundreds of consecutive failures and zero recoveries before anyone noticed it could not
   measure at all — and its "DOWN" was reported to the user as an outage. Observe the monitor
   green once, then trust its red. Also check the probe is bounded from OUTSIDE the process
   doing the read: a self-timed probe can hang forever on an EINTRing syscall, so it looks
   alive while it has measured nothing.

10. **A watchdog that cannot RUN must alert about itself, through the same channel.** Missing
    credential, malformed key, wrong key prefix, rejected scope — these are not "monitoring with
    a blind spot", they are monitoring that is OFF, and logging that state to the watchdog's own
    log file is indistinguishable from silence. A dead-analytics watchdog fired daily for weeks
    writing `NO-QUERY-KEY` into a log nobody opened while the user believed the funnel was
    watched; the crontab was innocent, the script was the bug. Alert on
    missing/malformed/rejected credentials and on query failure exactly as loudly as on the
    condition you were hired to detect, and rate-limit with a once-per-day dedupe stamp so a
    permanently broken prerequisite does not train the user to mute the channel. Fixing this is
    a change to the script, not to the schedule — do not "uncomment the cron" that was never
    commented out.

11. **Prove a watchdog end to end by firing the path you changed, not by reading it.** Run the
    script by hand on its own host and read the log line it produces; for an alerting change,
    require a provider-side message status (or the user confirming receipt) before calling it
    fixed. A watchdog you cannot watch fire is a second blind spot.

 12. **A liveness check must watch the events that MEAN something, not "any event".** Counting
 "any ts_* event in the last 24h" stays green straight through a partial break, because the page
 view event never stops: one funnel lost both of its conversion events for 11 days while the
 page-view counter looked perfectly healthy and the watchdog kept passing. Watch the conversion
 steps themselves, over a window long enough to tell zero from quiet — a step that normally
 fires a few times a week needs a multi-day window, never a single day — and alert when views
 are flowing while a conversion step sits flat at zero. Log the window's counts on every run,
 green or not, so the log becomes a history you can diff instead of a stream of nothing.

13. **A LATENCY CHECK'S FATAL LINE IS DERIVED FROM THE PRODUCT'S OWN BUDGET, NEVER SET BELOW IT.**
    Read the application's own limits first — its provider/handler timeout, its client's request
    timeout — then the measured distribution of the real path. A fatal line BELOW the product's own
    allowance fails runs and pages people for latency no user would ever experience: a probe that
    failed any chat turn over 14s was measuring against an app whose own answer allowance was 15s and
    whose client gave up at 20s, so it graded red for values the product considered normal. Corollaries:
    (a) **never gate a verdict or an alert on a SINGLE sample of a heavy-tail path with no retry** —
    measure the distribution (n in the tens, taken from two vantage points) and set the line at or above
    the observed maximum with headroom, because a one-sample gate on a 10-15s spread flaps on its own;
    (b) **when a red arrives, compare the failing values against the distribution before blaming the
    service** — values sitting in the MIDDLE of the distribution mean the BUDGET is wrong, not the
    service, and a correlation of the metric against run order is what separates a regression from a
    tight line; (c) **keep an early WARN line that prints on every run and is never fatal on its own**,
    so a stateless CI log becomes a latency history (cf. 12); (d) **check the wording against the
    comparison** — a constant named `TURN_WARN_MS` that feeds an `ok = ... and ms < TURN_WARN_MS` test is
    a fatal gate wearing a warning's name, and reading the name instead of the comparison is how the
    real budget error stays invisible; (e) **require two vantage points to agree before attributing
    latency to the network** (on-box vs off-box medians), because a single vantage turning a service
    cost into a "network artefact" wastes the investigation. And when you loosen a threshold, say what
    it was MASKING: a too-strict line does not merely annoy, it hides the real defect underneath it —
    the fix belongs in the app, and the loosened line should be accompanied by the measurement that
    names the floor it was covering.

14. **A DEDUPE KEY MUST BE BUILT ONLY FROM THE FAILURE STATE, NEVER FROM PER-RUN ARTEFACTS.**
    A key that includes a timestamped log path, a run id, or a fresh unstable sample differs on
    every run, so the dedupe never matches and the alert fires on every cycle — exactly the spam
    the key was added to prevent, while looking correct because a key exists. Build it from the
    identity of the failure (item + failing step(s) + the fingerprint of the artefact that
    failed) and nothing else. Prove it the only way that proves anything: fire the path twice and
    read the second run's verdict line ("already alerted / suppressed"), through the REAL
    scheduler path (the timer's `OnFailure=` unit), not just by running the script by hand.

15. **PASS MULTI-FIELD TEXT BETWEEN PROCESSES WITH A CONTROL CHARACTER, NEVER WHITESPACE.**
    `read a b c d e` splits on runs of whitespace, so one space inside any field shifts every
    later field one slot left and dumps the remainder into the LAST variable — which in an alert
    script is the dedupe key, silently poisoning rule 14 and printing messages like
    `headline=FAILED/OK failed=skips) at=(with log=<timestamp>`. Emit `"\x1f".join(fields)` and
    parse `IFS=$'\x1f' read -r ...`, with `: "${VAR:=unknown}"` defaults for the empty case. Tabs
    are not a safe substitute: joined lists and provider message text carry tabs too. Corollary:
    truncate printed lists on WHOLE tokens (`site:step` pairs, then `+N more`) — a byte slice
    leaves a dangling `site:` on the phone AND hides how many items were cut.

16. **CLASSIFY STATUS BY PREFIX, NOT EXACT EQUALITY, WHEN THE PRODUCER EMITS QUALIFIED
    VARIANTS.** A pipeline that returns `OK`, `OK (with skips)` and `FAILED` gets its
    "with skips" line counted as a failure by `status != "OK"`: a false red on a healthy item,
    which also changes the alert text whenever it appears or disappears. Read the producer's own
    verdict function and match every variant it can return before writing the red/green test.

17. **A SWEEP THAT RETURNS ON THE FIRST FAILING ITEM IS PINNED TO THAT ITEM FOREVER.** Items
    iterate in sorted order, so an early `return rc` means the alphabetically-first red item is
    the only one ever re-checked: a deploy or a recovery on any later item is invisible to the
    timer, and "the sweep covers everything" is false. Run every item, keep the worst exit
    status, exit non-zero once at the end (one alert per state, not one per item). Measure and
    report the cost while many items are red — a full-estate sweep can consume half the timer's
    period — rather than leaving the user to discover it.

18. **"NOTHING IS RUNNING" IS USUALLY A SCHEDULE.** When an alert arrives with no deploy, no user
    action and no obvious trigger, read `systemctl list-timers` (or the crontab) first, then the
    `OnFailure` chain, then the per-item state file on the host that runs it. A gate whose rule is
    "the deployed artefact carries today's date" is red every day by design for anything that did
    not ship today — that is the gate working, not a defect. Read the rule out of the producer's
    source instead of inferring it from the message, and say which of the two you have (periodic
    re-check of a real red state, vs a wiring bug) before touching anything. The same question
    about a CI failure email — "it runs in the morning and we deployed nothing" — is answered the
    same way, with its own commands: `references/scheduled-failure-email-triage.md`.

19. **A PERIODIC GATE MUST BE EDGE-TRIGGERED ON THE INPUT IT GATES, NEVER ON "UNCHANGED SINCE
    LAST RUN".** The natural-looking skip condition — skip when the item's artefact fingerprint
    is unchanged AND the item was green at its last run — is UNSATISFIABLE for any gate whose
    rule is freshness-dated ("the deployed sitemap carries today's lastmod"): an item that has
    not shipped today can never be green today, so the condition is false on every tick and the
    timer re-runs the whole chain — checkout, build, live crawl, external writes — for the entire
    estate, every period, forever, while appearing to have a skip path. Gate on the DEPLOY
    instead: record the fingerprint of the deployed artefact at each run and run an item only
    when its current fingerprint differs from the recorded one. That is cheap, it survives a
    restart, and it makes the cadence mean "something shipped", which is what the user actually
    asked for. Recipe, decision table and trigger-proof test: `references/periodic-gate-cadence.md`.

20. **PARTITION REDS BY WHAT CAN CLEAR THEM, AND CAP THE RETRY OF THE ONES THAT CANNOT.** A red
    only a new deploy can clear (stale artefact, yesterday's lastmod) must NOT be retried on the
    periodic tick: retrying cannot succeed, and it is the whole of the spam. A red that a later
    run can fix by itself (flaky build, throttled external API, transient network call) should be
    retried, but behind a retry floor — an hour is a good default — so one permanently broken item
    does not consume the sweep on every tick. Write the partition into the script next to the skip
    decision, and log the reason per item on every run ("deployed sitemap unchanged since the
    12:05 deploy — skip") so a quiet log is still evidence the gate ran at all.

 ## Matching the check to the failure you actually had

Uptime checks answer "is the endpoint up". They are blind to the failures that usually hurt:

- disk filling up,
- a deploy silently falling back to a slow or failing path,
- an error swallowed by a redirect or a `2>/dev/null`.

So pair HTTP checks with **host metric push monitors** (disk, swap, memory). A push monitor is a check that a cron reporter on the host calls in; pushers exist precisely because a poller has no URL to hit for "how full is the disk".

Do not over-invest in more HTTP endpoints while the alert path is broken. Fixing delivery raises the value of every monitor you already have.

## Procedure

1. **Inventory before adding.** Dump the existing monitors with their targets and intervals. Look for permanent-red entries (dead targets) and for intervals so short they generate load; raising poll intervals on low-value checks can cut the monitoring tool's own CPU dramatically for free.
2. **Choose vantage points.** On-box for detail, off-box (different machine, public DNS) for truth about the host itself.
3. **Add host-metric push monitors** for disk/swap/memory, with the reporter installed as a cron entry that survives reboot.
4. **Configure the alert channel and attach it to the critical monitors.** An unattached channel is the original bug in a new place. Rank what deserves alerting: revenue paths and public entry points first.
5. **Prune dead monitors** (rule 3).
6. **Verify by forcing a failure**, end to end, and confirm the message actually arrives.

## Pitfalls

- **Editing a monitor's config in its database while the service is running gets overwritten** from the in-memory copy. Stop the service, apply the change, start it again, and make the restart unconditional so a failed edit cannot leave monitoring down.
- **Cron runs with a minimal environment.** A reporter or checker that fetches credentials at runtime will fail there if the tool needs `HOME` or a `PATH` entry that only exists in your interactive shell. Set them explicitly in the crontab line, and test under a stripped environment (`env -i`) rather than trusting an interactive run.
- **Alert on the state change, not the state.** A checker that emails on every failing run trains the user to filter it out.
- **Be precise about which DOWNs are real.** On review, separate true positives from false alarms — monitors for dead apps, monitors pointed at retired hosts, and thresholds that do not indicate harm (see the next bullet). Reporting "we have failures" without that split sends the user chasing noise.
- **Swap FILL is not a health signal; swap ACTIVITY is.** A swapfile sitting at 99-100% with RAM free is normal, not a fault: Linux leaves cold pages swapped out and only faults them back on access, so a fill-based monitor is permanently red and teaches the user to ignore the channel. Threshold pages actually moving instead — sample `/proc/vmstat` `pswpin`/`pswpout` twice a few seconds apart and alert on the delta. Recipe in `references/kuma-operations.md`. The general rule: pick a threshold because it indicates harm, not because the number is easy to read.
- **Chain of failure is silent by default.** Alerting on the endpoint does not tell you that the *deploy tool* or the *disk* failed. If the user has been surprised by a failure more than once, the fix is usually a missing check type, not a missing monitor count.
- **A push reporter must URL-encode its payload; never assemble the query string by hand.** Metric messages carry URL-significant characters (the `%` in a `98%` reading is the classic), and a hand-rolled `sed 's/ /%20/g'` "escaper" fixes spaces only, so the request can still return 200 while the monitor stores a mangled message. Use `curl -G --data-urlencode "status=$s" --data-urlencode "msg=$m"`. Push each metric **independently** — a reporter written as a `set -e` chain of curls dies at the first failure and silently stales the remaining monitors.
- **Read a push monitor's message before believing its status.** `No heartbeat in the time window` means the reporter never arrived (cron, token, or malformed request); a real reading in the message means the reporter is alive and reported a breached threshold. These need completely different fixes, so state which one you have.
- **Audit the monitor on the machine that RUNS it.** A cron entry whose command lives under another host's home directory is that host's job. Reading `crontab -l` and `~/.hermes/logs/*` on the orchestrator tells you nothing about it, and its absence there reads exactly like "the job was never scheduled" — which is how a live, firing watchdog gets reported as dead. Resolve the owning host from the crontab line (or from the paths in it), then inspect over ssh.
- **A zero-byte `*-cron.log` is not evidence the job never ran.** Cron lines commonly append the wrapper's stdout/stderr to `foo-cron.log` while the script writes its own `foo.log`; a script that logs internally leaves the wrapper file empty forever. Look for the script's own log path before concluding anything, and cross-check against the schedule (a daily job has one line per day).
- **Distinguish "the monitor is broken" from "the condition is real".** `NO-QUERY-KEY`/`BAD-KEY-PREFIX` means the check could not measure; a real reading past threshold means it measured and the thing is broken. Report which one you have, because the fixes share nothing.
- **`journalctl --since "<timestamp>"` reads a bare timestamp in the HOST's local timezone.** Passing a UTC instant without the suffix silently shifts the window by the offset, so a count quoted as proof ("one alert since the fix") comes back inflated or empty and reads as a regression or a clean run. Append ` UTC` explicitly, and sanity-check the window against a line you can date, before using a count as evidence.
- **Before editing a script that lives on another host, prove the copy on that host is the copy you read.** Hash both sides (`ssh host sudo md5sum …` vs local `md5 -q`) and hash again after the write; a hand-patched remote file drifts from the repo copy and the next reader debugs a version that is not running anywhere. Back up the host copy first (`cp -a foo foo.bak-$(date -u +%Y%m%dT%H%M%SZ)`), and when the two disagree, restore from the repo rather than trusting the host. A copy piped over ssh can time out mid-command (a heavy periodic job on that host saturates it enough to drop the banner): a timed-out or non-zero transfer may have executed NOTHING or a HALF write, so re-hash both sides before re-running the copy and never treat ssh's exit status as the record of the deploy.
- **A gate's state file is load-bearing for its alerting, so never leave a test value in it.** When you prove a gate by simulating its trigger — poisoning one item's recorded fingerprint to fake a deploy — snapshot the file first and restore it afterwards. The state feeds the dedupe key (rule 14), so a forgotten test value either fires a spurious alert or silences the next real one, and the next reader debugs a state that no honest run ever produced.
- **Alert-ONLY logging is not suppression.** A script that always appends to its alerts log and then decides whether to deliver makes the log look like spam while the channel is quiet: count DELIVERIES (provider status lines or the journal's "delivered"/"suppressed" verdict), never log lines, when judging whether a channel is noisy.

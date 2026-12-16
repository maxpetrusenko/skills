---
name: instagram-growth-lane-ops
description: Use when running the IG follow/unfollow growth lanes.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [instagram, growth, unfollow, followers, cron, mini, miamicontactimprov]
    category: social-media
    related_skills: [miamicontactimprov-ops, social-poster-ops, multi-host-hermes-orchestration]
---

# Instagram growth lanes (@miamicontactimprov)

The IG account is a CI business asset. Two self-driving lanes run on the **mini**:
`ig-miamici-unfollow-nightly` (23:10 daily) and the follow lane. DM/keyword lanes
share the same toolkit. All of it is browser-driven through one logged-in IG session.

## When to use

- "Is the IG unfollow job running / why don't I see it at night";
- "start it now" / run it out of schedule;
- "give me the list of people who follow us and who we follow that doesn't follow back";
- the follow lane looks dead, or the counts look wrong.

## Where everything lives

- **Host: the mini** (`ssh mini`). The Mac's Hermes cron tool cannot see these jobs —
  `cronjob_manage` on the Mac answers `job not found`. Read/run them on the mini.
- Code: `~/.hermes/scripts/ig/` — `ig_lanes.py` (`lane_unfollow`, `lane_follow`, …),
  `ig_browser.py`, `ig_config.json`, `ig_engage.py` (shared helpers: `jsave/jload`,
  follow/unfollow primitives), `ig_dm.py`.
- Entry shims: `~/.hermes/scripts/ig_unfollow_daily.py` (thin wrapper → `main(["unfollow"] + sys.argv[1:])`).
  Cron-guarded copies live at `~/.hermes/scripts/guarded/<job-id>.py` — if a job's
  `script` field names a guarded path, run that exact file, not a guess.
- State: `~/.hermes/scripts/state/ig/lists.json` (`following`, `following_ts`, `followers`,
  `followers_ts`, `followers_recent`) and the action log beside it. `seeds.json` is the
  **scored discovery graph** (`degree`, `score`, `mutuals`, `why` per handle); the protected
  list that must never be unfollowed is `protect.json`. Both are read at action time — inspect
  both before a bulk action.
- Run output: `~/.hermes/cron/output/<job-id>/` on the mini, newest file last.

## Answering "is it running at night"

1. `ssh mini` then read the job record: `enabled`, `schedule_display`, `last_run_at`,
   `next_run_at`, `last_status`, `failure_streak` (from `~/.hermes/cron/jobs.json`).
2. Read the newest file in `~/.hermes/cron/output/<job-id>/`. The lane prints a full
   run summary — `me=@…`, `following N`, `followers N`, `not following back N`,
   the usernames it unfollowed, and `notion=ok` — so the file alone proves the run.
3. **`deliver: local` is the reason Max never sees it.** A healthy nightly job that
   posts nothing to chat reads as "not running" to him. State the last run time, the
   action count, and that silence is by configuration — do not answer "it is running"
   without those numbers.
4. Stopping at a small number (e.g. 5) is the hourly cap, not a failure. Say which cap.

## Pacing spec (Max, 2026-10-28) — supersedes the old 5/hour cap

Bursts of **35**, **1-2 s** between actions, **1-2 min** between bursts, stop at **300/night**.
Wired through four places, all of which must agree:

- `ig_config.json`: `caps.unfollow = {start:300, step:0, max:300}`, `pause_s:[1,2]`,
  `batch_every:[35,35]`, `batch_pause_s:[60,120]`, `burst_page_gap_s:[1,2]`.
- `ig_config.json` `safety.actions.unfollow = {hour:300, day:300, gap_s:1}` and
  `safety.profiles`/`pages` raised — 300 actions means 300 profile visits, and the old
  `profiles {hour:20}` would stop the run at 20.
- `lane_unfollow` sets `IG_BURST=1` around its body (the existing hook in
  `ig_safety.page_load`: burst gap + no 10-page long break) and restores it after.
- `effective_cap()` clamps to `safety.actions[kind].day` while
  `days_since_resume < tight_budget_days`, so raising only `caps` silently does nothing.

## Where the wall time actually goes (and the fast path)

`lane_unfollow` already builds its queue locally — `nonfb = set(following) - set(followers)`
— so the set-difference work costs nothing. The cost is the step after it: `pg.read_profile(u)`
loads `/<user>/` as a **full page per candidate** (goto + random scroll + header parse) before
clicking unfollow. Measured ~48 s/candidate on an 86-action run, so a 300/night cap needs
four-plus hours and can never fit the guard however small `pause_s` is. **Measure s/action
before promising a nightly count; do not blame the configured pause.**

The fast path is a row-level action inside the already-open Following dialog: `_dialog_rows()`
returns `{username, button}` for each row, so click that row's own Following/Remove control,
confirm `Unfollow` in the modal, scroll the dialog for more rows — never navigate to a profile.
Implemented as `pg.open_list_js(which)`, `pg.click_row_unfollow(u)` and
`pg.scroll_list_dialog()`, dispatched from `lane_unfollow` when `IG_UNFOLLOW_FAST=1`.
Measured **~7 s/action** (10 live actions in 107 s including startup) against ~48 s for the
profile path. Recipe, selectors and the three bugs that make it silently do nothing:
`references/dialog-fast-path.md`.

**`IG_BURST=1` must be set in the process environment, not only inside `lane_unfollow`.**
`ig_engage` calls `verify_me()` → `goto()` → `page_load()` *before* the lane runs, and outside
burst mode `page_load` honours the human "take a break" wait — observed as a 10+ minute stall
in `ig_safety.idle()` that looks exactly like a hung lane and is what kills nightly runs on the
3600 s script timeout. The shim sets `IG_BURST=1` and `IG_UNFOLLOW_FAST=1` via `setdefault`
at import time; an ad-hoc `ig_engage.py unfollow` run needs both exported inline.

## Refresh economics (why "daily following refresh" is a trap)

`our_list_all()` scrolls the whole dialog at the global scroll gap. Followers is the cheap
list; **following (1,576) is hours** — a daily full refresh starves the lane before it
actions anything. Keep followers daily, following weekly, and maintain the following
list locally: the lane drops each unfollowed account from `lists.json` as it goes, and
`lane_follow` appends what it adds. Only re-scroll when the local list is missing/stale >7d.

## Verifying a live run (do this before reporting numbers)

1. **`done N/cap` is the only count that proves actions.** The run summary line reads
   `IG unfollow [live] me=@… done 86/300 skipped 6 eligible 906 notion=ok`; anything else
   (a `budget.json` length, a process still alive, a progress line) is partial. Quote the
   line, then the handles.
2. **Measure wall time, not the configured pause.** Per-action cost is dominated by the
   profile visit and page load, not the `pause_s` gap — a lane configured 1-2 s can measure
   25-50 s per action. Divide elapsed by actions before promising a nightly target, and if
   the measured rate cannot fit the cap inside the cron guard (a kill exits 124 with
   `[cron-guard] budget N min exceeded; process group killed`), lower the cap or raise the
   guard. **Read the live budget out of `~/.hermes/scripts/cron_guard/policy.json` — it is
   per job and has been raised before; do not quote an old number.** The lane also self-stops
   at `IG_UNFOLLOW_WALL_BUDGET_S` (default 3000 s = 50 min), so a short run inside a 60-min
   guard is the lane stopping cleanly, not a failure.
3. **Protected-account skips are expected, not errors.** `skip @…: protected studio/topic
   account` is the protection list working. Report the skip count beside the action count.
4. **A run killed mid-way still leaves real unfollows.** Read the output before concluding
   failure, and reconcile the count against `lists.json` — the list is updated as it goes.
5. **The output file is written at the end** (the gate buffers stdout), so an empty or
   missing file during a run proves nothing.

## Cache counts lie after a partial scroll

A followers cache built from a scroll that stopped early undercounts badly — a 54-row
cache against a real 765-follower account was treated as truth and produced a wrong
"follow back 54 people" recommendation. Before reporting list sizes or advising a
follow-back/expansion choice, re-scroll followers fully, compare `followers_ts`, and state
the count you actually observed. Non-followback is `following - followers`, so an
undercounted followers list inflates the unfollow eligible pool the same way.

## Notion run log

The dedicated **IG Automation Health** DB is retired: `automation_gate._health()` is a no-op and
`_health_db()` raises a retirement error, so do not recreate it. Per-run evidence lives in
`~/.hermes/cron/output/<job-id>/`, and fleet-level status is the single `automation-monitor`
table on the infra page (one row per automation: last ran, result, status). Project-specific
rows belong on that project's own Automations page — never spawn a new database per project.

## Running it out of schedule

```bash
ssh mini 'export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH; \
  cd ~/.hermes/scripts && nohup python3 ig_unfollow_daily.py \
  > /tmp/ig_unfollow_now.log 2>&1 < /dev/null & sleep 2; echo started'
```

For a direct `ig_engage.py` run (bypassing the shim) you MUST carry the env yourself:

```bash
ssh mini 'cd ~/.hermes/scripts/ig && IG_BURST=1 IG_UNFOLLOW_FAST=1 \
  nohup python3 -u ig_engage.py unfollow --limit 120 > /tmp/ig_run.log 2>&1 &'
```

Without `IG_BURST=1` the run sits in `verify_me()`'s break wait for 10+ minutes before the
first action; without `IG_UNFOLLOW_FAST=1` it falls back to the 48 s/action profile path.

- **One IG browser lane at a time.** A second run collides with the shared logged-in
  session; check `pgrep -f ig_unfollow_daily` (and any other `ig_*` runner) before starting.
- A fresh log that is still empty a few seconds in is normal — the first step is the
  browser scan. Confirm with `pgrep`, not by re-launching.
- The scheduled tick stays unchanged; an out-of-schedule run does not consume or move it.

## The follower / non-follower lists

Export from the cache, never re-scrape for a reporting question:

1. `~/.hermes/scripts/state/ig/lists.json` → `followers` (inbound) and `following` (outbound).
2. Non-mutual = `set(following) - set(followers)`; drop `seeds.json` entries from any
   *action* list but keep them visible in the export.
3. Write CSVs with `username, profile_url, mutual` (and `protected_seed` on the
   non-follower file) and hand Max the files — he asked for lists, not a paragraph.
4. Re-fetch only when `followers_ts` is stale (the lane refreshes on its own); a
   two-day-old cache is still the truth for "who follows us".

**Read the relationship before recommending an action.** The two lists answer opposite
questions and the overlap matters:

- followers not followed back → reciprocity gap; a follow-back pass is the cheap win.
- following not following back → the unfollow queue (already what the nightly lane does).
- Zero overlap means every follower is inbound-only: nobody has been followed back.

"Follow people who don't follow us" is ambiguous and half of it is impossible — you
cannot follow an account twice. Ask which lane he means (follow-back vs network
expansion) instead of silently picking; the follow lane seeds from `seed_list: followers`
and expands through 2nd/3rd-degree accounts, it does not touch the non-follower list.

## Adding a hand-picked seed (follow lane)

"Add this account as a seed" means two files on the mini, or the two follow code paths
disagree about what exists:

1. `ig_config.json` → `community_seeds.accounts` — append the bare handle. This is the
   hand-picked list whose followers **and** following get walked, by `_walk_community`
   (`ig_lanes.py`) and by `ig_follow_burst.seed_names()`.
2. `state/ig/seeds.json` — add
   `{"degree": 0, "score": 200, "mutuals": 0, "miami": true, "studio": false,
   "why": "manual: <who asked>, <purpose>", "scored": "<iso>"}`. Score it above every
   discovered seed (organic leaders sit around 115) so the scored-seed path reaches it early.

Burst-lane order is **current seed → `community_seeds.accounts` → scored seeds descending**,
and each seed yields two work items (`:following` then `:followers`) with finished pairs in
`burst_seeds.json["done"]`. A new entry therefore does **not** run next: it queues behind every
unfinished item of every earlier seed. Report its real position — "position 6 of 33, after
`handsonearth` finishes its followers walk" — not "added, it will run".

Verify without touching the browser lane:

```bash
curl -s -o /tmp/p.html -w "%{http_code}\n" -A "<desktop UA>" \
  "https://www.instagram.com/<handle>/"
```

200 plus the handle in the body means the account exists; a typo'd handle would otherwise be
marked exhausted on first run and silently never contribute. Strip `?xtok=` and other share
params — the handle is the path segment, nothing else.

Then recompute the order in a throwaway python block that loads `ig_config.json`,
`seeds.json` and `burst_seeds.json` and replicates `seed_names()`; do **not** import
`ig_follow_burst` (it opens the browser). Back both files up as `.bak-<handle>` and confirm
they still parse before reporting.

## Logged-out session: one cause, many red lanes

When several IG lanes fail within the same hour with `STOPPED: challenge url:
https://www.instagram.com/accounts/login/`, they establish ONE account-level login-wall
incident at those recorded times, not proof that the account remains logged out now:

- Reconcile each warning against later same-profile, same-account identity receipts before labeling it active. A later completed run with `me=@miamicontactimprov` and no STOP/error can resolve the observed login-wall condition for that run; a historical warning retained for 24 hours or a supervisor recurrence count must not override it. Retain the warning history, and keep lane-specific STOP/hold state separate: account recovery does not authorize resuming a stopped lane. Pause expiry, exit zero, skipped runs and successful CDP connection alone never prove authentication. Do not initiate another login or live action solely to clear an old alert.

- `ig_browser.guard()` raises `Challenge` on the first page, `ig_safety.trip()` writes a
  5-10 min lane pause, and the third warning in a day writes `ig-<lane>.STOP`
  (`DAYSTOP until <midnight>`). The stop is protective and correct.
- **An expired DAYSTOP is not recovery.** `stop_for_lane()` deletes the file at midnight and
  the lane relaunches against the same logged-out profile, so every following day starts with
  a fresh set of identical STOPs until a human logs in.
- `ci_supervisor.logout_check` hands off to `ig_relogin.py`: attempt cap 2/day, browser lock,
  SMS code from `~/.hermes/state/ig_code.txt` (polled up to 30 min). On an IG checkpoint the
  flow clicks `Try another way` → `Text message`; if the page keeps classifying as
  `challenge` it loops ~3 min, escalates `stuck`, and the attempt is spent. Two stuck attempts
  exhaust the day (`relogin_state.json` `days[<date>]: 2`), after which every logout is
  `skipped_attempt_cap` and no further automated attempt happens.
- Check `state/ig/relogin_state.json` and `state/ig/relogin.jsonl` before diagnosing. If the
  cap is used, lane-level retries cannot help. Resolve the account browser from `ig_config.json`
  (`account_profile`, `account_cdp_port`) before checkpoint recovery; the current account is
  chrome-ig/9336, not the Mercor/manual chrome-p3/9333. Confirm `me=@miamicontactimprov` after
  authorized recovery. Do not clear safety markers or rerun a lane merely to test a diagnosis.
- **Prove browser availability before diagnosing account state.** Check the configured CDP `/json/version`, expected profile and `/json/list` with read-only probes. `_cdp_front_url()` fails soft to an empty URL and `False`, so `login_wall=no` after a CDP failure means authentication is unknown, not healthy. `ig_engage._run()` can print `error: BrowserError` yet return zero because only `STOPPED` makes its final return nonzero; require the semantic result and account receipt, not exit status alone.
- **The influencer-reply launcher is not read-only.** `ig_influencer_replies_daily.py` calls `comp_stripe.py issue-pending` and `followup_send.py` after `ig_engage.main()` returns, even when the watcher failed or skipped. Its literal `"--dry" in sys.argv` guard does not match `--dry-run`, the parser's documented flag. Never run this launcher as a diagnostic or assume a dry watcher suppresses follow-on ticket/DM actions. Preserve all caps, STOP files, browser locks and approval gates. Verify this boundary offline with `python3 scripts/test_influencer_launcher_boundary.py` from this skill directory; the probe extracts only `_go` and mocks the lane and subprocess modules, so no real tickets, sends or browser calls occur. Reconcile the exact installed wrapper before relying on this contract after a code change.
- **`STOPPED: logged-in handle is 'unknown'` is not proof of logout.** `verify_me()` reads
  `/accounts/edit/` once; a stalled or unrendered page returns `''`, which `ig_engage` turns into
  `Challenge` and a STOP. A real logout shows `login_wall=yes` / `/accounts/login` and an
  untouched `relogin_state.json`; a 10-minute `goto` with `pages=0` and `login_wall=no` is a
  render race, and the next tick reads `me=@miamicontactimprov` with no relogin between. When it
  recurs, fix `verify_me()` with bounded retries and raise `BrowserError` (transient, retried
  next tick) instead of `Challenge` for a page that never renders.

- **A navigation route can masquerade as the logged-in handle.** Inspect `ig_pages.verify_me()` before treating `logged-in handle is 'friends'` as an account switch or logout. Its page-wide first-link fallback accepts `/friends/` when the username input is empty; the regex proves URL shape, not account identity. Restrict identity evidence to the username input or the logged-in Profile control and its own link/avatar. Return unknown when that evidence is missing or ambiguous; never accept an unrelated link to the expected account. Cover empty-input plus `/friends/`, navigation-only markup, and a different account with an unrelated expected-account link in offline DOM fixtures. Preserve mismatch stops, browser locks, STOP files, and all action limits. Deduplicate monitor repeats by the underlying warning timestamp; several alerts about one warning do not prove several logout events. A matching DOM capture is required to prove which anchor a historical run selected.

## Guardrails

- IG actions are user-visible on a public account: dry-run/`--list` first, live on request.
  **Once Max has approved a lane, unpausing or re-enabling it is not a new approval point.**
  Asking again for a lane he already told you to run reads as stalled work; clear the markers,
  run it, and report the numbers.
- Default-seeded accounts and real-world partners stay protected even when they do not
  follow back. Check `protect.json` (and any `degree: 0` manual seeds) before any bulk action.
- CI brand only. No Tantra or intimate-service content ever enters IG copy or DMs.
- Do not re-authenticate the IG session casually: a logged-out browser store means the
  lane stops; treat re-login as a Max-present action rather than guessing credentials.

## Pitfalls

- **`drafted 0 invites from 0 eligible` does not test sending.** With a positive allowance, `ig_influencer/daily_invites.py` first filters uncontacted, non-partner, contactable `Qualified` creators, then requires verification, ranking eligibility, a public non-brand profile and captured posts. It calls `send_lane.py` only when drafts were created. Inspect these funnel stages and replenishment/verification receipts before blaming send selectors, locks or login. The final eligible count alone does not identify which upstream stage emptied the pool; report that cause as unresolved until measured. Keep caps and contact exclusions intact, and never replay outreach just to diagnose a zero-draft run.
- **Read discovery's stdout even when cron says `ok`.** Its wrapper can return success after directory extraction reports zero handles and the profile phase ends with a `pinned tab ... unavailable` traceback. Classify that as a failed workflow, and require completed scoring/upsert output before claiming recovery. Probe the exact CDP endpoint before calling it a browser outage; an endpoint that answers now does not prove tab/session ownership is correct. Do not repeatedly recreate a research label as a substitute for fixing recurring routing or tab loss.
- **Check recovery at the caller before declaring a lost pin fatal.** `ig_browser.ab()` still raises
  on a missing cached tab, but `ig_influencer/discover.py:read_profile_retab()` now catches only
  stale-pin/CDP-discovery/not-reachable errors, reuses `ensure_tab()`, and retries at most twice.
  Other errors propagate. Run `ig_influencer/test_discover_retab.py` without a live browser to
  check recovery, retry exhaustion, pacing and no-new-page behavior. Audit tab-policy failures
  against executable routing: `ensure_tab()` now selects `_open_lane_tab(lane)` when a lane is
  known and `_open_ig_tab()` otherwise, while older docstrings/tests still assume one shared
  creation site. Reconcile that contract with the owner before weakening a test or changing
  browser behavior. Passing retry tests do not prove tab policy or scoring/upsert completion;
  reconcile the newest full-run output before any replay.
- **`no Message button (buttons: )` with an empty list means the profile had not hydrated.**
  `ig_dm._send_dm_impl` takes one header snapshot and one main snapshot with no wait-for-render,
  so a slow profile is recorded as DM-unavailable. Check `state/ig/dm.jsonl` for the reason
  string: an empty button list is a render race, while `profile shows Follow Back` is the real
  DM-restricted branch. Do not mark the account as unmessageable from the blank case.
- **A welcome-draft job can send live DMs.** Inspect the entire entry script before retrying it.
  `ig_welcome_daily.py` runs the `ig-welcome-draft` gate, then invokes `welcome_send` through
  the `ig-welcome-send` gate when `modes.welcome_send` is `auto`. A `welcome [dry]` summary
  describes only the draft phase; it does not make the full job read-only. After a timeout,
  reconcile both phases and their action ledgers before any replay. Do not assume a dry-run
  flag suppresses the second phase without checking the wrapper's exact argument test.
- **Re-enabling is not resuming.** Flipping `enabled: true` while `paused_at` is still set gets
the job re-disabled by the pause-authority guard within minutes. Clear `paused_at` +
`paused_reason`, set `state: "scheduled"`, write the file atomically (backup first) — that is
the sanctioned resume path.
- **`enabled: true` does not mean it is scheduled.** A job that exhausted `repeat.times` ends
up `state: completed` with `schedule: {}` and no `next_run_at`; it will never fire again no
matter how healthy it looks. Check `schedule.expr` and `next_run_at`, and restore the cron
expression when repairing.
- **A silent job is not a broken job.** `deliver: local` plus a nightly schedule means
  there is no chat artifact; absence of a message is not evidence. Check `last_run_at`
  and the output file before proposing a fix.
- **The shim buffers stdout.** `ig_unfollow_daily.py` runs through `automation_gate.run()`,
  which tees stdout into a buffer and writes the cron output file at the END. A `nohup`
  log can stay at 0 bytes for the whole run — that is not evidence it is stuck. Check
  `state/ig/budget.json` (`pages[-1]`, `actions.unfollow` length) or attach
  `faulthandler.dump_traceback_later(45, repeat=True)` to see the real stack.
- **A queue wait looks exactly like a hang.** All lanes share `ig.global.lock`; the hourly
  `dm_reply`/`influencer_reply` lanes hold it for minutes. `lsof state/ig/ig.global.lock`
  names the holder. Do not kill and relaunch — the new process just queues again (cost: an
  hour of thrash). Schedule bulk lanes in a free window instead.
- **Keep bulk lanes out of each other's slot.** A 300-action run needs 25-40 min; anything
  scheduled inside 23:10-23:50 will wait or be skipped. `ig-influencer-discovery-daily`
  moved to 00:05 for this reason.
- **The Mac cron tool is host-local.** Jobs living on the mini return `not found`; a
  "run it now" request must go through ssh or the mini's own `hermes cron`.
- **One browser per lane, not one lane per browser.** Bulk lanes must not share the DM/feed
  browser. The unfollow lane gets its own Chrome: own `--user-data-dir`, own CDP port, own
  LaunchAgent — then a follow sweep or a keyword reply can run while unfollowing without
  corrupting reads or double-acting on one account. Check the port is listening
  (`lsof -nP -iTCP:<port> -sTCP:LISTEN`) and that the target port is the one your env points
  at before starting; a second run on the SAME port is still forbidden.
- **A stale-looking lock file is not a blocker.** `ig.global.lock` is `flock`-based, so the
  kernel releases it when the holder exits; the file keeps the dead PID and timestamp. Check
  for a live holder (`pgrep -f ig_`, `lsof state/ig/ig.global.lock`), not the file's contents,
  before concluding a run will queue.
- **Report the cap when a run stops early.** "Unfollowed 5" looks like a stall; it is
  the hourly ceiling working as designed.
- **Keep directory research separate from the IG account browser.** `web_discover.py` uses
  `IG_RESEARCH_CDP_PORT` (default 9337, chrome-research) and `ensure_lane_chrome()` through the
  existing lane launcher; on-demand parking is not an auth failure. Its labelled `research` tab
  accepts only non-Instagram URLs. Profile research uses `ig_config.json`'s account port under
  the IG lock and page budget. Inspect those exact routes before reusing an old 9334 diagnosis.
  Recovery requires extracted handles, completed scoring and creator upserts, not merely a live
  CDP port or a newly created label. Never close unrelated tabs or bypass STOP/lock/pacing gates.
- **A "Try Again Later" dialog on the follow lane is an Instagram action throttle, not a selector bug.** 2026-11-10: an evening burst of 76 verified follows (Nov 9 21:05) was followed by twice-zero fires (09:05 done 0/3 pages, 13:05 done 0), where 20+ cards clicked but never showed Following (`click_unverified`, "row did not show Following within 4 s"), then an explicit `We limit how often you can do certain things on Instagram, like following people` dialog closed with "Let us know" (probe shots under `state/ig/limit_shots/`). Read `state/ig/limit_reports.jsonl` plus the `click_unverified` streak in `follow.jsonl` before diagnosing: zero-done right after a big burst is the throttle tail. Do not re-run the lane to prove it works and do not touch selectors. **Scheduled slots are probes too.** 2026-11-10: after a 76-follow burst the 13:05 and 17:05 runs both ended 0/210, then the 21:05 slot still ran a  limit probe and exited 1 on the same dialog. Once one run in a day records the throttle, later slots that day are expected-zero noise, not separate incidents. Recovery is 24-72h of no follow actions, not the next slot; when a later slot must run it should read the day's `limit_reports.jsonl` first and exit 0 without probing.
- **`STOPPED: warning text: 'try again later'` with the limit sentence in `[body: …]` never reaches `limit_reports.jsonl`.** The generic warning branch in `ig_browser.ab()` raises `Challenge`; only a limit *dialog* reaches `ig_pages` → `LimitConfirmed` → `ig_safety.record_limit()`, which is what writes the follow-lane DAYSTOP. So an interstitial/full-page limit produces a bare exit 1, no latch, and every later slot re-probes. Diagnose it from the run's stdout `body` snippet, not from `limit_reports.jsonl` (a stale last row there is not evidence against a throttle), and do not count each slot as a new incident — it is one throttle plus a missing latch. The fix belongs in the warning classification, not in more diagnosis.

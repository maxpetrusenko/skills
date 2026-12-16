# Automation fleet health audit (multi-host)

Use when Max asks to check every integration/automation "one by one", see which are failing or
running daily, and have last run + results easy to spot. The deliverable is **one table with a
row per automation plus a daily refresh job** — not a chat summary that goes stale in a day.

## 1. Inventory every host

- Jobs live per host in `~/.hermes/cron/jobs.json` — either a bare list or a dict with `jobs`.
  `cronjob_manage` only sees the local host, so a job on the mini returns `not found`; hop:
  `ssh -o BatchMode=yes 127.0.0.1 "ssh -o BatchMode=yes mini '<cmd>'"`.
- Fields that matter: `id name schedule_display enabled state last_run_at next_run_at
  last_status failure_streak last_error deliver no_agent`.
- Also stat the newest file in `~/.hermes/cron/output/<id>/`: a job that reports ok but wrote 0 B
  did nothing, and that is the difference between "ran" and "produced results".
- The mini has no `timeout` binary (zsh: `command not found`) — never put `timeout` in a remote
  one-liner; bound the local side of the ssh call instead.

## 2. Classify, in this order

`disabled` → `failing` (`failure_streak > 0` or status not ok) → `never-ran` → `stale` → `ok`.

Derive staleness from the job's **own period**, not from the cron string:
`expected = hours(next_run − last_run)`, stale if `hours_since_run > max(6, 1.5*expected + 6)`.
A cadence map keyed on cron shape mislabels weekly/monthly/yearly jobs (`0 9 15 6 *` is annual)
and reports healthy automations as stale — that false-positive pass costs a full re-run and a
wrong report to the user.

## 3. Publish one table

`Automation (title) | Last ran (date) | Result (rich_text) | Status (select) | Agent (select:
mac/mini) | Schedule (rich_text) | Next run (date)`. Last ran must sit in column 2–3 with the
result beside it — Max scans columns, not paragraphs.

Notion caps writes near 3 req/s. Page through existing rows once (100/page) into a
`name -> page_id` map, then PATCH; never query-per-row before writing. Sleep ~0.4 s between
writes and retry 429 with linear backoff — a naive loop 429s about 60 rows in.

Make Result self-explanatory per row: the error snippet for failures, byte size of the newest
output for ok jobs, `scheduled, not due yet (next …)` for future jobs, `disabled; last …`.

## 4. Keep it true

A `no_agent` cron (deliver=telegram, daily early morning) re-runs the whole pipeline: inventory
both hosts, classify, push the JSON to the host that holds the Notion key, patch the table,
print counts plus an attention list. Script-only delivery means silence = success, so any
exception must print a loud failure line or the audit rots invisibly.

## 5. Repair fan-out

Group failures by **failure class**, not one agent per job: same-symptom jobs go to one
subagent (TCC/Desktop-path class, timeout class, script-exit class), each returning root cause +
fix + the command output that proves it. When Max says to prefer subscriptions, hand code fixes
to `claude -p` / `codex exec`; DeepSeek is the fallback when a provider key or model is dead.

## 6. Separate delivery faults from job faults

A green run with `last_delivery_error` set is a **transport** fault. `deliver: origin` rides the
platform that created the job, so anything created from a Matrix or Discord session dies while
those adapters are down — point reach-Max jobs at `telegram`. Missing adapter modules (Matrix
`mautrix`) and revoked bot access (Discord `403 Missing Access`) are covered by the Matrix-deps
pitfall; fix the transport or remap the target, and never re-run the job to "test" delivery when
`last_delivery_error` already names the channel.

## 7. Direct `jobs.json` writes

The daemon rewrites `jobs.json`; a direct edit can come back reverted. After changing `deliver`,
schedule, or model, re-read the file and confirm the value stuck; use `cronjob_manage` for jobs on
 the local host.

## 8. Where the table lives, and how not to nag

- **Placement is per project.** Automation status belongs on that project's own automations page.
  Deriving the parent from the existing Runs database is the trap: it lands a fleet report inside
  whatever project happens to own that db (a Contact Improv page got a platform-wide automation
  table), and Max reads that as a filing bug. Search the workspace for the project's automations
  page or database first and write there.
- **Never create a second database for a project that already has one.** Duplicates are the failure
  Max named. Notion cannot re-parent a database, so if the existing one is a linked view or a table
  of a different shape, say so and propose the reuse instead of silently creating a parallel db.
- **A standing condition must not be re-reported.** A drift or warning that persists until someone
  merges a fix otherwise repeats every run and trains the reader to ignore it. Hash the report body
  to `state/<job>-last-report.sha`; print only when the hash changes or when the condition clears
  (and clear the state on a clean run so the next occurrence speaks again). This is repeat
  suppression, not silencing: a changed report always speaks.

## 9. A job's own success line is a claim, not a result

Cron output saying "posted 3 replies" / "backup ok" is the job describing itself. Verify against the
artifact before repeating it to Max: fetch the thing by its id (a tweet via
`cdn.syndication.twimg.com/tweet-result?id=<id>&token=a`, a file's mtime and size, the destination
row), and compare claimed counts to what exists. When the artifact cannot be fetched, report the job
as unverified rather than repeating its number — a false success is worse than a missing report.


---
name: cron-scheduler
version: 1.0.0
description: |
  Schedule management with staggering, quiet hours, and wake-up override.
  Validates schedules, prevents collisions, and gates delivery during quiet hours.
triggers:
  - "schedule a job"
  - "cron"
  - "quiet hours"
  - "what jobs are running"
tools:
  - search
  - get_page
  - put_page
mutating: true
---

# Cron Scheduler

> **Convention:** See `skills/conventions/test-before-bulk.md` — test every cron job on 3-5 items first.

## Contract

This skill guarantees:
- Schedule staggering: max 1 job per 5-minute slot, no collisions
- Quiet hours gating: timezone-aware, with user-awake override
- Thin job prompts: jobs say "Read skills/X/SKILL.md and run it" (no inline 3000-word prompts)
- Idempotency: jobs can run twice without duplicate side effects
- Results saved as reports: `reports/{job-name}/{YYYY-MM-DD-HHMM}.md`

## Phases

1. **Define job.** Name, schedule (cron expression), skill to run, timeout.
2. **Validate schedule.** Check no collision with existing jobs (5-minute offset rule).
   - Slots: :05, :10, :15, :20, :25, :30, :35, :40, :45, :50
   - If collision detected, suggest the next available slot
3. **Check quiet hours.** Default: 11 PM - 8 AM local time.
   - Override: user-awake flag (if user is active, quiet hours suspended)
   - During quiet hours: save output to held queue
   - Morning contact releases the backlog
4. **Register with host scheduler.** OpenClaw cron, Railway cron, crontab, or process manager. **Each registered entry should execute via Minions, not `agentTurn`.** See `skills/conventions/cron-via-minions.md` for the rewrite pattern (PGLite uses `--follow`, Postgres uses fire-and-forget + `--idempotency-key` on the cycle slot). GBrain's v0.11.0 migration auto-rewrites entries for built-in handlers; host-specific handlers need a code-level registration per `docs/guides/plugin-handlers.md`.
5. **Write thin prompt.** Job prompt is one line: "Read skills/{name}/SKILL.md and run it."

## Idempotency Requirement

Every cron job MUST be idempotent:
- Running the same job twice produces the same result (no duplicate pages, no duplicate timeline entries)
- Use checkpoint state files to track progress and resume interrupted runs
- Check for existing output before creating new output

## Output Format

Job configuration saved. Report: "Job '{name}' scheduled at {cron expression}. Next run: {time}."

## Reflective / Dream-Mode Jobs

When Max asks for recurring Dream Mode, meditation, multiplicity, self-healing, or self-learning jobs, treat them as bounded self-maintenance jobs:

- Keep the job non-external: usually `file` + `terminal` tools only.
- Write a compact timestamped journal artifact first; do not rely only on chat delivery.
- Collapse reflection to one operational invariant, not a long mystical transcript.
- Do not edit SOUL.md, memory, or skills from a single reflective run unless the insight is clearly stable and useful.
- Use `deliver=origin` only when Max explicitly wants results brought back to the active/upstream channel; otherwise prefer local journaling or quiet reporting.

## Overnight Goal-Style Learning Loops

When Max says to use `/goal`, “learn all night,” “wake up every N minutes,” and “update me at morning time,” implement it as bounded cron unless the current interactive CLI has an active goal loop already:

1. Verify the source lane first with a small live probe.
2. Create a repeated `deliver=local` worker job with a finite repeat count ending before the morning summary.
3. Create a one-shot `deliver=origin` summary job for the requested time; pass `context_from` the worker job when available.
4. Write a local `GOAL.md`/state artifact with job IDs, safety rails, and summary time.
5. Trigger the first worker run immediately so the loop starts now.
6. Verify registration with `cronjob(action='list')`.

Do not message Max on every wake-up unless he explicitly asks for per-cycle messages; local reports plus the morning summary are the default.
## Quiet Watchdog / Report-Only Jobs

When Max asks for periodic reports about background jobs, default to **quiet watchdogs**, not success digests:

- Use `deliver=local` plus `messaging` tools when available, and have the job call `send_message` only when report-worthy.
- If nothing is broken or notably useful, final response should be a sentinel such as `NO_REPORT`; do not message Max.
- Report only failures, blocked/wedged jobs, auth/cookie/browser errors, delivery errors, stale/missing schedulers, unreachable hosts, or genuinely useful self-improvement/skill discoveries.
- Do not report routine successful X job completions.
- Do not report `Hermes update available` by itself if daily autoupdate is installed and the latest update log is healthy; report updater problems only when the updater/scheduler is missing, failed, stale, or unreachable.
- For fleet health, schedule watchdogs after the underlying daily jobs have had time to run, and verify by script existence + scheduler registration + latest log success marker, not just version freshness.
- Fleet autoupdate details and a known-good watchdog shape are in `references/hermes-fleet-autoupdate-watchdog.md`.

## Read-Only Daily Project Value Scans

When Max asks for recurring “add value” project scans — e.g. OpenSEO/SEO/GEO audits — use `references/read-only-daily-project-value-scans.md`. Preflight tool availability, repo discovery, and credentials before scheduling; keep the cron prompt read-only unless Max explicitly asks for mutations; report one high-leverage opportunity plus blockers, not a raw audit dump.

## Bounded gbrain dream jobs

When the job is `gbrain dream` (weekly maintenance), do NOT schedule one
unbounded `gbrain dream` call — the `embed` phase can spin for hours and ignore
both its internal time budget and SIGTERM. Run it phase-by-phase with `timeout`,
a global deadline, and `embed` opt-in: see
`references/gbrain-dream-bounded-phase-loop.md`.

## Live-Collector Push Jobs (no_agent)

When a lane produces text the user wants as it happens (live transcription, log tails, feed digests), do NOT leave a background loop writing to a file and wait for a turn — that is dark: the user sees nothing until they ask, and the loop dies with the session.

- Schedule `no_agent` cron with `script=<collector>.py` and `deliver=<platform:chat_id>`: stdout is delivered verbatim, and empty stdout sends nothing, so the lane is silent when there is nothing new.
- Keep an offset/seen-set state file so each tick prints only new content; never reprint the tail.
- Put the liveness check inside the script: alert when the source goes stale (no new files) AND when it looks alive but carries nothing (consecutive empty/zero-signal records). "New records are arriving" is not proof the source still works.
- Keep the LLM out of the loop (`no_agent`); one agent pass at the end reviews the accumulated transcript/report.
- Prove delivery from `~/.hermes/cron/executions.db`: require `delivery_outcome = delivered` for the run that carried content. `suppressed` means the script printed nothing, and `jobs.json last_status = ok` is not delivery evidence — a manual `cronjob(action='run')` also reports ok for a silent run.

## Dark-Lane Audit (what stopped running on its own)

When Max asks what went dark, silent, or stopped helping, audit three layers and report them separately — do not mix "intentionally paused" with "quietly broken":

1. `~/.hermes/cron/jobs.json`: classify each job by `enabled`/`paused_at` (paused), `repeat.times` vs `repeat.completed` (finished one-shots, normal), `last_status == error` (enabled but failing), else healthy. Print name, `schedule_display`, last run, and the first 40-60 chars of `last_error`.
2. launchd: compare every plist in `~/Library/LaunchAgents` against `launchctl list`. A plist on disk that is absent from `launchctl list` has never been loaded — it has been dark for months, not down today.
3. Live processes/scripts: a collector whose only output is a file (no push) is dark by design; say so explicitly instead of listing it as healthy.

Always name the reason a lane is dark (paused by choice, erroring, unloaded, pull-only) and offer the specific re-enable action; a bare list of names is not actionable.

## Anti-Patterns

- Scheduling jobs at the same minute (:00 for everything)
- Inline 3000-word prompts in cron jobs (use skill file references)
- Running cron jobs without testing on 3-5 items first
- Jobs that produce different output on re-run (no duplicate pages, no duplicate timeline entries)
- Sending notifications during quiet hours (save to held queue instead)
- Sending "all good" updates for routine background jobs when Max asked for only broken/not-working reports

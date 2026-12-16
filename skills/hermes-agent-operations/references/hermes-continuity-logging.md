---
name: hermes-continuity-logging
description: Maintain Hermes continuity with daily plans, daily logs, task logs, JSONL action/outcome ledgers, weekly rollups, and bounded long-term memory promotion.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, continuity, memory, logging, cron, weekly-rollup]
---

# Hermes continuity logging

Use this when the user wants Hermes to remember operational history, not just durable memory.

This skill is for the explicit continuity layer:
- daily plans
- daily logs
- per-session logs
- task logs
- raw action/outcome capture for about a week
- weekly compression
- selective promotion into long-term memory

## Goal

Keep most actions reviewable for at least this week without polluting `MEMORY.md` with daily noise.

## File layout

Primary paths on this machine:
- `~/.hermes/state/continuity/plans/YYYY/MM/YYYY-MM-DD.md`
- `~/.hermes/state/continuity/daily/YYYY/MM/YYYY-MM-DD.md`
- `~/.hermes/state/continuity/sessions/YYYY/MM/<session-id>.md`
- `~/.hermes/state/continuity/tasks/YYYY/MM/<task-id>.md`
- `~/.hermes/state/continuity/actions.jsonl`
- `~/.hermes/state/continuity/outcomes.jsonl`
- `~/.hermes/state/continuity/x_interactions.jsonl`
- `~/.hermes/state/continuity/x_outcomes.jsonl`
- `~/.hermes/state/continuity/x_post_dedupe.jsonl`
- `~/.hermes/state/continuity/weekly/YYYY/WW.md`
- `~/.hermes/state/continuity/weekly/x/YYYY/WW.md`
- `~/.hermes/state/continuity/index.json`

Helper scripts:
- `~/.hermes/scripts/continuity_log.py`
- `~/.hermes/scripts/continuity_rollup.py`
- `~/.hermes/scripts/x_continuity.py`

Identity/memory files stay where they already belong:
- `~/.hermes/IDENTITY.md`
- `~/.hermes/SOUL.md`
- `~/.hermes/DREAMS.md`
- `~/.hermes/memories/MEMORY.md`
- `~/.hermes/memories/USER.md`

## What goes where

### Daily plan
Use for:
- top outcomes
- must-do items
- blockers
- carry-over

Do not use it as a giant journal.

### Daily log
Use for:
- worked first try
- worked after iteration
- what did not work
- important actions
- open loops for tomorrow

### Session log
Use for:
- what happened during a single Hermes session
- timeline notes, decisions, linked tasks, and artifacts
- keeping one conversation/run reviewable without reading the full transcript

### Task log
Use for:
- important active tasks
- attempts, status changes, outcomes
- anything likely to span multiple turns or days

### actions.jsonl
Use for append-only meaningful actions.
Example kinds:
- `plan`
- `tool_call`
- `edit`
- `cron_run`
- `decision`
- `handoff`

### outcomes.jsonl
Use for structured success/failure capture:
- what worked
- what failed
- whether it worked first try
- next move

### Weekly rollup
Use for compressed review of the last week.
This is the bridge between raw logs and long-term memory.

## Commands

Create or open today's artifacts:
```bash
python3 ~/.hermes/scripts/continuity_log.py plan-open
python3 ~/.hermes/scripts/continuity_log.py daily-open
python3 ~/.hermes/scripts/continuity_log.py session-open --goal "What this session is for"
python3 ~/.hermes/scripts/continuity_log.py status
```

Open a task log:
```bash
python3 ~/.hermes/scripts/continuity_log.py task-open \
  --task-id 2026-04-24-example-task \
  --goal "Describe the task" \
  --tags continuity hermes
```

Append an attempt to a task:
```bash
python3 ~/.hermes/scripts/continuity_log.py attempt \
  --task-id 2026-04-24-example-task \
  --action "Did something" \
  --result success \
  --notes "Why it mattered"
```
Allowed `attempt --result` values are `success`, `partial`, and `failed` (not `skipped` or `error`).

Append a session note:
```bash
python3 ~/.hermes/scripts/continuity_log.py session-note \
  --kind timeline \
  --note "Inspected current cron jobs"
```

Close a session:
```bash
python3 ~/.hermes/scripts/continuity_log.py session-close \
  --summary "Added session logging and verified the cron/helper path"
```

Append an action ledger entry:
```bash
python3 ~/.hermes/scripts/continuity_log.py action \
  --task-id 2026-04-24-example-task \
  --kind tool_call \
  --summary "Inspected ~/.hermes/cron/jobs.json" \
  --status ok \
  --tags continuity cron \
  --artifacts ~/.hermes/cron/jobs.json
```
Allowed `action --status` values are `ok`, `partial`, and `failed` (not `error`).

Append an outcome entry:
```bash
python3 ~/.hermes/scripts/continuity_log.py outcome \
  --task-id 2026-04-24-example-task \
  --outcome success \
  --what-worked "Grounding on existing conventions" \
  --what-failed "Earlier assumption was wrong" \
  --next-move "Turn this into automation"
```
Allowed `outcome --outcome` values are `success`, `partial`, and `failed` (not `failure`).

Close a task:
```bash
python3 ~/.hermes/scripts/continuity_log.py task-close \
  --task-id 2026-04-24-example-task \
  --status done \
  --decision "Implemented and verified" \
  --follow-up "Watch one live cycle"
```

Roll up old raw entries:
```bash
python3 ~/.hermes/scripts/continuity_rollup.py --mode rollup
```

Show continuity status:
```bash
python3 ~/.hermes/scripts/continuity_rollup.py --mode status
```

## Retention model

Use three layers:

1. Short-term raw continuity
- daily logs
- session logs
- task logs
- `actions.jsonl`
- `outcomes.jsonl`
- keep about 8 days of raw action/outcome history

2. Mid-term compressed continuity
- weekly rollups under `~/.hermes/state/continuity/weekly/`

3. Long-term durable memory
- `MEMORY.md` for stable facts only
- `DREAMS.md` for pattern-level reflection and next moves
- session history / LCM for full conversational recall

## Existing cron jobs on this machine

Treat this section as a target pattern, not guaranteed live state. Re-check with `hermes cron list`, `crontab -l`, and relevant LaunchAgents before claiming jobs exist. On 2026-04-29, live `hermes cron list` returned no scheduled jobs even though earlier notes referenced continuity jobs.

Continuity-related jobs, when installed, should include:
- `daily-plan-bootstrap` at `5 9 * * *`
- `daily-closeout-log` at `10 18 * * *`
- `nightly-dream-mode` at `15 2 * * *`
- `openclaw-style-self-heal-sweep` at `45 2 * * *`
- `weekly-continuity-rollup` at `0 19 * * 0`

## Rules

- Do not dump daily ephemera into `MEMORY.md`.
- Prefer JSONL for append-only events and markdown for human-readable summaries.
- Keep task logs for important work, not every tiny one-off.
- Weekly rollups are the compression boundary.
- Only promote stable facts and repeated lessons into long-term memory.

## Good usage pattern

For an important task:
1. open or create the task log
2. open a session log for the current Hermes run
3. record meaningful attempts as they happen
4. append at least one action entry for important inspections/edits
5. add session notes for key decisions, artifacts, or linked tasks
6. capture a structured outcome when the task lands or fails
7. close the session log and the task log when done
8. let weekly rollup compress the raw history later

## Verification

After changing the continuity stack:
1. run `python3 ~/.hermes/scripts/continuity_log.py status`
2. verify `current_plan`, `current_daily_log`, `current_session`, `open_tasks`, and `open_sessions`
3. read the actual plan/daily/session/task files, not just the command exit code
4. if testing a cron prompt, do not rely only on `cronjob(action='run')` metadata; also inspect the resulting files or run the saved prompt once through `hermes chat` for a smoke test

## Pitfalls

- If you skip task IDs, later weekly summaries become mushy.
- If you log every tiny action, the ledger turns into spam.
- If you save daily status into `MEMORY.md`, long-term memory becomes junk.
- If you never close task logs, `index.json` will overstate active work.
- If you never close session logs, `index.json` will overstate active sessions and the continuity trail gets noisy.
- `session-note --kind` only accepts `timeline`, `decision`, `artifact`, or `task`; do not use `outcome` as a kind. Put outcomes in `outcome` JSONL or use a `timeline`/`decision` session note.
- On this machine, each `continuity_log.py` invocation infers a fresh default session id when `HERMES_SESSION_ID` is not stable. Repeated `session-open`, `action`, `outcome`, or even some `status` calls can advance the `current_session` pointer or auto-create a sibling session, which can make later `session-note`/`session-close` commands miss the earlier file you thought was active. For cron/logging runs where session integrity matters, capture the session id from `session-open` and pass it explicitly with `--session-id` to `action`, `outcome`, `session-note`, and `session-close`. If drift already happened, keep the task log plus action/outcome JSONL as the source of truth, then explicitly close the intended session and any auto-created sibling instead of assuming the pointer stayed stable. `status` can also report an inferred `current_session` path that has not actually been created; read/verify the file before trying to close it, and do not chase non-existent session pointers.
- Placeholder `...` sections are useful scaffolding for creation, but they should be replaced during the same day or they will leak low-signal context into tomorrow.

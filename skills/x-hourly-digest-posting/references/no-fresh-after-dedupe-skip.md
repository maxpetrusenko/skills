# No-fresh-after-dedupe skip run

Concrete pattern from the 2026-04-30 00:57 EDT digest-to-X cron run.

## Trigger

Pre-run selector output said:

```text
No fresh digest-derived X candidates available after dedupe.
```

## Correct handling

Do not inspect sources, draft copy, run `x_post_dedupe.py check`, or call `x_bird_post.py`. There is no candidate/dedupe key left, so trying to manufacture one creates noise and risk.

Still record the operational no-op when the cron prompt asks for continuity:

1. Create an explicit session id, e.g. `digest-to-x-no-fresh-<UTC timestamp>`.
2. `session-open` with that explicit `--session-id`.
3. `task-open` the recurring task id, usually `2026-04-28-digest-to-x-hourly`.
4. Add one `attempt` to the task with `result=success` explaining that the pre-run dedupe gate found no fresh candidates.
5. Add one `action` with `kind=cron_run`, `status=ok`, and the digest artifact path.
6. Add one structured `outcome` with `outcome=success` and `--first-try`.
7. If X continuity is in scope, add:
   - `x_continuity.py interaction ... --browser-submit-status skipped`
   - `x_continuity.py outcome ... --engagement-outcome duplicate_blocked`
8. Close the explicit session.
9. Read the session/task files and remove placeholder `- ...` lines if they remain.

## Example commands

```bash
TASK_ID='2026-04-28-digest-to-x-hourly'
SESSION_ID="digest-to-x-no-fresh-$(date -u +%Y%m%dT%H%M%SZ)"
DIGEST='/path/to/latest-digest.md'

python3 ~/.hermes/scripts/continuity_log.py session-open \
  --session-id "$SESSION_ID" \
  --goal "Hourly digest-to-X cron: record no-fresh-after-dedupe skip" \
  --tags x telegram digest cron continuity

python3 ~/.hermes/scripts/continuity_log.py attempt \
  --task-id "$TASK_ID" \
  --action "Processed hourly digest-to-X cron pre-run output" \
  --result success \
  --notes "Latest digest ${DIGEST} had matched candidates, but selector reported no fresh digest-derived X candidates after dedupe; no source lookup, x_post_dedupe check, or x_bird_post call was attempted per rule. session_id=${SESSION_ID}."

python3 ~/.hermes/scripts/continuity_log.py action \
  --task-id "$TASK_ID" \
  --session-id "$SESSION_ID" \
  --kind cron_run \
  --summary "Skipped digest-to-X posting because pre-run selector returned no fresh digest-derived X candidates after dedupe" \
  --status ok \
  --tags x digest dedupe cron \
  --artifacts "$DIGEST"

python3 ~/.hermes/scripts/continuity_log.py outcome \
  --task-id "$TASK_ID" \
  --session-id "$SESSION_ID" \
  --outcome success \
  --what-worked "Dedupe/selector gate prevented a duplicate digest-derived X post." \
  --what-failed "No fresh candidate remained to inspect or post." \
  --next-move "Wait for the next digest candidate; keep the lane idle when selector reports no fresh items." \
  --first-try

python3 ~/.hermes/scripts/continuity_log.py session-close \
  --session-id "$SESSION_ID" \
  --summary "No fresh digest-derived X candidates after dedupe; posting skipped and continuity/X outcome logged."
```

## Final response

When the prompt explicitly says the final response for this branch is `No fresh digest news to post.`, return exactly that short line after logging. Do not use `[SILENT]` unless the prompt specifically says to suppress no-op delivery.
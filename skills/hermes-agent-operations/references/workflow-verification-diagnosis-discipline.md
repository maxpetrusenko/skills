# Workflow verification and diagnosis discipline

Source: Max correction, 2026-05-02: this applies to **all workflows**, not only X.

## Rule

For every workflow with side effects, background workers, schedulers, browser sessions, API writes, files, deployments, smart-home commands, or external messages, keep these separate:

1. **Action attempted**: what command/tool/UI/API step actually ran.
2. **Action proof**: artifact, log line, file diff, browser state, API response, message ID, commit SHA, job ID, or screenshot proving the attempted action happened.
3. **Primary side effect**: the thing the workflow wanted to change.
4. **Verification proof**: independent check of the side effect.
5. **Secondary verification**: follow-up checks, downstream state, counters, index freshness, delivery receipts, etc.
6. **Diagnosis label**: the narrowest failing stage.

Do not collapse downstream verification failures into broad labels like `auth_failed`, `tool_failed`, `browser_broken`, `cron_failed`, or `deployment_failed` unless fresh proof shows that exact stage failed.

## Required failure taxonomy

Use granular labels whenever possible:

- `action_not_attempted`
- `action_attempted_unconfirmed`
- `primary_effect_verified`
- `primary_effect_missing`
- `secondary_verify_failed`
- `followup_state_failed`
- `auth_probe_failed`
- `tool_unavailable`
- `tool_output_parse_failed`
- `scheduler_queued_only`
- `scheduler_no_artifact`
- `worker_timeout_partial_artifacts`
- `stale_diagnosis`
- `cleanup_needed`
- `unknown_after_two_attempts`

Only use auth labels after a fresh auth probe. Examples:

- Browser/X: current UI probe shows login wall or wrong account.
- API: authenticated lightweight request fails with 401/403.
- SSH: fresh SSH auth check fails, not just a later command.
- Cloud: `whoami`/identity check or signed dry-run fails.

## Reporting shape

For completed or failed workflows, report:

```text
workflow=<name>
action=<attempted|not_attempted>
action_proof=<path/id/url/sha/log>
primary_effect=<verified|missing|unknown>
verification=<passed|failed|partial>
blocker=<narrow_label>
cleanup=<clean|needed>
next_repair=<one concrete fix>
```

## Controller pattern

For multi-part work, prefer a background controller/subagent that writes artifacts. The parent should poll and read those artifacts, then synthesize. Do not do all discovery inline and call it a controller-backed workflow.

Minimum controller artifact:

- markdown report
- JSON with raw command/tool results where practical
- paths to logs/output files inspected
- final diagnosis using the taxonomy above

## Examples

### Wrong

"Browser auth broke."

### Right

"Browser reply was posted and independently verified. Follow verification failed. Current auth probe is clean. Blocker: `secondary_verify_failed`, not `auth_probe_failed`."

### Wrong

"Deploy failed."

### Right

"Build completed, deploy command returned success, health check timed out. Blocker: `secondary_verify_failed`; deployment needs health/log inspection."

### Wrong

"Cron ran."

### Right

"Cron trigger queued the job. No new output artifact yet. Blocker: `scheduler_queued_only` until scheduler output appears."

## Pitfall

LLMs overfit the last scary symptom. If a log mentions auth, rate limit, or timeout, verify that exact layer freshly before naming it the blocker. Old diagnostic text is evidence to inspect, not truth.

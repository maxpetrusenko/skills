# Nightly dream-mode field note — 2026-05-13

## Durable lessons

- Treat the attached pre-script output as the source of truth for log-pattern analysis. On this run it already contained failed cron names, LangSmith quota state, GBrain report/dream status, sanitized examples, and artifact paths; rerunning or broad log digging would have been redundant.
- Broad unattended `session_search` remains the main failure mode for continuity/dream jobs: four jobs idled at ~600s while executing `session_search` (`openclaw-style-self-heal-sweep`, `daily-plan-bootstrap`, `daily-closeout-log`, `weekly-continuity-rollup`).
- Keep dream-mode recall bounded: read recent continuity artifacts and then use at most a few targeted keyword searches. Stop once the report has enough evidence.
- In scheduled cron delivery contexts, do not call `send_message` unless the job explicitly requires external messaging. The final response is often auto-delivered by the runner; direct sends can duplicate or false-fail.
- X write-lane diagnosis should preserve layers: preflight/auth, target guards, composer readback, post-submit exact-body verification, follow verification, cleanup. The 2026-05-13 X failure was a doubled/deleted reply after submit, not an auth or target-selection failure.

## Good compact report shape

1. Recent work: 3–6 bullets on meaningful active threads.
2. Log/eval patterns: LangSmith, GBrain, repeated issues only.
3. Skill maintenance: concrete changed skills or none.
4. Ideas: 3–5 small compounding moves.
5. Research: only current facts that affect active work.
6. Suggested next moves: 1–3 high-leverage actions.

## Related patch

`cron-scheduler` now carries the artifact-first warning for reflective/dream jobs and points to `references/nightly-dream-mode-artifact-first-20260511.md`.
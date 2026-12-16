# Nightly dream-mode artifact-first pattern — 2026-05-11

## Trigger

Use this when maintaining unattended reflective/continuity jobs such as nightly dream mode, daily plan bootstrap, daily closeout, weekly rollups, or self-heal/report-only cron jobs.

## Lesson captured

The 2026-05-11 nightly pass showed a repeated failure mode: multiple continuity jobs idled for ~600s inside broad `session_search`, while the pre-run log-pattern script had already produced enough sanitized aggregate evidence to drive the report.

Treat this as a job-design issue. Scheduled maintenance jobs should not do open-ended transcript archaeology when a bounded pre-aggregation artifact exists.

## Recommended shape

1. Read the pre-run/local artifact first and treat it as primary evidence.
2. Use at most 1–3 bounded `session_search` queries with narrow keywords.
3. Stop recall once the query answers the needed question; do not keep digging for completeness.
4. Prefer writing a compact diary/report artifact over large transcript summaries.
5. For repeated failures, patch the governing skill/runbook immediately instead of only reporting the same issue again.
6. Keep final delivery concise; if there is genuinely nothing new, emit the configured silent sentinel.

## Anti-pattern

```text
Dream/continuity job starts broad session_search over recent history → no new output for 600s → cron idle timeout → next dream reports only the timeout.
```

## Better pattern

```text
Read sanitized pre-script artifact → bounded session recall only for missing project context → patch skill/runbook if a repeated pattern is real → append 3–6 bullet diary entry → compact report.
```

## Related operational note

For LangSmith quota exhaustion, do not keep tracing all routine unattended runs. Prefer sampling (`LANGSMITH_TRACING_SAMPLING_RATE`) or workspace trace limits so scarce traces cover failures and high-value debugging runs.

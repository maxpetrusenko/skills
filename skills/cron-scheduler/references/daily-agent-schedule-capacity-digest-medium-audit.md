# Daily agent schedule/capacity digest with Medium audit addendum

Use this when a scheduled digest asks for agent schedule, machine capacity, Social Poster, and Medium article quality state in one report.

## Required inspection shape

1. Verify the run host and runtime first: `date`, `hostname`, Hermes status, gateway status, cron status/list, and jobs JSON.
2. For today's agent schedule, report remaining due jobs and active/paused counts. Flag 5-minute staggering violations, especially recurring collisions like same-minute `*/6` jobs.
3. For capacity, inspect local load/disk/memory/process lanes, host leases, dispatch status, Tailscale host state, and fleet health. Separate:
   - online and assignable;
   - online but blocked by missing SSH/key/probe;
   - offline/stale, do not assign.
4. For budgets, include Hermes insights and local token-budget JSON when present. If a requested local note such as `~/Documents/.../codex limits.md` is missing, say missing, but do not invent a limit.
5. For Social Poster, prefer prod `/api/health` over local SQLite. Local dev SQLite can be empty and not representative of prod. Include runtime schedules, token refresh, X liked autopost queue, latest run, scheduled count, and next scheduled time.
6. For the Social Poster Linear poller, inspect LaunchAgent state plus stdout/stderr. Treat clean stdout as current state and old stderr as stale unless timestamps or recent failures prove otherwise.

## Medium article quality addendum

Do not mutate Medium from this digest. This is a read-only audit.

For article packages under `social-poster/data/article-workspace/articles/`:

- Compare Medium-visible or local `article-medium.md` H1/subtitle against approved package metadata in `workflow.json`, `version.json`, and latest title evals.
- Flag any title/subtitle mismatch explicitly with slug, Medium edit URL or public preview URL if known, current title, proposed/approved title, and next action.
- Flag weak title gates:
  - soft metaphor-only or generic poetic title;
  - missing `evals/title-vN.json` naming convention, even if a legacy title eval exists under another name;
  - translated-original-title policy needs review;
  - workflow reopened by Max review.
- If latest Medium cron is blocked by missing approved visible GStack/Chrome-for-Testing Medium UI, report it as a blocker and preserve the rule: no Medium API/CDP/DOM/browser fallback unless Max explicitly approves it in a future run.

## Output style

Keep the digest short, source-backed, and action-oriented. Include exact commands or paths only when they help Max follow up.

Use `DONE_WITH_CONCERNS` when the digest completes but finds active blockers, stale queues, auth issues, schedule collisions, or offline hosts.
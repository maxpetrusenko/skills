# Read-only daily project value scans

Use this pattern when Max says things like “try to use OpenSEO for our projects,” “add a daily task,” “add value,” or asks for recurring project-discovery/report jobs.

## Default shape

Create a recurring cron job that is:

- **Read-only by default**: no commits, deploys, API mutations, PRs, issues, or website edits unless explicitly requested.
- **Self-contained**: prompt includes target repo/project discovery rules, environment checks, reporting format, and safety rails.
- **Report-focused**: deliver a compact daily finding: what was scanned, highest-leverage opportunity, blocked credentials, and next safe action.
- **Destination-aware**: if Max says “report here,” use `deliver=origin`/current conversation unless he names a different channel; otherwise avoid noisy per-cycle updates.
- **Task-handoff aware**: if Max says “Next task” after asking for a daily/background value scan, finish the loop immediately: create/verify the cron job, report job name/schedule/destination in one short message, then stop. Do not pivot into unrelated active project work or produce a long audit inline.
- **Verifiable**: first run or setup probe checks the tool exists, repo exists, and required credentials are present before claiming the scan works.

## Preflight checklist

Before scheduling:

1. Find the project/repo path or host. Do not assume cwd.
2. Check the proposed tool is installed/resolvable on the execution host. For OpenSEO specifically, check both package availability (`npx/openseo --version`) and any locally cloned agent-tool repo before deciding how the job should invoke it.
3. Check required credentials/env vars if the tool needs paid APIs.
4. If credentials are missing, still schedule a reduced scan if useful, but report the credential gap explicitly.
5. Use an off-collision minute and list/verify the job after creation.

## Prompt safety rails

Include these clauses in the cron prompt:

- “Read-only scan only. Do not commit, push, deploy, create issues, or mutate external services.”
- “If credentials are missing, report the missing env var and run whatever local/static checks remain.”
- “Prefer one high-confidence useful recommendation over a long generic audit.”
- “Deliver here only when there is a useful finding, blocker, or concise daily summary Max asked for.”

## Useful report shape

```text
OpenSEO daily project scan — YYYY-MM-DD
- Target: <repo/project>
- Tooling: <available/missing>
- Best opportunity: <specific page/query/technical fix>
- Evidence: <short citation/log/path>
- Safe next action: <one action, no mutation unless asked>
- Blockers: <missing credentials/auth, if any>
```

## Pitfalls

- Do not schedule a job that silently depends on missing credentials.
- Do not turn a scan into implementation work without explicit permission.
- Do not bury “no DATAFORSEO_API_KEY” or similar in logs; surface it in the first report.
- Do not make Max interpret a raw SEO dump. Compress to one or two useful moves.

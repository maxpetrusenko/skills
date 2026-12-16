# Social Poster schedule enable + manual run notes

Session: 2026-05-06, social-poster production/local schedule restart.

## Why this matters

When Social Poster looks healthy but no posts are firing, the problem can be schedule registration, not publisher auth. Production `/api/health` exposes the key state:

- `schedules.dbEnabledCount`
- `schedules.runtimeRegisteredCount`
- `schedules.runtimeRegisteredScheduleIds`
- `schedules.drift`

A valid app with `dbEnabledCount: 0` and `runtimeRegisteredCount: 0` will never fire cron jobs.

## Safe sequence

1. Inspect schedules before changing anything.
2. Back up the SQLite DB before local manual runs or server schedule changes.
3. For local test runs, assume `runScheduleJob(schedule, "manual")` is a real public write unless the runner has an explicit dry-run path. The 2026-05-06 local run of `post-x-linkedin-11am` posted publicly to X and LinkedIn.
4. On production, enable exactly the requested schedule and disable/leave disabled all others unless Max explicitly asks for more.
5. Verify both DB and runtime registration via `/api/health` after the DB update/reconcile.
6. Read back public posts after manual runs using platform-specific verification (`bird read` for X; HTTP/browser sanity for LinkedIn if authenticated readback is unavailable).
7. Update `docs/tasks.md` with exact IDs, backup paths, run IDs, post IDs, and URLs.

## Commands/patterns from the working run

Local DB backup:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/social-poster
mkdir -p data/backups
cp data/social-poster.db data/backups/social-poster-local-before-manual-schedule-$(date +%Y%m%dT%H%M%S).db
```

Local manual run required a `server-only` shim when importing server modules through `tsx` outside Next:

```bash
cat >/tmp/social-poster-server-shim.cjs <<'EOF'
const Module = require('module');
const path = require('path');
const projectRoot = '/Users/maxpetrusenko/Desktop/Projects/social-poster';
const originalLoad = Module._load;
Module._load = function(request, parent, isMain) {
  if (request === 'server-only') return {};
  if (request.startsWith('@/')) return originalLoad.call(this, path.join(projectRoot, 'src', request.slice(2)), parent, isMain);
  return originalLoad.call(this, request, parent, isMain);
};
EOF
NODE_OPTIONS='-r /tmp/social-poster-server-shim.cjs' npx tsx -e '/* import db + runScheduleJob here */'
```

Production one-schedule enable used the Coolify container SQLite DB (`/data/social-poster.db`) and then `/api/health` verification. Do not hardcode container IDs in reusable automation; discover them first with Docker/Coolify labels or `docker ps`.

## Concrete 2026-05-06 facts

Local manual run:

- schedule: `post-x-linkedin-11am`
- run: `36b0d970-4f8b-4033-9d7d-6974fc632fda`
- post: `5a2cd7d2-0a5e-41e2-8a66-5c5e689af632`
- X: `https://x.com/i/status/2052061686702428645`
- LinkedIn: `https://www.linkedin.com/feed/update/urn:li:share:7457827383212093440/`

Production state after enabling one schedule:

- enabled schedule: `post-x-linkedin-11am`
- cron: `0 15 * * *` (scheduler timezone is UTC in `src/lib/timezone.ts`)
- `/api/health`: `dbEnabledCount: 1`, `runtimeRegisteredCount: 1`, `runtimeRegisteredScheduleIds: ["post-x-linkedin-11am"]`, `drift: 0`
- production backup: `/data/backups/social-poster-before-enable-one-schedule-20260506T182456Z.db`

## Pitfalls

- “Run 1 schedule locally” can sound harmless but can still publish. Treat it as side-effecting unless dry-run is proven in code.
- A failed post-run introspection snippet does not mean the schedule failed; check `pipeline_runs`/`post_targets` directly with SQLite.
- `bird read ... --json | python ...` can fail if the pipe is consumed incorrectly; first inspect raw `bird read` output when parsing fails.
- LinkedIn unauthenticated HTTP may redirect to signup while the post URL is still valid; do not treat that redirect alone as publish failure.

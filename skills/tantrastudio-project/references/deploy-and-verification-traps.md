# Deploy + verification traps (verified against committed files, not inferred)

Each of these wasted real time or produced a false claim. Check here before diagnosing a
"failed deploy" or claiming a route is live.

## 1. A push to main does NOT deploy via `fast-coolify-deploy.yml`

The push path is **`build-push-image.yml`** ("Build & Push Image (off-VPS)"): it builds on a
GitHub-hosted runner, publishes to GHCR, pre-pulls the image on the host, then triggers Coolify,
which PULLS — nothing is built on the VPS.

`fast-coolify-deploy.yml`'s `deploy` job is **`workflow_dispatch`-only**, so on a push it shows
`completed/skipped`. **That is by design, not a failure to investigate.** Its `gates`/`e2e`/`browser`
jobs still run. Do not "fix" the skip, and do not conclude the deploy is broken because of it.

Both workflows deliberately avoid a workflow-level `concurrency` group with cancel-in-progress
(it would kill a dispatched deploy); only the gate jobs carry per-job groups.

Build takes ~3-8 min on the overcommitted Contabo box; a deploy can also fail once and succeed on
`gh run rerun --failed`. Verify the deployment row / container image carries the NEW sha before
believing anything shipped.

## 2. An external HTTP check can NEVER prove an `/api/admin/*` route is registered

An anonymous request to **any** path under `/api/admin/*` returns `403 {"error":"forbidden"}`
**whether or not the route exists**, because the auth gate runs BEFORE routing. A known-registered
admin route behaves identically, so a "control" path also returns 403. Therefore:

- a 403 proves nothing about registration;
- there is no discriminating 404 control from outside.

Valid proofs, in order of strength:
1. the built route present in the DEPLOYED container:
   `sudo docker exec <id> sh -c 'find / -maxdepth 6 -type d -path "*admin/course*"'`
2. the registration text in the deployed `server.js` (grep for the path and the imported handler);
3. a local harness with auth configured (there a 404 control IS meaningful);
4. never a bare production curl status code.

Check the running container's image tag FIRST — if it predates your merge, every check below is
measuring stale code.

## 3. Never merge onto the repo's main working tree

The main working tree can hold a very large unrelated dirty change (observed: 801 files, ~169k
deleted lines, including `.github/workflows/fast-coolify-deploy.yml` rewritten with 252 deletions).
Merging aborts or entangles your work with unknown in-flight changes.

**Always integrate in a fresh worktree off `origin/main`**, and if the tree is dirty, report it to
Max rather than cleaning it.

## 4. Tracked `.pyc` dirtied every tree and aborted every rebase

`scripts/reply-checker/__pycache__/*.pyc` was tracked while `pnpm test` rewrites it, so every test
run left a dirty tree and every rebase in a worktree aborted. Untrack + gitignore
(`__pycache__/`, `*.pyc`). Generalise: a tracked generated artifact will do this again.

## 5. Verification gates that actually catch regressions here

- `library-view.tsx` / `members-client.tsx` UI claims need a **rect-measuring** browser assertion.
  Existence-only assertions let a missing play affordance ship: the thumb-target test's selector
  list contained no `.ts-lcard`, so nothing failed when cards lost their control.
- Spec values written into a plan but never applied are a recurring failure mode — the play-glyph
  overlap fix (`padding-bottom:52px`) was specced and never applied, so the glyph overlapped
  subject labels on every typographic card until a rect comparison caught it.
- Prove a detector works by restoring the regression in a scratch copy and watching the test fail
  (mutation-test), then revert. A test existing is not evidence that it detects anything.

## 6. Disk exhaustion kills lanes and is not an agent failure

A subagent can die with "session storage could not be written" — that is the HOST DISK being full
(state DB write fails), not the agent. Check `df -h` first, then `~/.Trash`.

`pnpm` hardlinks `node_modules` into a global store, so deleting worktree `node_modules` frees far
less than it appears; prune the store (`pnpm store prune`) instead.

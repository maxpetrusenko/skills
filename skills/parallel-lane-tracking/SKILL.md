---
name: parallel-lane-tracking
description: Use when many parallel lanes are in flight in one repo.
---

# Parallel lane tracking

With many lanes in flight, never answer "is this done / live / merged?" from memory.
Read state. Four questions, each with exactly one source of truth:

| question | source | never use |
|---|---|---|
| is it pushed? | `git ls-remote origin refs/heads/<b>` | local reflog, memory |
| is it IN main? | `git merge-base --is-ancestor <sha> origin/main` | a remote branch ref, or the branch NAME |
| is it LIVE? | the running container's image tag (`docker ps`) | "I pushed it", or main's HEAD |
| is work at risk? | `git status --porcelain` in EVERY worktree | whether you remember committing |

TantraStudio has `scripts/lane-ledger.sh` for the whole picture at once.

## Traps that have actually produced wrong answers

- **Never chain `git worktree add` with `&&` into a later `git` command.** `git worktree add
  <path> <branch>` FAILS when that branch is already checked out in another worktree
  (`fatal: '<branch>' is already used by worktree at ...`) — and if the chain is
  `cd repo && git worktree add … | tail && cd <new-path> && git merge …`, the failed `cd`
  leaves the shell in the ORIGINAL repo, so the merge runs on whatever branch that checkout
  has. Verified 2026-09-17: an octopus merge of two lane branches landed on the main
  checkout's unrelated branch, silently mixing two features into it. Build the release
  worktree with a NEW branch name (`git worktree add -b release/<name> <path> <base>`) and
  assert the cwd before any merge: `git rev-parse --show-toplevel` plus `git branch --show-current`.
- **A second agent can re-run the merge under you and wipe uncommitted conflict resolutions.**
  A resolved merge is UNCOMMITTED, so any other actor that runs `git merge --abort` (reflog shows
  `reset: moving to HEAD`) and then `git merge <main>` again rewrites the conflicted paths back to
  pristine markers and drops every resolution — plus the merge's own auto-merged files, so an
  edited pinned test comes back as the merge result. Symptoms seen: the same 4 paths listed as `UU`
  again, marker greps back to the original line numbers, a later `git merge` no longer "already up
  to date". Rules: `cp` each resolved file to /tmp as you finish it, re-grep
  `^(<<<<<<<|=======|>>>>>>>)` in the WHOLE tree immediately before `git add`, and commit the merge
  BEFORE running the full gate (lint/typecheck/test/build) instead of after — a 5-minute gate is
  long enough to lose the work twice.
- **Resolve a merge against the CURRENT main, not the one you started with.** A sibling lane can
  land a PR mid-merge (here #77 rewrote the same file's legacy data while #79 touched the same
  admin components); re-read `MERGE_HEAD` and diff the incoming commits' file lists against your
  conflicted paths before trusting a resolution drafted against the older tip.
- **Undoing such a merge: `reset --soft` + restore the merged paths — never `reset --hard`.**
  The main checkout usually carries unrelated uncommitted work (34 dirty files in the case
  above), so `--hard` destroys it. Capture `git diff --name-status <pre-merge-sha> <merge-sha>`
  first, `reset --soft` to the pre-merge SHA, `git reset` to unstage, then for each path:
  delete merge-added files, `git checkout <pre-merge-sha> -- <path>` for modified ones. A
  merge aborts rather than overwriting locally-modified paths, so the paths it touched were
  clean beforehand and restoring them cannot lose work.
- **A lane's test that asserts the ABSENCE of a not-yet-merged module goes silently stale.**
  Integration branch carried a test whose own comment said "Lane 2's subscriber-storage is not
  in this worktree yet", asserting `buildMailHeaders('list-welcome')` returns `{}`. Once the
  module landed the product correctly returned the RFC 8058 headers, and the test failed only
  when other spec files in the same worker set the env that makes the module usable — so it
  passed in isolation and failed in-suite, which reads like flakiness. Order-dependent
  pass/fail is the tell: assert the CONTRACT (transactional never carries list headers;
  marketing carries the exact RFC 8058 pair when a key is configured, nothing when it is
  not), and keep one deterministic sandbox test for the positive path.
- **Re-run a lane's own tests plus the whole suite before believing "N tests green".**
  A green self-report can be a spec-only run; the same spec inside the directory fails.

## Lane worktree harness (Next.js/turbopack repos) — verified 2026-09-17

- **A `node_modules` SYMLINK cannot run `next dev`/`next build` under turbopack:**
  `TurbopackInternalError: Symlink [project]/node_modules is invalid, it points out of the
  filesystem root`. Lane worktrees need a real dir: `cp -Rc <main>/node_modules <worktree>/node_modules`
  (APFS clone, ~5s for 495M, near-zero extra disk). Only then do e2e specs have a server.
- **Symlinked node_modules was right for the test runner and wrong for the dev server:** the
  Playwright config import resolves through the root link, so removing it breaks the CLI with
  `MODULE_NOT_FOUND` in `playwright.config.ts`. Clone BOTH levels (`<wt>/node_modules` and
  `<wt>/<app>/node_modules`) and both work.
- **Hunt `node_modules/node_modules` self-symlinks after a lane ran `ln -sfn` from the wrong cwd:**
  one such link in the MAIN checkout made every route 500 in dev with
  `Symlink [project]/node_modules/node_modules is invalid`, and any `cp -Rc` clone copies it
  faithfully. Symptom that points at it: app 500s on `/` while the suite reports instant failures.
- **Missing browser binaries look like flaky e2e specs.** `Executable doesn't exist at
  .../chromium_headless_shell-<n>` makes launch fail in ~1ms; fix with
  `npx playwright install chromium`. A run that flips between "105 passed" and "3 failed" is
  usually the harness, not the product — prove it by running the SAME specs on a clean
  `origin/main` worktree before blaming the lane's diff.
- **Stale-copy e2e specs fail forever and hide regressions.** Assertions pinned to copy the site
  no longer renders (e.g. a hero string that exists nowhere on the live site) fail on `main` too;
  fix the assertion against the rendered page (`curl` the dev server) rather than deleting the test.
- **`origin/<branch>` is the wrong check for "is it merged".** When a lane ships with
  `git push origin HEAD:main`, no remote branch ref is created, so an ancestry check
  against `origin/<branch>` reports "not merged" for work that IS merged. Track the
  SHA. Rebase flips the same check the other way: a rebased branch reports "NO" even
  when its content is in main — confirm content with `git ls-tree origin/main`.
- **Always `git fetch` before reading any ref.** A stale local `main` (232 commits
  behind) caused a whole review to declare a design's premises false. Use `origin/`.
- **main != live.** main can lead the deployed image. The image tag is the truth.
- **Long verification before the first commit loses work.** A lane that re-ran a
  10-minute browser suite burned a 30-minute budget and timed out with 16 modified
  files UNCOMMITTED. Rule: commit and push before long verification, then verify.
- **Identify the deploy workflow by its JOB names, not its workflow name.** Here
  `fast-coolify-deploy.yml` gates its deploy job on `workflow_dispatch`, so on a push
  it is SKIPPED by design; the real deploy is in `build-push-image.yml`
  (`build-push` then `deploy`). Watching the wrong one waits forever for a job that
  will never run.
- **A stale local dev server is not stale code.** `node server.js` serves a prebuilt
  `.next` and does not hot-reload; an old checkout plus a running process shows
  neither new files nor new deploys. Needs `pnpm build` AND a restart.

## Verify by probe, not by reading

Reading code tells you what SHOULD happen. Assert the observable: HTTP status and
`Location` for routing, and the **raw response body including the RSC flight payload**
for anything that could leak server-fetched data (a `view-source` leak is invisible in
the DOM). Always include a **positive control** — prove the canary IS reachable for an
authorized role, or a clean grep proves nothing.

## Hygiene

Prune merged worktrees and branches; uncommitted sprawl across 20+ worktrees is the
real loss risk, not deleted branches. Keep bytecode out of git (`__pycache__`) — a
tracked `.pyc` repeatedly churned and blocked rebases.

# TantraStudio dev workflow (isolated worktree -> build -> ship)

Parallel agents run against this repo, so never edit the shared main checkout for a feature slice. Use a worktree off `origin/main`.

## Isolated worktree

```sh
git -C <repo> worktree add /tmp/<name> -b <branch> origin/main
cd /tmp/<name>
```

## Install deps in the worktree (do NOT symlink node_modules)

- Symlinking the main checkout's `node_modules` works for `tsc --noEmit` but the Next/Turbopack **build** fails: `Symlink [project]/node_modules is invalid, it points out of the filesystem root`.
- Install real deps instead (fast when the pnpm store is warm):

```sh
pnpm install --frozen-lockfile --prefer-offline
npx tsc --noEmit      # types
npx next build        # real compile proof
```

- `node_modules` and `.next` are gitignored; leave them out of the commit.
- A few unit tests import deps (`drizzle-orm`) that only exist after install — failures there are missing-deps, not regressions.

## Verify a delegated code slice

- A subagent told to work in `/tmp/<worktree>` can silently edit the **shared main checkout** instead, mixing your change with other agents' edits.
- Check BOTH trees after the child returns: `git -C /tmp/<name> status --short` and `git -C <main-repo> status --short`. If the child wrote to the shared tree, do NOT commit it; copy your new files into the clean worktree and re-apply your hunks to existing files, then confirm `git diff --stat` is exactly your file set.

## Ship

- Confirm the worktree branch is a fast-forward child of `origin/main`, then push straight to main: `git push origin HEAD:main`.
- Deploy via the Coolify API (see `tantrastudio-app` → `references/course-flow.md`); verify the new container runs the expected commit image tag and `/api/status` is healthy.

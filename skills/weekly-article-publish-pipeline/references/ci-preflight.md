# CI-preflight: find every file the gate is missing, in one pass

Burning a GitHub Actions run to discover that CI is missing a file is slow (each cycle is minutes). Simulate the clean checkout locally and run the gate there so you enumerate every missing module/export/resource before you push.

## Why local green is not CI green

The CI job checks out the branch fresh and runs in an isolated container. Any file that is untracked, or is a *modified-but-uncommitted* copy of a tracked file, exists in your working tree and not in the checkout. Three failure classes:

| Symptom on CI | Root cause | What to commit |
| --- | --- | --- |
| `ENOENT: no such file ... fixtures/<name>.json` | test reads a fixture that was never tracked | the fixture file (and confirm it is not gitignored) |
| `TS2307: Cannot find module '@/lib/...'` | an imported module is untracked | the module file |
| `TS2305: Module has no exported member` | the module is tracked but a helper it imports was edited in the working tree and not committed | the helper's committed update |

## The recipe

Run in the repo, from a working tree that has `node_modules` and the candidate files:

```sh
branch=<the branch tip you are about to push>
git worktree add --detach /tmp/<name>-clean "$branch"
# Symlink node_modules so you skip `npm ci`; tsc only needs package .d.ts files.
# This still works even when a native module (e.g. better-sqlite3) has a local ABI mismatch,
# because tsc does not load native binaries.
ln -s "$PWD/node_modules" /tmp/<name>-clean/node_modules

cd /tmp/<name>-clean
# Use the SAME gate the workflow runs (tsc --noEmit with the repo's typecheck project, eslint, etc.)
npx tsc --noEmit --project tsconfig.typecheck.json
# -> prints EVERY TS2307/TS2305/TS7031 error at once; that is the full missing set
```

## Iterate to the complete closure

`tsc` is recursive: committing one missing file can expose a new import in it. Do not push-per-fix. Loop locally until the clean worktree is green:

```sh
# for each error, stage the working-tree source of the offending import into the worktree
# (i.e. copy it into /tmp/<name>-clean, then) re-run the same gate:
cp src/lib/<candidate>.ts /tmp/<name>-clean/src/lib/<candidate>.ts
cd /tmp/<name>-clean && npx tsc --noEmit --project tsconfig.typecheck.json
# repeat until zero errors; that set of files is exactly what must be committed together
```

Then commit that whole set as one change (or a small chain) and push; the gate now passes on the first real run.

## Pitfalls

- Copying the candidate file in and re-running is the actual win: it predicts the *next* CI failure without submitting a run.
- Use the repo's dedicated typecheck command (e.g. `tsconfig.typecheck.json`), not a bare `tsc` that may surface unrelated stale diagnostics.
- Confirm `git ls-files <path>` on each file you commit; a file present on disk that `git status` does not show as staged is not going to CI.
- For a repo with a large dirty working tree, advance `main` without checking it out by fast-forwarding the branch ref: `git push origin <branch>:main` (only when `git merge-base --is-ancestor origin/main <branch>` is true); this leaves unrelated dirty files untouched.

# Landing your change on a shared repo another session has dirty

## When

The working tree carries another session's uncommitted work — modified shared files, untracked specs, other agents' worktrees under `/tmp/ts-*`. You need your change on `main` without sweeping their WIP and without colliding with them.

## Recipe

1. **Separate yours from theirs.** `git diff --stat -- <shared files>`, then read the diff and grep it for your own markers (your import names, route paths, module names). A shared file carrying BOTH your hunks and theirs must be re-applied hunk-by-hunk — it cannot be copied wholesale.
2. **Clean worktree off the remote.**
   ```
   git fetch origin
   git worktree add -b <branch> /tmp/<wt> origin/main
   cp -al <repo>/node_modules /tmp/<wt>/node_modules
   ```
   `cp -al` hardlinks the dep tree: fast, disk-cheap. A symlink breaks Turbopack/Next (target outside the project root) and the server will not boot.
3. **Bring the change in deliberately.**
   - New files → copy in.
   - Shared files → patch ONLY your hunks, against origin/main's version.
   - Never copy a dirty file wholesale and never `git add -A`: that is exactly how another session's WIP gets committed under your name.
4. **Confirm the worktree diff is only yours.** `git diff --stat` and `git status --short` inside the worktree.
5. **Test in the worktree.** That is the point — it is committed code, not the dirty tree.
6. **Commit and push to main via the branch.**
   ```
   git add <explicit paths>
   git commit -m "<type>(<scope>): <what>"
   git push origin <branch>:main
   ```
   Parallel sessions push too, so the push is often rejected: `git fetch origin && git rebase origin/main`, then push again. The commit survives locally and on the branch ref, so nothing is lost.
7. **Verify and clean up.** `git fetch origin -q && git log --oneline origin/main -3` to prove your commit is on the remote, then `git worktree remove --force /tmp/<wt>`. Remove only your own worktree — other `/tmp/ts-*` trees belong to other sessions.

## Pitfalls

- **Never `git reset --hard` or `git checkout -- <path>` in the shared tree.** It destroys another session's uncommitted work, and for them it is unrecoverable. A `reset --mixed` at worst un-stages; anything harder is off-limits.
- **Another session's WIP is not a blocker — it only constrains how you copy.** A file they have modified is still fixable: do it in the worktree's committed copy.
- **Land via the worktree branch, not by editing the shared tree's index.** `git push origin <branch>:main` keeps your work on a branch ref as a durable backup if the push is refused.
- **Don't trust the summary that a worker pushed.** Re-run `git log --oneline origin/main` yourself; a rebase or a parallel push can leave your commit somewhere other than where the report implies.
- **A local branch or `main` reporting "N commits ahead" may be ALREADY-PUBLISHED content, not work to preserve or push.** Never resolve that drift by pushing it (you would re-publish under your own name what a squash already carried) and never by discarding it. Compare CONTENT, not counts: `git merge-base HEAD origin/main`, `git log --oneline origin/main..HEAD`, then for each path those commits touch diff the object ids — `git hash-object <path>` against `git rev-parse origin/main:<path>`. Identical blobs mean the remote already has it and the local commits are duplicates to leave alone. Name who introduced the path upstream with `git log --oneline --diff-filter=A origin/main -- <path>`; a squash-merged PR is the usual answer, and if YOUR earlier branch was cut from that stale local `main`, that is exactly how a sibling lane's commits end up inside your PR. Leave the other session's commits and untracked files alone and report them instead of tidying them.
- **Write commit messages to a FILE and commit with `-F`.** A multi-line message assembled inline in a shell command inside a tool call (`git commit -m "line one\nline two"`) word-splits or terminates at the first embedded quote and commits NOTHING — and the following `git push` cheerfully pushes the branch with no commit on it, so every later step reads as if the work landed. Compose the message with the file-writing tool and `git commit -F <file>`, then assert `git log -1 --format='%h %s'` shows the commit you meant before pushing.

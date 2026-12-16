# Preserve uncommitted work on a branch, then revert current branch

Use when Max asks to “stash the changes on some branch and revert everything” or similar.

Preferred pattern:

1. Inspect first:

```bash
git status --short --branch
git branch --show-current
git rev-parse --short HEAD
```

2. Create a local WIP snapshot branch from the dirty worktree:

```bash
ts=$(date +%Y%m%d-%H%M%S)
backup_branch="wip/revert-snapshot-$ts"
git switch -c "$backup_branch"
```

3. Stage and commit the useful repo changes. Exclude bulky scratch directories unless the user explicitly wants them in git:

```bash
git add -A -- . ':(exclude).hermes'
git commit --no-verify -m "chore: preserve pre-revert snapshot"
```

4. Move bulky local artifacts outside the repo rather than bloating WIP history:

```bash
backup_root="/path/to/project/local-backups"
mkdir -p "$backup_root"
[ -d .hermes ] && mv .hermes "$backup_root/hermes-$ts"
```

5. Return to the original branch and restore it exactly:

```bash
git switch <original-branch>
git reset --hard HEAD
git clean -fd
```

6. Verify:

```bash
git status --short --branch
git log --oneline --decorate -1 "$backup_branch"
du -sh "$backup_root/hermes-$ts" 2>/dev/null || true
git diff --name-only <original-branch>.."$backup_branch" | wc -l
```

Notes:
- This is different from `git stash`: it leaves a named branch and commit that can be inspected, cherry-picked, or diffed later.
- Do not push the WIP branch unless the user asks.
- If untracked files are huge, separate “source changes” from “scratch/evidence artifacts” before committing.
- `reset --hard` and `clean -fd` are destructive; only run them when the user has explicitly asked to revert/clean everything.

# Verifying PR diff stats when `gh pr view` lies

`gh pr view <N> --json additions,deletions,changedFiles` and `gh pr view <N>` in the terminal can return **stale or zeroed-out stats** for PRs with very large diffs (thousands of files, millions of lines). This is because GitHub computes the diff stats per-PR with a background job that can be slow to finish — especially for repos the user has not visited in a while.

Concrete example (2026-06-17):
- PR: `agent-persona/agent-personas-project#11`
- `gh pr view 11 --json additions,changedFiles` reported `+0/-0, 0 files`
- Actual diff (verified via local worktree): `20188 files changed, 3542167 insertions(+)`
- 20,066 of those files were `.jsonl` (benchmark run output)

## Why this happens
- GitHub's per-PR diff cache keys on `(base_sha, head_sha)` and recomputes on push
- For very large diffs, the recompute is async — the `pulls/{n}` REST endpoint can return zeroed `additions/deletions/changed_files` until the cache job completes
- The `pulls/{n}/files` endpoint paginates per-file and is more reliable, but still slow on huge diffs

## How to detect
```bash
# Quick sanity check
gh pr view <N> --json additions,changedFiles
# If it reports 0/0 and the PR is older than 1d and you have local checkout, verify:
git fetch origin pull/<N>/head:pr<N>
git diff origin/<baseRefName>...pr<N> --shortstat
```

## How to verify
```bash
# Use the files API — it lists actual changed files (more reliable)
gh api /repos/{owner}/{repo}/pulls/{N}/files?per_page=100 --jq '. | length'   # file count
gh api /repos/{owner}/{repo}/pulls/{N}/files?per_page=100 --jq '[.[] | .additions] | add'  # total +
```

Or fetch the PR ref into a local clone / worktree and use `git diff` directly — that's authoritative.

## What to do when stats are wrong
- Don't trust `gh pr view` for size decisions
- If actual diff is huge, classify as "unreviewable, recommend split or close-and-recreate"
- If actual diff is small, treat as a normal PR (the cache was just stale)

## Authoritative verification recipe
```bash
# 1. Get the real base and head refs
gh pr view <N> --repo {owner}/{repo} --json headRefName,baseRefName

# 2. Fetch the head ref
git fetch origin pull/<N>/head:pr<N> --no-tags

# 3. Diff
git diff origin/<baseRefName>...pr<N> --shortstat
git diff origin/<baseRefName>...pr<N> --numstat | awk '$3 ~ /\.py$/ {a+=$1; b+=$2; n+=1} END {print n, "py files, +" a, "-" b}'
```

The `--numstat` output is per-file in `additions\tdeletions\tpath` format and never truncates. Use it for accurate LOC counts.

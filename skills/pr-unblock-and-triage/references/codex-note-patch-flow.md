# Patching codex-bot inline review notes

## Why this needs its own flow

For external / fork / squash-merged PRs, the PR head ref is a single commit on a branch that does NOT share history with the repo's `main`. You cannot `git checkout main -- <file>` to get the file's current content; the file may not exist on main at all (it was added in the PR). Trying to read the file from the main-less local clone gives a 404.

## Recipe

```bash
# 1. Fresh clone of the upstream repo (NOT Max's local working copy)
git clone https://github.com/<owner>/<repo>.git /tmp/<repo>-pr<n>
cd /tmp/<repo>-pr<n>

# 2. Fetch the PR head as a local ref named pr<n>
git fetch origin pull/<n>/head:pr<n>

# 3. Check out the PR ref so the working tree reflects the PR state
git checkout pr<n>

# 4. (If the branch is a fork with no shared history, you may need:)
#    git config user.email "<max>@<domain>"
#    git config user.name "Max Petrusenko"
#    # The checkout above may already work; if git complains about unrelated
#    # histories, this is a sign it's a fork — proceed, git allows it for
#    # a single-commit PR ref.
```

## Applying a codex-note fix

For each codex inline comment, fetch the full body with file:line context:

```bash
gh api /repos/<owner>/<repo>/pulls/<n>/comments \
  --jq '.[] | select(.user.login | test("codex|chatgpt|greptile|dependabot"; "i")) | {path, line, body}'
```

Note: codex sometimes leaves badge-prefixed bodies like `**<sub><sub>![P1 Badge]...</sub></sub>  Title**\n\nDescription`. Strip the markdown prefix and any pipe-truncated summary to read the actual finding.

For each finding:
1. Read the actual code at `path:line` in the checked-out PR ref
2. Decide: real bug / wrong premise / out of scope
3. If real bug, edit the file with `patch` (the file tool)
4. Run `python3 -m py_compile <file>` to syntax-check
5. Commit: `git add -A && git commit -m "fix(<area>): <one-liner referencing codex P{0,1,2} finding>"`
6. Save the diff: `git diff HEAD~1 > /tmp/pr_status/<id>-<short-desc>.patch`

## Hand-back (do NOT push)

Hand Max back:
- Path to the working clone (e.g. `/tmp/personas-pipeline-pr109/`)
- Path to the patch file
- The exact `git push` command for him to run after review:
  ```bash
  cd /tmp/<repo>-pr<n> && git push --force-with-lease origin HEAD:<branch-name>
  ```
  Where `<branch-name>` is from `gh pr view <n> --json headRefName -q .headRefName`.

## Verifying the patch applies cleanly

Before handing back, sanity-check on a SECOND fresh clone:
```bash
git clone https://github.com/<owner>/<repo>.git /tmp/<repo>-verify
cd /tmp/<repo>-verify
git fetch origin pull/<n>/head:pr<n>
git checkout pr<n>
git apply --check /tmp/pr_status/<id>.patch && echo "OK"
```

If `git apply --check` fails (anchor drifted, line numbers shifted, file moved), the patch is stale — re-generate it from the current working clone.

## Pitfalls

- **Patch anchors from earlier in the conversation can drift.** If you wrote the patch 2 turns ago and then ran other commands that touched the file, regenerate.
- **Multiple `old_string` matches.** `patch` will refuse if an anchor is ambiguous. Add more surrounding context to make it unique.
- **Empty patch output** means you tried to diff AFTER `git checkout` overwrote your edits. Save the patch as a string BEFORE you check out a different branch. Better: keep the original content in a side directory and diff against that.
- **The PR base is not always `main`.** Check `gh pr view <n> --json baseRefName` and rebase/patch-test against the right base.

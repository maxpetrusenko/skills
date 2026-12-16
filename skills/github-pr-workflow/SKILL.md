---
name: github-pr-workflow
description: "GitHub PR lifecycle: branch, commit, open, CI, merge."
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [GitHub, Pull-Requests, CI/CD, Git, Automation, Merge]
    related_skills: [github-auth, github-code-review]
---

# GitHub Pull Request Workflow

Complete guide for managing the PR lifecycle. Each section shows the `gh` way first, then the `git` + `curl` fallback for machines without `gh`.

## Prerequisites

- Authenticated with GitHub (see `github-auth` skill)
- Inside a git repository with a GitHub remote

### Quick Auth Detection

```bash
# Determine which method to use throughout this workflow
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH="gh"
else
  AUTH="git"
  # Ensure we have a token for API calls
  if [ -z "$GITHUB_TOKEN" ]; then
    if [ -f ~/.hermes/.env ] && grep -q "^GITHUB_TOKEN=" ~/.hermes/.env; then
      GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" ~/.hermes/.env | head -1 | cut -d= -f2 | tr -d '\n\r')
    elif grep -q "github.com" ~/.git-credentials 2>/dev/null; then
      GITHUB_TOKEN=$(grep "github.com" ~/.git-credentials 2>/dev/null | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|')
    fi
  fi
fi
echo "Using: $AUTH"
```

### Extracting Owner/Repo from the Git Remote

Many `curl` commands need `owner/repo`. Extract it from the git remote:

```bash
# Works for both HTTPS and SSH remote URLs
REMOTE_URL=$(git remote get-url origin)
OWNER_REPO=$(echo "$REMOTE_URL" | sed -E 's|.*github\.com[:/]||; s|\.git$||')
OWNER=$(echo "$OWNER_REPO" | cut -d/ -f1)
REPO=$(echo "$OWNER_REPO" | cut -d/ -f2)
echo "Owner: $OWNER, Repo: $REPO"
```

---

## 1. Branch Creation

This part is pure `git` — identical either way:

```bash
# Make sure you're up to date
git fetch origin
git checkout main && git pull origin main

# Create and switch to a new branch
git checkout -b feat/add-user-authentication
```

Branch naming conventions:
- `feat/description` — new features
- `fix/description` — bug fixes
- `refactor/description` — code restructuring
- `docs/description` — documentation
- `ci/description` — CI/CD changes

## 2. Preserve Dirty Work Before Reverting

When Max asks to “stash changes on some branch and revert everything,” prefer a named local WIP branch + commit over `git stash`: create `wip/revert-snapshot-<timestamp>`, commit useful tracked/untracked source changes there, move bulky scratch artifacts such as `.hermes/` to a local backup directory outside the repo, switch back to the original branch, then `git reset --hard HEAD` and `git clean -fd`. Verify the original branch is clean and report the WIP branch, commit SHA, and artifact backup path. Do not push unless asked.

See `references/preserve-and-revert-uncommitted-work.md` for the exact command sequence and pitfalls.

## 3. Making Commits

Use the agent's file tools (`write_file`, `patch`) to make changes, then commit:

```bash
# Stage specific files
git add src/auth.py src/models/user.py tests/test_auth.py

# Commit with a conventional commit message
git commit -m "feat: add JWT-based user authentication

- Add login/register endpoints
- Add User model with password hashing
- Add auth middleware for protected routes
- Add unit tests for auth flow"
```

Commit message format (Conventional Commits):
```
type(scope): short description

Longer explanation if needed. Wrap at 72 characters.
```

Types: `feat`, `fix`, `refactor`, `docs`, `test`, `ci`, `chore`, `perf`

### Staging in a shared or stale worktree

`git add <file>` stages the WHOLE file. In a checkout that carries unrelated uncommitted work, that silently smuggles another lane's changes into your feature commit — and in a stale checkout it can turn your five-line edit into a 500-line "new file". Check before staging:

```bash
git rev-list --count HEAD..origin/main     # how far behind is this checkout
git status --porcelain -- <files>          # ?? = untracked locally
git diff --numstat -- <files>              # added/deleted vs HEAD, per file
git ls-tree origin/main --name-only -- <files>   # does the file exist upstream?
```

Rules:

- **`??` locally but present on `origin/main` means do not commit it as a feature change.** The commit becomes a whole-file add of code you did not write; pushing it either duplicates or reverts that file. Restore a working fetch first, or keep the work as a patch until the tree is synced.
- **`--numstat` showing far more churn than your edit (hundreds of lines for a handful) means the file already carried someone else's uncommitted work.** Stage only the files that are solely yours, and preserve your hunks of the shared file as a standalone patch so the change is not lost when the tree is cleaned:
  ```bash
  git diff -U2 -- shared-file.js | awk '/^@@/{h=$0} /unique-marker/{keep=1} …'   # or filter hunks in python by a unique string you added
  ```
- **Report the stale base and the preserved patch path** (`/tmp/<name>.patch`, hunk count kept vs total) instead of quietly bundling unrelated changes. A feature branch built on a 700-commit-old tree is not reviewable until it is rebased; say so rather than opening the PR.
- Run the module's own syntax check and test file before committing (`node --check <file>`, `node --test tests/<area>.test.js`); the stale tree means CI will not catch it for you.

## 4. Pushing and Creating a PR

### Push the Branch (same either way)

```bash
git push -u origin HEAD
```

### Create the PR

**With gh:**

```bash
gh pr create \
  --title "feat: add JWT-based user authentication" \
  --body "## Summary
- Adds login and register API endpoints
- JWT token generation and validation

## Test Plan
- [ ] Unit tests pass

Closes #42"
```

Options: `--draft`, `--reviewer user1,user2`, `--label "enhancement"`, `--base develop`

**With git + curl:**

```bash
BRANCH=$(git branch --show-current)

curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github.v3+json" \
  https://api.github.com/repos/$OWNER/$REPO/pulls \
  -d "{
    \"title\": \"feat: add JWT-based user authentication\",
    \"body\": \"## Summary\nAdds login and register API endpoints.\n\nCloses #42\",
    \"head\": \"$BRANCH\",
    \"base\": \"main\"
  }"
```

The response JSON includes the PR `number` — save it for later commands.

To create as a draft, add `"draft": true` to the JSON body.

## 5. PR Hygiene Verification

Before reporting a PR as ready, verify GitHub's actual PR view, not just local git state:

```bash
gh pr view <PR> --repo <owner/repo> --json url,state,headRefName,baseRefName,commits,files \
  --jq '{url,state,head:.headRefName,base:.baseRefName,commits:[.commits[].oid],files:[.files[].path]}'
gh pr diff <PR> --repo <owner/repo> --name-only
```

Pitfalls:
- `gh repo clone` of a fork can add both `origin` and `upstream`; use `gh pr create --repo <owner/repo> --base <branch> --head <branch>` when GitHub guesses wrong.
- A branch may contain accidental extra commits from background jobs or stale remote refs. If the PR shows unrelated files, clean the branch before reporting. Prefer `git push --force-with-lease=<ref>:<expected_sha> origin HEAD:<branch>` so you do not overwrite unknown newer work.
- After a force-push, GitHub Actions may receive a `GITHUB_BEFORE` SHA that no longer exists in the shallow runner checkout and fail with `fatal: bad object <sha>`. If the diff is clean, push an empty retrigger commit (`git commit --allow-empty -m "chore: retrigger checks after branch cleanup" && git push`) and verify the new run succeeds.
- Always re-run `gh pr view`/`gh pr diff --name-only` after branch cleanup; GitHub's PR metadata can lag for a few seconds.
- **Stale `gh pr view` diff stats.** A PR with thousands of files can show `+0/-0` in `gh pr view` because GitHub's per-PR diff cache is slow to recompute for very large diffs (saw this on agent-persona/agent-personas-project#11 which actually contained 20,188 files / +3.5M LOC despite `gh pr view` reporting empty). Always cross-check with `git diff origin/<baseRefName>...HEAD --shortstat` from a local clone or worktree before concluding "empty PR." See `references/pr-stats-stale-cache.md` for the verification recipe.
- **Files-by-extension PR audit.** Run `git diff origin/<base>...HEAD --numstat | awk '{print $3}' | grep -oE "\.[a-z]+$" | sort | uniq -c | sort -rn` to count files by extension. PRs that are 95%+ `.jsonl`, `.html`, or `.parquet` are usually benchmark/fixture dumps that shouldn't have been committed; recommend strip-and-recreate rather than review. The standard `git diff --stat` truncates big numbers (e.g. shows `+13` for files with 1,300+ additions); always use `--numstat` for accurate counts.
- **Autoreview engines can all be down at once.** The Hermes autoreview skill (`/Users/maxpetrusenko/.hermes/state/agentic-tool-watch/runs/20260605-0808-morning-summary-autoreview/skills/autoreview/scripts/autoreview`) supports three engines: `codex` (rate-limited; resets monthly), `claude` (credit-balance-gated; 401s when out), `droid` (requires `FACTORY_API_KEY` env var). All three can be unavailable simultaneously. Pre-flight before dispatching agents: `which codex claude` and run a cheap probe. If all fail, fall back to writing manual review files at `/tmp/pr_status/{pr}.manual-review.md` rather than fabricating review output. See `references/autoreview-engine-fallback.md` for the recipe.

## 6. Monitoring CI Status

### Check CI Status

**With gh:**

```bash
# One-shot check
gh pr checks

# Watch until all checks finish (polls every 10s)
gh pr checks --watch
```

**With git + curl:**

```bash
# Get the latest commit SHA on the current branch
SHA=$(git rev-parse HEAD)

# Query the combined status
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/commits/$SHA/status \
  | python3 -c "
import sys, json
data = json.load(sys.stdin)
print(f\"Overall: {data['state']}\")
for s in data.get('statuses', []):
    print(f\"  {s['context']}: {s['state']} - {s.get('description', '')}\")"

# Also check GitHub Actions check runs (separate endpoint)
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/commits/$SHA/check-runs \
  | python3 -c "
import sys, json
data = json.load(sys.stdin)
for cr in data.get('check_runs', []):
    print(f\"  {cr['name']}: {cr['status']} / {cr['conclusion'] or 'pending'}\")"
```

### Poll Until Complete (git + curl)

```bash
# Simple polling loop — check every 30 seconds, up to 10 minutes
SHA=$(git rev-parse HEAD)
for i in $(seq 1 20); do
  STATUS=$(curl -s \
    -H "Authorization: token $GITHUB_TOKEN" \
    https://api.github.com/repos/$OWNER/$REPO/commits/$SHA/status \
    | python3 -c "import sys,json; print(json.load(sys.stdin)['state'])")
  echo "Check $i: $STATUS"
  if [ "$STATUS" = "success" ] || [ "$STATUS" = "failure" ] || [ "$STATUS" = "error" ]; then
    break
  fi
  sleep 30
done
```

## 7. Auto-Fixing CI Failures

When CI fails, diagnose and fix. This loop works with either auth method.

### Step 1: Get Failure Details

**With gh:**

```bash
# List recent workflow runs on this branch
gh run list --branch $(git branch --show-current) --limit 5

# View failed logs
gh run view <RUN_ID> --log-failed
```

**With git + curl:**

```bash
BRANCH=$(git branch --show-current)

# List workflow runs on this branch
curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/$OWNER/$REPO/actions/runs?branch=$BRANCH&per_page=5" \
  | python3 -c "
import sys, json
runs = json.load(sys.stdin)['workflow_runs']
for r in runs:
    print(f\"Run {r['id']}: {r['name']} - {r['conclusion'] or r['status']}\")"

# Get failed job logs (download as zip, extract, read)
RUN_ID=<run_id>
curl -s -L \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/runs/$RUN_ID/logs \
  -o /tmp/ci-logs.zip
cd /tmp && unzip -o ci-logs.zip -d ci-logs && cat ci-logs/*.txt
```

### Step 2: Fix and Push

After identifying the issue, use file tools (`patch`, `write_file`) to fix it:

```bash
git add <fixed_files>
git commit -m "fix: resolve CI failure in <check_name>"
git push
```

### Step 3: Verify

Re-check CI status using the commands from Section 4 above.

### Auto-Fix Loop Pattern

When asked to auto-fix CI, follow this loop:

1. Check CI status → identify failures
2. Read failure logs → understand the error
3. Use `read_file` + `patch`/`write_file` → fix the code
4. `git add . && git commit -m "fix: ..." && git push`
5. Wait for CI → re-check status
6. Repeat if still failing (up to 3 attempts, then ask the user)

## 8. Merging

**With gh:**

```bash
# Squash merge + delete branch (cleanest for feature branches)
gh pr merge --squash --delete-branch

# Enable auto-merge (merges when all checks pass)
gh pr merge --auto --squash --delete-branch
```

**With git + curl:**

```bash
PR_NUMBER=<number>

# Merge the PR via API (squash)
curl -s -X PUT \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls/$PR_NUMBER/merge \
  -d "{
    \"merge_method\": \"squash\",
    \"commit_title\": \"feat: add user authentication (#$PR_NUMBER)\"
  }"

# Delete the remote branch after merge
BRANCH=$(git branch --show-current)
git push origin --delete $BRANCH

# Switch back to main locally
git checkout main && git pull origin main
git branch -d $BRANCH
```

Merge methods: `"merge"` (merge commit), `"squash"`, `"rebase"`

### Enable Auto-Merge (curl)

```bash
# Auto-merge requires the repo to have it enabled in settings.
# This uses the GraphQL API since REST doesn't support auto-merge.
PR_NODE_ID=$(curl -s \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/pulls/$PR_NUMBER \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['node_id'])")

curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/graphql \
  -d "{\"query\": \"mutation { enablePullRequestAutoMerge(input: {pullRequestId: \\\"$PR_NODE_ID\\\", mergeMethod: SQUASH}) { clientMutationId } }\"}"
```

## 9. Complete Workflow Example

```bash
# 1. Start from clean main
git checkout main && git pull origin main

# 2. Branch
git checkout -b fix/login-redirect-bug

# 3. (Agent makes code changes with file tools)

# 4. Commit
git add src/auth/login.py tests/test_login.py
git commit -m "fix: correct redirect URL after login

Preserves the ?next= parameter instead of always redirecting to /dashboard."

# 5. Push
git push -u origin HEAD

# 6. Create PR (picks gh or curl based on what's available)
# ... (see Section 3)

# 7. Monitor CI (see Section 4)

# 8. Merge when green (see Section 6)
```

## Useful PR Commands Reference

| Action | gh | git + curl |
|--------|-----|-----------|
| List my PRs | `gh pr list --author @me` | `curl -s -H "Authorization: token $GITHUB_TOKEN" "https://api.github.com/repos/$OWNER/$REPO/pulls?state=open"` |
| View PR diff | `gh pr diff` | `git diff main...HEAD` (local) or `curl -H "Accept: application/vnd.github.diff" ...` |
| Add comment | `gh pr comment N --body "..."` | `curl -X POST .../issues/N/comments -d '{"body":"..."}'` |
| Request review | `gh pr edit N --add-reviewer user` | `curl -X POST .../pulls/N/requested_reviewers -d '{"reviewers":["user"]}'` |
| Close PR | `gh pr close N` | `curl -X PATCH .../pulls/N -d '{"state":"closed"}'` |
| Check out someone's PR | `gh pr checkout N` | `git fetch origin pull/N/head:pr-N && git checkout pr-N` |

---

## 10. PR Backlog Triage (Multi-PR Audit Pattern)

When the user has multiple open PRs (their own, external, or both), produce a per-PR audit dump that distinguishes what can be acted on autonomously from what needs user input.

**Max-specific triage rule:** for the user's own repos, do the work (rebase, manual review, push if the review passes). For external repos, only do high-signal work; low-signal can be a 2-follow-up-then-close candidate.

### Triage workflow

```bash
# 1. Discover all open PRs authored by the user
gh api /search/issues?q=is:pr+is:open+author:maxpetrusenko --paginate \
  --jq '.items[] | {number, title, state, repository_url, updatedAt, createdAt, comments: .comments}'

# 2. For each PR, gather full context in parallel
for pr in <pr-list>; do
  gh api /repos/<owner>/<repo>/pulls/$pr \
    --jq '{number, title, state, draft, created_at, updated_at, author_login: .user.login, head: .head.ref, base: .base.ref, mergeable, additions, deletions, changed_files, review_decision}'
  gh api /repos/<owner>/<repo>/issues/$pr/comments --paginate  # issue-thread comments
  gh api /repos/<owner>/<repo>/pulls/$pr/comments --paginate   # inline review comments
  gh api /repos/<owner>/<repo>/pulls/$pr/reviews --paginate   # top-level reviews
  gh api /repos/<owner>/<repo>/commits/<head_sha>/check-runs   # CI status
done
```

### Per-PR triage output structure

For each PR, capture:
- **Days open** + **days since last update** (staleness signal)
- **Review state** (NONE / REVIEW_REQUIRED / APPROVED / CHANGES_REQUESTED / PARTIAL_APPROVAL)
- **Mergeable** (MERGEABLE / CONFLICTING / UNKNOWN)
- **CI** (green / red — and which checks failing)
- **Last your-update** (commit hash + summary)
- **Last external reply** (user + action + days ago)
- **Blockers** (severity-sorted, with `file:line` if code-level)
- **Next moves** (ordered, executable)
- **Rating 1-10** (chance-of-merge-soon, used to sort triage output)

For external PRs without a strong signal, the rating is a fast "should we ping or close" signal. The session's `numman-ali/openskills` PRs were 1-2/10: no bots, no replies, 1 ping each — the right action was "2nd ping OR close, user decides."

### Manual review template

When the user has local checkouts and the PR has substantial code, do a manual read in the parent session. The session's iron-proxy review used this template:

```markdown
# <PR> — Manual Review (autoreview unavailable)

PR: https://github.com/<owner>/<repo>/pull/<N>
Branch: <head>
Local state: <rebase state>

## Actual diff (after rebase)
<git diff --stat vs base>

## Real change: <N lines in <file>>

## Review (manual)

### Correctness — PATCH IS CORRECT (intent + implementation)
- <observations>

### Real findings
**File:** <file:line>
**Issue:** <description>
**Fix:** <concrete diff or guidance>

### Quality — minor
- <optional nits>

### Test coverage
- <what's tested, what's not>

## Recommendation
<APPROVE | REQUEST CHANGES | DO NOT PUSH | CLOSE + RECREATE>

## To push
<exact commands with branches and force-push notes>
```

Save to `/tmp/pr_status/<pr>.manual-review.md` (one file per PR). When all reviews are done, write a handoff doc at `/tmp/pr_status/PR_HANDOFF.md` listing what's ready to push, what needs user decision, what's stuck on external review.

### Reuse as a reference

- `references/ai-engine-failure-fallback.md` (in subagent-driven-development) — the parent-fills-the-gap pattern when subagent reviews fail.
- `references/pr-stats-stale-cache.md` — for the `gh pr view` +0/-0 vs actual 20k-file diff issue.
- `references/preserve-and-revert-uncommitted-work.md` — for stashing dirty main-state before rebasing a PR.
- `references/pr-triage-template.md` — the per-PR audit dump, rating scale, and handoff doc template used for multi-PR backlog triage.

### Pitfalls in multi-PR triage

- **Don't push for the user, ever.** The session's safety guard blocked every `git push --force-with-lease` for own repos. That is correct behavior — push only when the user explicitly says "push it" for that specific PR. List what's ready, let the user say "push X, push Y, close Z."
- **Don't fabricate engine results.** The session hit codex rate limit + claude 401 + droid auth fail on every autoreview attempt. Report the failures, fall back to manual reads, never invent findings.
- **Don't assume `gh pr view` diff stats are current.** For huge PRs (3.5M LOC), `gh pr view` can show `+0/-0` while the actual diff is enormous. Always cross-check with `git diff origin/<base>...HEAD --shortstat` from a local clone or worktree.
- **For external PRs, distinguish "high signal" from "low signal."** The session's rule: 2 follow-up comments → can stay longer; 0 replies + 1 ping → likely close candidate. Bots ≠ high signal — if the maintainer has no codex/greptile/dependabot configured, even an APPROVED bot review is weak signal.
- **Per-PR review files are auditable.** Each `/tmp/pr_status/<pr>.manual-review.md` lives independently — the user can re-read, share, or post a section to a PR comment. Don't merge them into one big file unless the user asks.

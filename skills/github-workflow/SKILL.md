---
name: github-workflow
description: "Complete GitHub operations from Hermes: auth setup, PR review workflow, issue management, repo operations, and branch management. Load this for any GitHub task — from reviewing a PR to creating a repo to managing issues."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [github, git, pr, issues, repo, code-review, workflow]
    related_skills: [hermes-agent, coding-agent-delegation]
---

# GitHub Workflow

## Overview

Complete GitHub operations umbrella — auth, PR reviews, issues, repo management, and branch/PR lifecycle. Sub-skill detail is preserved as labeled sections below.

## Sub-skill Details

### github-auth

Authentication and credential management for GitHub CLI (`gh`) and GitHub APIs.

```markdown
# GitHub Authentication Setup

This skill sets up authentication so the agent can work with GitHub repositories, PRs, issues, and CI. It covers two paths:

- **`git` (always available)** — uses HTTPS personal access tokens or SSH keys
- **`gh` CLI (if installed)** — richer GitHub API access with a simpler auth flow

## Detection Flow

When a user asks you to work with GitHub, run this check first:

```bash
# Check what's available
git --version
gh --version 2>/dev/null || echo "gh not installed"

# Check if already authenticated
gh auth status 2>/dev/null || echo "gh not authenticated"
git config --global credential.helper 2>/dev/null || echo "no git credential helper"
```

**Decision tree:**
1. If `gh auth status` shows authenticated → you're good, use `gh` for everything
2. If `gh` is installed but not authenticated → use "gh auth" method below
3. If `gh` is not installed → use "git-only" method below (no sudo needed)

---

## Method 1: Git-Only Authentication (No gh, No sudo)

This works on any machine with `git` installed. No root access needed.

### Option A: HTTPS with Personal Access Token (Recommended)

This is the most portable method — works everywhere, no SSH config needed.

**Step 1: Create a personal access token**

Tell the user to go to: **https://github.com/settings/tokens**

- Click "Generate new token (classic)"
- Give it a name like "hermes-agent"
- Select scopes:
  - `repo` (full repository access — read, write, push, PRs)
  - `workflow` (trigger and manage GitHub Actions)
  - `read:org` (if working with organization repos)
- Set expiration (90 days is a good default)
- Copy the token — it won't be shown again

**Step 2: Configure git to store the token**

```bash
# Set up the credential helper to cache credentials
# "store" saves to ~/.git-credentials in plaintext (simple, persistent)
git config --global credential.helper store

# Now do a test operation that triggers auth — git will prompt for credentials
# Username: <their-github-username>
# Password: <paste the personal access token, NOT their GitHub password>
git ls-remote https://github.com/<their-username>/<any-repo>.git
```

After entering credentials once, they're saved and reused for all future operations.

**Alternative: cache helper (credentials expire from memory)**

```bash
# Cache in memory for 8 hours (28800 seconds) instead of saving to disk
git config --global credential.helper 'cache --timeout=28800'
```

**Alternative: set the token directly in the remote URL (per-repo)**

```bash
# Embed token in the remote URL (avoids credential prompts entirely)
git remote set-url origin https://<username>:<token>@github.com/<owner>/<repo>.git
```

**Step 3: Configure git identity**

```bash
# Required for commits — set name and email
git config --global user.name "Their Name"
git config --global user.email "their-email@example.com"
```

**Step 4: Verify**

```bash
# Test push access (this should work without any prompts now)
git ls-remote https://github.com/<their-username>/<any-repo>.git

# Verify identity
git config --global user.name
git config --global user.email
```

### Option B: SSH Key Authentication

Good for users who prefer SSH or already have keys set up.

**Step 1: Check for existing SSH keys**

```bash
ls -la ~/.ssh/id_*.pub 2>/dev/null || echo "No SSH keys found"
```

**Step 2: Generate a key if needed**

```bash
# Generate an ed25519 key (modern, secure, fast)
ssh-keygen -t ed25519 -C "their-email@example.com" -f ~/.ssh/id_ed25519 -N ""

# Display the public key for them to add to GitHub
cat ~/.ssh/id_ed25519.pub
```

Tell the user to add the public key at: **https://github.com/settings/keys**
- Click "New SSH key"
- Paste the public key content
- Give it a title like "hermes-agent-<machine-name>"

**Step 3: Test the connection**

```bash
ssh -T git@github.com
# Expected: "Hi <username>! You've successfully authenticated..."
```

**Step 4: Configure git to use SSH for GitHub**

```bash
# Rewrite HTTPS GitHub URLs to SSH automatically
git config --global url."git@github.com:".insteadOf "https://github.com/"
```

**Step 5: Configure git identity**

```bash
git config --global user.name "Their Name"
git config --global user.email "their-email@example.com"
```

---

## Method 2: gh CLI Authentication

If `gh` is installed, it handles both API access and git credentials in one step.

### Interactive Browser Login (Desktop)

```bash
gh auth login
# Select: GitHub.com
# Select: HTTPS
# Authenticate via browser
```

### Token-Based Login (Headless / SSH Servers)

```bash
echo "<THEIR_TOKEN>" | gh auth login --with-token

# Set up git credentials through gh
gh auth setup-git
```

### Verify

```bash
gh auth status
```

---

## Using the GitHub API Without gh

When `gh` is not available, you can still access the full GitHub API using `curl` with a personal access token.

### Setting the Token for API Calls

```bash
# Option 1: Export as env var (preferred — keeps it out of commands)
export GITHUB_TOKEN="***"

# Then use in curl calls:
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/user
```

### Extracting the Token from Git Credentials

```bash
# Read from git credential store
grep "github.com" ~/.git-credentials 2>/dev/null | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|'
```

### Helper: Detect Auth Method

```bash
# Try gh first, fall back to git + curl
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH_METHOD=gh
elif [ -n "$GITHUB_TOKEN" ]; then
  AUTH_METHOD=token
elif [ -f ~/.hermes/.env ] && grep -q "^GITHUB_TOKEN=" ~/.hermes/.env; then
  export GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" ~/.hermes/.env | head -1 | cut -d= -f2 | tr -d '\n\r')
  AUTH_METHOD=token
elif grep -q "github.com" ~/.git-credentials 2>/dev/null; then
  export GITHUB_TOKEN=$(grep "github.com" ~/.git-credentials | head -1 | sed 's|https://[^:]*:\([^@]*\)@.*|\1|')
  AUTH_METHOD=token
else
  echo "Need to set up authentication first"
fi
```

---

## Service / Agent Accounts

When Max asks for "your GitHub username" or an agent account to invite, do not assume the active `gh` account is the answer. Check both CLI auth and browser/profile evidence:

```bash
gh auth status 2>&1 || true
gh api user --jq '.login' 2>/dev/null || true
```

Known Max setup: Chrome Profile 5 is the agent browser profile for `max.petrusenko.agent@gmail.com` / "maxs agent"; the matching GitHub service account is `maxpetrusenkoagent`. The local `gh` CLI may still be authenticated as `maxpetrusenko`, so switch/login before accepting invites.

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `git push` asks for password | GitHub disabled password auth. Use a personal access token as the password, or switch to SSH |
| `remote: Permission to X denied` | Token may lack `repo` scope — regenerate with correct scopes |
| `fatal: Authentication failed` | Cached credentials may be stale — run `git credential reject` then re-authenticate |
| `ssh: connect to host github.com port 22: Connection refused` | Try SSH over HTTPS port: add `Host github.com` with `Port 443` and `Hostname ssh.github.com` to `~/.ssh/config` |
| Credentials not persisting | Check `git config --global credential.helper` — must be `store` or `cache` |
| Multiple GitHub accounts | Use SSH with different keys per host alias in `~/.ssh/config`, or per-repo credential URLs |
| `gh: command not found` + no sudo | Use git-only Method 1 above — no installation needed |
```

### github-code-review

PR review workflow: diff inspection, inline comments, approval, merging.

```markdown
# GitHub Code Review

Perform code reviews on local changes before pushing, or review open PRs on GitHub. Most of this skill uses plain `git` — the `gh`/`curl` split only matters for PR-level interactions.

## Prerequisites

- Authenticated with GitHub (see `github-auth` skill)
- Inside a git repository

## 1. Reviewing Local Changes (Pre-Push)

This is pure `git` — works everywhere, no API needed.

### Viewing Uncommitted Changes

```bash
# See what files changed
git status

# See full diff of uncommitted changes
git diff

# See staged changes (added to index but not committed)
git diff --cached
```

### Reviewing a Branch vs Main

```bash
# View commits on this branch
git log main..HEAD --oneline

# See diff summary (files changed, lines added/removed)
git diff main...HEAD --stat

# Full diff
git diff main...HEAD
```

### Interactive Diff Review

```bash
# Stage-by-stage review of changes
git add -p

# Word-level diff (good for documentation/string changes)
git diff --word-diff
```

## 2. Reviewing Open PRs

### List Open PRs

```bash
gh pr list --state open
```

### View PR Diff

```bash
# Full diff of a PR
gh pr diff 42

# Or fetch and view
git fetch origin pull/42/head && git diff main...FETCH_HEAD
```

### Checkout PR Locally

```bash
gh pr checkout 42
# Or: git fetch origin pull/42/head && git checkout -b pr/42 FETCH_HEAD
```

### Add PR Comment

```bash
# Add a comment to the PR
gh pr comment 42 --body "Looks good! Left one minor suggestion."

# Add a comment to a specific line (inline review)
gh pr review 42 --inline --body "Consider using a constant here" path/to/file.rb -l 15
```

### Approve / Request Changes

```bash
# Approve the PR
gh pr review 42 --approve

# Request changes
gh pr review 42 --request-changes --body "Please fix the error handling before merging"
```

### Merge

```bash
# Squash and merge (recommended)
gh pr merge 42 --squash --delete-branch

# Merge (no squash)
gh pr merge 42 --admin

# Rebase and merge
gh pr merge 42 --rebase --delete-branch
```

## 3. Code Review Best Practices

### What to Look For

**Correctness:**
- Logic errors
- Edge cases not handled
- Off-by-one errors
- Race conditions

**Security:**
- SQL injection
- XSS vulnerabilities
- Secrets in code
- Improper authentication

**Performance:**
- N+1 queries
- Unnecessary allocations
- Missing indexes

**Code Quality:**
- Code duplication
- Missing error handling
- Non-descriptive names
- Missing tests

### Review Checklist

- [ ] Tests added/updated
- [ ] No debug code left in
- [ ] Error handling is proper
- [ ] No secrets or keys in code
- [ ] Documentation updated
- [ ] Consistent style with codebase
```

### github-issues

Issue management: create, triage, label, assign, search, close.

```markdown
# GitHub Issues Management

Create, search, triage, and manage GitHub issues.

## 1. Viewing Issues

```bash
# List open issues
gh issue list --state open

# View specific issue
gh issue view 42

# Search issues
gh issue search "error in production" --state open
```

## 2. Creating Issues

```bash
# Create with title and body
gh issue create --title "Bug: Login fails" --body "Steps to reproduce..."

# Create from template
gh issue create
```

## 3. Managing Issues

```bash
# Assign
gh issue edit 42 --add-assignee username

# Add label
gh issue edit 42 --add-label bug

# Change milestone
gh issue edit 42 --milestone "v2.0"

# Close
gh issue close 42 --comment "Fixed in PR #45"
```

## 4. Bulk Triage

```bash
# Find issues needing review
gh issue list --label "needs-review" --state open

# Close completed issues
gh issue list --state open --milestone "v1.0" | grep "closed" || true
```
```

### github-pr-workflow

Full PR lifecycle: branch creation, commits, opening PRs, CI checks, merge strategies.

```markdown
# GitHub Pull Request Workflow

Complete guide for managing the PR lifecycle.

## 1. Branch Management

```bash
# Create and switch to new branch
git checkout -b fix/issue-123

# Or: git switch -c fix/issue-123

# Push and set upstream
git push -u origin HEAD

# List branches
git branch -a

# Delete merged branches
git fetch -p && git branch -vv | grep ': gone]' | awk '{print $1}' | xargs -r git branch -d
```

## 2. Commit Best Practices

```bash
# Stage and commit
git add path/to/file
git commit -m "fix: resolve race condition in auth

- Add mutex around token refresh
- Add unit test for concurrent requests
- Fixes #123"

# Amend if needed (before push)
git commit --amend --no-edit

# Interactive staging
git add -p
```

## 3. Opening PRs

```bash
# Create PR with title and body
gh pr create --title "fix: resolve race condition" --body "Fixes #123

## Changes
- Add mutex around token refresh
- Add unit test

## Testing
- Unit tests pass
- Manual testing confirmed"

# Draft PR
gh pr create --draft --title "WIP: feature"

# Edit PR
gh pr edit 42 --body "Updated description"
```

## 4. PR Checks and CI

```bash
# View check status
gh pr view 42

# Check CI status
gh pr checks 42

# Trigger workflow
gh workflow run test.yml --ref fix/issue-123
```

## 5. Updating PR

```bash
# Sync with main
git fetch origin main
git rebase origin/main

# Force push (if rebased)
git push --force-with-lease

# Add commits
git add . && git commit -m "chore: address review comments"
git push
```

## 6. Merge Strategies

```bash
# Squash and merge (default, clean history)
gh pr merge 42 --squash --delete-branch

# Merge (preserves all commits)
gh pr merge 42 --admin

# Rebase and merge
gh pr merge 42 --rebase --delete-branch

# Close without merge
gh pr close 42
```

## 7. PR Templates

```bash
# Check for PR template
ls .github/PULL_REQUEST_TEMPLATE* 2>/dev/null
cat .github/PULL_REQUEST_TEMPLATE.md 2>/dev/null || true
```
```

### github-repo-management

Repository operations: clone, fork, create, manage remotes, releases.

```markdown
# GitHub Repository Management

Create, clone, fork, configure, and manage GitHub repositories.

## 1. Cloning

```bash
# Clone a repo
gh repo clone owner/repo

# Or: git clone https://github.com/owner/repo.git

# Shallow clone (faster)
git clone --depth 1 https://github.com/owner/repo.git

# Clone specific branch
git clone --branch feature-name --depth 1 https://github.com/owner/repo.git
```

## 2. Forking

```bash
# Fork a repo
gh repo fork owner/repo

# Clone your fork
gh repo clone your-username/repo

# Sync fork with upstream
git remote add upstream https://github.com/original/repo.git
git fetch upstream
git merge upstream/main
```

## 3. Creating Repos

```bash
# Create new repo on GitHub
gh repo create my-project --public

# Create from local directory
cd my-project
gh repo create --source=. --public

# Private repo
gh repo create my-project --private
```

## 4. Remote Management

```bash
# View remotes
git remote -v

# Add remote
git remote add upstream https://github.com/original/repo.git

# Change remote URL
git remote set-url origin https://github.com/owner/repo.git

# Fetch from all remotes
git fetch --all
```

## 5. Releases

```bash
# List releases
gh release list

# View latest
gh release view

# Create release
gh release create v1.0.0 --title "Version 1.0" --notes "Initial stable release"

# Upload assets
gh release upload v1.0.0 path/to/asset.bin
```

## 6. Repo Settings

```bash
# View repo info
gh repo view owner/repo

# Update description
gh repo edit owner/repo --description "Updated description"

# Enable/disable features
gh repo edit owner/repo --enable-issues=false
```
```

---

## Shared Operations

### Auth Setup

```bash
# GitHub CLI auth
gh auth login   # interactive
gh auth status  # verify

# For Hermes-managed auth, use tokens from ~/.hermes/.env
# Export GITHUB_TOKEN for API-only operations
```

### Global Git Configuration

```bash
git config --global user.name "Max Petrusenko"
git config --global user.email "max@petrusenko.com"
git config --global pull.rebase false  # merge strategy
git config --global init.defaultBranch main
```

### Common Patterns

```bash
# Clone a repo
gh repo clone owner/repo

# List open PRs
gh pr list --state open

# Check PR status
gh pr status

# Create a branch
git checkout -b fix/issue-123

# Commit and push
git add . && git commit -m "fix: description"
git push -u origin HEAD

# Open PR
gh pr create --title "fix: description" --body "Fixes #123"

# Merge PR
gh pr merge --admin -- Squash and merge

# Close PR without merging
gh pr close
```

## Verification Checklist

- [ ] `gh auth status` shows logged in
- [ ] Token has required scopes for the operation
- [ ] Repo is cloned/forked before operations
- [ ] Branch is clean before creating PR
- [ ] PR description references issue number

---

## Shared Operations

### Auth Setup

```bash
# GitHub CLI auth
gh auth login   # interactive
gh auth status  # verify

# For Hermes-managed auth, use tokens from ~/.hermes/.env
# Export GITHUB_TOKEN for API-only operations
```

### Global Git Configuration

```bash
git config --global user.name "Max Petrusenko"
git config --global user.email "max@petrusenko.com"
git config --global pull.rebase false  # merge strategy
git config --global init.defaultBranch main
```

### Common Patterns

```bash
# Clone a repo
gh repo clone owner/repo

# List open PRs
gh pr list --state open

# Check PR status
gh pr status

# Create a branch
git checkout -b fix/issue-123

# Commit and push
git add . && git commit -m "fix: description"
git push -u origin HEAD

# Open PR
gh pr create --title "fix: description" --body "Fixes #123"

# Merge PR
gh pr merge --admin -- Squash and merge

# Close PR without merging
gh pr close
```

## Verification Checklist

- [ ] `gh auth status` shows logged in
- [ ] Token has required scopes for the operation
- [ ] Repo is cloned/forked before operations
- [ ] Branch is clean before creating PR
- [ ] PR description references issue number

## Support Files

This umbrella absorbs the historical narrow siblings (`github-auth`, `github-code-review`, `github-issues`, `github-pr-workflow`, `github-repo-management`, `codebase-inspection`). All support files now live under this skill's standard subdirectories. The original absorbed SKILL.md bodies are preserved as `legacy-*` references for archaeology only — use the canonical files below.

### Scripts (rerunnable helpers)

- `scripts/gh-env.sh` — GitHub auth/repo environment detection helper. Sources variables (`GH_AUTH_METHOD`, `GITHUB_TOKEN`, `GH_USER`, `GH_OWNER`, `GH_REPO`, `GH_OWNER_REPO`) for use in terminal pipelines. Prefer this over hand-rolling `gh auth status` + `git remote get-url` chains.

### References (deep knowledge)

- `references/repo--github-api-cheatsheet.md` — GitHub REST API quick reference. Base URL, required headers, pagination, common endpoints. Pairs with `scripts/gh-env.sh` to resolve `$GITHUB_TOKEN`, `$GH_OWNER`, `$GH_REPO` automatically.
- `references/repo--macos-release-app-install.md` — pattern for installing macOS desktop apps published via GitHub release notes (not release assets).
- `references/repo--private-ops-repo-hygiene.md` — checklist for creating private GitHub repos that hold local agent/control-plane state, cron prompts, log-derived docs, scripts, and implementation plans.
- `references/pr--conventional-commits.md` — Conventional Commits format, types, scopes, breaking-change footer conventions.
- `references/pr--ci-troubleshooting.md` — common CI failure patterns and how to diagnose them from logs.
- `references/pr--preserve-and-revert-uncommitted-work.md` — pattern for stashing branch changes and reverting current branch when Max asks for "stash the changes on some branch and revert everything."
- `references/pr--daily-oss-lane-duplicate-and-budget-gates.md` — gates for unattended issue-to-PR lanes (duplicate detection, tool-call budget) to avoid wasted PRs.
- `references/code-review--requirements-compliance-audit.md` — pattern for reviewing an app/repo against a take-home brief, RFP, or PRD (requirements matrix, not just code cleanliness).
- `references/code-review--review-output-template.md` — template for PR review summary comments (verdict, issue/suggestion counts, formatted sections).

### Templates (copy and fill)

- `templates/issue--bug-report.md` — bug report issue template (description, steps to reproduce, expected/actual behavior).
- `templates/issue--feature-request.md` — feature request template (description, motivation, proposed solution, alternatives).
- `templates/pr-body--bugfix.md` — PR body template for bug fixes (root cause, fix summary, test plan, fixes #N).
- `templates/pr-body--feature.md` — PR body template for features (summary, motivation, test plan, screenshots).

### Legacy (historical, do not use)

- `references/legacy-github-auth--absorbed-skill.md`
- `references/legacy-github-code-review--absorbed-skill.md`
- `references/legacy-github-issues--absorbed-skill.md`
- `references/legacy-github-pr-workflow--absorbed-skill.md`
- `references/legacy-github-repo-management--absorbed-skill.md`
- `references/legacy-codebase-inspection--absorbed-skill.md`
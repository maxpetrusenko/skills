---
name: github-operations
description: "Umbrella for GitHub repository operations: authentication, repo setup, issues, PR workflow, code review, releases, and gh/git verification."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [github, gh, git, pull-requests, issues, code-review, repositories]
---

# GitHub Operations

Use this class-level skill for GitHub work across the `gh` CLI, git, and the GitHub REST/GraphQL APIs: authentication, repository management, issues, pull requests, code review, CI, releases, and merge/land workflows.

## Operating rules

1. Inspect current repo/remote/branch before making changes.
2. Use `gh auth status` and `git remote -v` for prerequisite checks.
3. Keep secrets and tokens out of commands, commits, comments, and final replies.
4. Verify every external side effect: issue URL, PR URL, review comment response, release URL, CI status, or git diff.
5. Do not merge, force-push, delete branches, publish releases, or close issues unless the user asked for that exact action.

## Lanes

### Authentication
Use when GitHub auth is missing or broken. Prefer `gh auth status`; distinguish HTTPS token auth from SSH key auth and Copilot-specific auth.

### Repository management
Use for clone/create/fork/remotes/branches/releases. Inspect repo identity and default branch before writes.

### Issues
Use for creating, triaging, labeling, assigning, and updating issues. Search first to avoid duplicates; include concise reproductions and acceptance criteria.

### PR workflow
Use for branch creation, commits, opening PRs, updating PRs, watching CI, and landing. Run the project’s relevant checks before claiming readiness.

### PR portfolio unblock
Use when Max has 5+ open PRs authored by him across own repos and forks and wants a per-PR rollup, parallel unblock actions, and bot-polled verdicts. This is the "go fix all my stuck PRs" workflow — different from single-PR workflow because it fans out to one subagent per PR. See `pr-portfolio-unblock` for the full recipe. Key pitfalls to remember:
- **One subagent per PR** — Max is explicit about this. Do not batch multiple PRs into one orchestrator.
- **Never force-push without explicit Max approval** — even when autoreview says clean. Track all "ready to push" PRs in `/tmp/pr_status/PR_HANDOFF.md` with exact push commands.
- **Stale `gh pr view` stats** — a PR with thousands of files can show `+0/-0` because GitHub's diff cache is slow. Always cross-check with `git diff origin/<base>...HEAD --shortstat` from a local clone or worktree.
- **Files-by-extension audit** — `git diff --numstat | awk '$3 ~ /\.jsonl$/'` reveals when 95%+ of a PR is benchmark data. Strip and recreate, don't review.
- **Bot-poll for verdict** — numman-ali/openskills had zero bot activity despite being open 110+ days. "Pool the bots" can return empty; default to "needs another follow-up" not "looks healthy."
- **Autoreview engines can all be down at once.** Pre-flight with `which codex claude` before dispatching agents. If all fail, fall back to manual review files at `/tmp/pr_status/{pr}.manual-review.md` rather than fabricating review output.

### Code review
Use for reviewing PR diffs and leaving comments. Read the diff, inspect affected files when needed, verify claims with tests/searches, and separate blockers from suggestions.

### Codebase inspection
Use when the GitHub/repo question is about repository composition, language mix, generated/vendor ratios, or quick LOC inventory. Prefer `pygount`/language-count tooling plus `git status` and ignore generated/build/vendor directories before making architecture claims.

## Host pitfalls

- **On the main Mac, `gh` cannot reach the API but `curl` can.** `HTTPS_PROXY` points at a local
  MITM proxy (`127.0.0.1:14322`) whose CA is not in Go's trust store, so every `gh api`,
  `gh pr create`, `gh pr list` fails with `x509: certificate is not trusted` — while
  `curl https://api.github.com/...` returns 200. `git push`/`git pull` are unaffected (libcurl).
  Do not conclude that GitHub is down or that auth is broken. Route the API call through curl:
  write the token from `gh auth token` into a temp curl config and pass it with `-K`, so the
  token never lands in argv, in a shell variable, or in model context — then `curl -X POST
  https://api.github.com/repos/<owner>/<repo>/pulls -K <rc> -d @payload.json`. `urllib` is not a
  fallback here: it inherits the proxy and dies with `407 Proxy Authentication Required`.
  A reusable helper lives at `~/.hermes/scripts/ghcurl.py` (`python3 ~/.hermes/scripts/ghcurl.py PUT /repos/o/r/pulls/9/merge merge.json`).

## Verification checklist

- [ ] `git status --short --branch` and remotes inspected where a repo is involved.
- [ ] `gh auth status` or API auth checked before GitHub API actions.
- [ ] All created/updated artifacts have URLs or IDs.
- [ ] CI/test state is reported from actual tool output.
- [ ] For PR portfolio work: `/tmp/pr_status/PR_HANDOFF.md` updated with all "ready to push" PRs and exact commands.
- [ ] Before reporting "all engines are dead": confirmed with pre-flight probe, not just inference.


## Absorbed narrow skills

- `github-auth` → see `references/github-auth--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `github-code-review` → see `references/github-code-review--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `github-issues` → see `references/github-issues--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `github-pr-workflow` → see `references/github-pr-workflow--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `github-repo-management` → see `references/github-repo-management--absorbed-skill.md`; use this umbrella for the class-level workflow.
- `codebase-inspection` → small no-support-file lane absorbed directly above for repo composition and LOC inventory.

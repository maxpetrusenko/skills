---
name: oss-pr-second-agent-review
description: "Use when reviewing /tmp/oss-pr-second-agent-review.diff."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [agent-fleet, oss-pr, code-review, pipeline]
    related_skills: [github-code-review, autonomous-coding-agents]
---

# OSS PR Second-Agent Review (agent-fleet pipeline)

## Context

`~/.agent-fleet/bin/hermes-oss-pr-daily.mjs` runs daily per-repo lanes (cron: `networking-*` and `oss-pr-daily-*` jobs). Each lane's agent, at closeout, runs:

```bash
git fetch <upstream> <base>
git diff FETCH_HEAD...HEAD > /tmp/oss-pr-second-agent-review.diff
# claude -p (usually dead on this host) || hermes chat -Q -q "Review /tmp/oss-pr-second-agent-review.diff ... Return BLOCKING findings first, or CLEAN if none."
```

You may be invoked as that `hermes chat -Q` reviewer. Lane prompts live in `~/.agent-fleet/oss-pr-daily/<date>-<repo>-*-prompt.md`; results in `*-output.log` under the same dir.

## Rules

1. **An empty/missing review file is never CLEAN.** `git diff FETCH_HEAD...HEAD` is empty whenever the lane's work is still uncommitted (common - review is instructed BEFORE commit), and the `/tmp/oss-pr-second-agent-review.diff` path is SHARED across all lanes (concurrent lanes clobber each other). Say so, then reconstruct the target from the lane's worktree and review that.
2. **Identify the consumer lane from the process chain** before assuming: walk `ps -o pid,ppid,lstart,command` from your shell's `$$` up to `<node> hermes-oss-pr-daily.mjs --run --repo X`; that repo's worktree + branch + issue/supersede targets come from its prompt file. Multiple lanes run concurrently - do not mix their artifacts.
3. **Reconstruct + state the reviewed revision**: in the lane worktree run `git status --short`, `git diff HEAD` (staged+unstaged), list untracked; cite HEAD SHA and file stats in the review.
4. **Run the repo gates yourself** where cheap: focused pytest on the new/changed tests, plus the repo's lint conventions (browser-use: `ruff check` + `ruff format --check` + pre-commit + `pyright`). Pitfall: pyproject may set `ruff fix = true`, so a plain `ruff check` MUTATES the tree - disclose it in the review output.
5. **Duplicate/superseded closeout is mandatory**: check issue state, open PRs (`gh search prs <kw> --repo R --state open`), and the supersede target; the review must tell the lane exactly which prior PRs (#closed and #open) the PR body has to reference, and why it is not a duplicate.
6. **Output shape**: BLOCKING findings first (file:line + concrete fix), then non-blocking notes, then an evidence block (exact commands + results). If the review file was empty, add a process note requiring: commit fixes, regenerate the diff, re-run the review.

## Pitfalls

- Lane scratch files at repo root (`reproduce_*.py`, `verify_*.py`) must not be committed - flag them as blocking for commit hygiene (AGENTS.md often bans example clutter).
- Repo CI lint jobs (e.g. browser-use `lint.yml`) run `pre-commit run --all-files` on PRs: any file `ruff-format` would rewrite fails the job, so an unformatted diff is a hard CI failure.
- GH bot identity is `maxpetrusenkoagent`; some repos block it from creating PRs (previously: coolify, modelcontextprotocol/python-sdk). Check before promising a PR URL.
- Prior artifacts for the same day live in `/tmp/oss-pr-<issue>-snapshot/` and `/tmp/oss-pr-<issue>-review-real.diff`; the `/tmp/oss-pr-second-agent-review*.out` files hold earlier reviewer outputs.

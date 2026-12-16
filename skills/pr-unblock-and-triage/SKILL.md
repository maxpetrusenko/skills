---
name: pr-unblock-and-triage
description: Use when scanning all open PRs authored by Max across all repos, classifying them by staleness/blockers/who-replied, and producing a per-PR rollup with next moves. Triggers include "PR status", "how are my PRs doing", "open PR rollup", "triage my PRs", "list my open PRs", and any follow-up asking to rebase/autoreview/push a specific PR. Also covers the cadence rule for external PRs (2 follow-ups then stay unless superseded) and the autoreview-then-force-push flow for own-repo PRs.
---

# PR Unblock and Triage

Class of work: scan every open PR authored by Max, classify each by health, and (when asked) unblock the unblockable ones. Covers own-repo + external, codex-bot inline fixes, fan-out, and the explicit "push only when asked" guard.

## When this applies

- "Status for all PRs", "how are my PRs", "open PR rollup", "triage my PRs"
- "Rebase + push PR #N", "unblock PR #N", "apply autoreview to my PRs"
- "Do a PR sweep", "what needs attention in my open PRs"
- "Fix the codex notes on PR #N"

This is NOT for: one-off PR questions about a specific PR Max just opened, or PRs authored by someone else (use `gh-cli` for raw `gh` commands).

## Core cadence rules (encode these as hard constraints)

1. **Fan out one subagent per PR.** When working on ≥2 PRs in parallel, dispatch one `delegate_task` per PR (not one orchestrator with N tasks in a batch). Max has called this out explicitly: "1 agent per pr as i ask".
2. **Push only when asked.** AGENTS.md rule, reinforced by Max's working style. Force-push, merge, close, comment on a public PR — all require explicit "ship it" / "push" / "merge" from Max in the current turn. Stash, rebase, autoreview, build patch files: all safe without consent. The default action on completion is to hand back a list of "ready to push" commits with exact push commands, not to push.
3. **2-followup-then-stay rule for external PRs.** For PRs in repos Max doesn't own, write at most 2 substantive follow-up comments. After 2, stop commenting unless the maintainer replies or the PR is superseded. Don't churn on dead maintainers.
4. **Own-repo PRs can be unblocked freely if `autoreview` passes.** "Pass autoreiew" (sic) = the bundled autoreview harness reports the diff as clean / only mechanical P1s. Force-push is allowed in that case. If autoreview flags real P0s or design-level concerns, do NOT push — surface the findings and ask.
5. **Bots are signal too.** For external PRs with no human maintainer, poll bot state (codex-bot, greptile, dependabot, codeql) for "happy" verdicts. CI status IS the bot verdict when bots aren't installed on the repo. If CI is failing, the answer is "fix CI", not "wait for human".
6. **Verify every URL Max mentions.** Typos are common ("NousReseaarch" → NousResearch, "maxpetrusenko-com" vs "appDevelopment-tech/maxpetrusenko.com"). `gh api` returns 404 cleanly — probe variants before reporting "doesn't exist".

## Workflow

### Step 1: Discover all open PRs authored by Max

`gh search prs` is unreliable (stale index, returns empty for valid authors). Use the search API directly:

```bash
gh api /search/issues?q=is:pr+is:open+author:maxpetrusenko \
  --paginate --jq '.items[] | {number, title, state, repo: .repository_url, html_url}'
```

Then for each (owner, repo, number), pull full PR detail. **REST PR fields are snake_case** (`created_at`, `updated_at`, `head.ref`, `base.ref`, `user.login`). `gh pr view --json headRefName` is the GraphQL-style name and will silently return null if you mix it with REST JSON. Pick one style per request.

### Step 2: Classify each PR

For every PR, compute:

| Field | How |
|---|---|
| `days_open` | `now - created_at` |
| `days_since_update` | `now - updated_at` |
| `review_state` | derive from `/pulls/{n}/reviews` — `APPROVED` / `CHANGES_REQUESTED` / `REVIEW_REQUIRED` / `NONE` |
| `last_max_update` | latest of Max's comments/reviews/commits on this PR |
| `last_other_activity` | latest non-Max comment/review (bots counted) |
| `mergeable` | from PR detail (`true`/`false`/`null` if GitHub hasn't computed) |
| `ci_failed` | check-runs on head SHA with `conclusion in (failure, cancelled, timed_out)` |
| `blockers` | heuristic: review decision, mergeable=false, CI failures, comment text matches `blocked\|blocker\|please (fix\|rebase)\|require[ds]?` |

Sort: worst-first (lowest health score, then oldest), so the report leads with what needs the most attention.

### Step 3: Hand back a rollup

For each PR, one block:

```
[N/10] owner/repo#N — title
open Xd · last update Yd · review: STATE · mergeable: true/false · +A/-B (F files)
your last update: Kd ago — <commit or comment or review>
external last reply: Kd ago by @user — <snippet or "nobody">
blockers (M): • bullet
next moves: • bullet
url: <html_url>
```

Plus a ROLLUP at the end: count by rating, list by status (merge conflict, CI fail, draft, empty diff), list themes, recommend 1-3 highest-leverage moves this week.

Health rating heuristic (1-10, higher = closer to merge):
- Start at 5
- ±2 for review decision (APPROVED +2, CHANGES_REQUESTED -2)
- ±2 for mergeable (-2 if false, +1 if true)
- ±1 for draft, ±1 for CI failures
- ±1 for activity freshness (last any activity within 3d = +1, >21d = -1, >45d = -2)
- -1 if 7+d open and no external reply
- Clamp 1..10

### Step 4: When asked to unblock

For each own-repo PR Max wants unblocked, fan out **one subagent per PR** with `delegate_task(background=true)`. Subagent does:

1. `cd` to local repo, verify checkout of PR head branch
2. `git fetch origin && git rebase origin/<base>` (resolve mechanical conflicts, taking PR side)
3. Run autoreview harness: `python3 ~/.hermes/state/agentic-tool-watch/.../scripts/autoreview --mode branch --base origin/<base> --engine codex --thinking high --json-output /tmp/pr_status/<id>.review.json`
4. If codex fails (usage limit, auth), retry with `--engine claude --thinking high`. If BOTH fail, report exit codes cleanly — never fabricate findings.
5. If review flags mechanical P0/P1 only, apply them, commit, force-push `--force-with-lease`. If design-level concerns, STOP and report.
6. Verify `gh pr view <n> --json mergeable,mergeable_state` after push.

**Capacity**: `delegation.max_async_children` is typically 3. Queue extra PRs as sync. Don't increase the cap without asking.

### Step 5: For codex-bot inline fixes

Codex leaves inline review notes on lines. Fetch with:

```bash
gh api /repos/owner/repo/pulls/<n>/comments --jq '.[] | {user: .user.login, path, line, body}'
```

**Critical**: this is `/pulls/{n}/comments`, NOT `/issues/{n}/comments`. The latter is the discussion tab. Inline review comments (with file path + line) live only on `/pulls/{n}/comments`. Issue comments are the top-level discussion.

For each codex note, decide: real bug, wrong premise, or out of scope. If real bug, fix in a fresh clone of the PR ref:

```bash
git clone https://github.com/owner/repo.git /tmp/<repo>-pr<n>
cd /tmp/<repo>-pr<n>
git fetch origin pull/<n>/head:pr<n>
git checkout pr<n>
# edit
git commit -m "fix(<area>): <one-liner addressing codex P{0,1,2} note

<codex-explanation>"
# ready to push, do NOT push yet
```

Save the patch as `/tmp/pr_status/<id>.patch` AND a working clone. Hand both back. Wait for Max to say "push".

### Step 6: External PR follow-up cadence

For external PRs, count Max's substantive comments on `/issues/{n}/comments`. If < 2 and the PR is unmerged after 30+ days, draft the next follow-up but don't post without consent. If Max has already done 2 and there's been no reply, recommend: close or let sit.

External PRs that look dead AND have a clearly inactive maintainer (no commits in 90+d, no issue/PR activity) — recommend close. Don't keep poking.

## Merging once the PR is green (the last mile costs the most time)

- **`ci_failed` must EXCLUDE `cancelled`.** Classifying a cancelled check as a failure invents a blocker: a force-push cancels the previous run set, so the superseded job shows red with no test output. Confirm with `gh run view <id> --log-failed` — `##[error]The operation was canceled.` and nothing else means "replaced", and the action is `gh run rerun <id>` plus a re-check, never a code fix.
- **A force-push replaces the whole run set, and the new run's job list can DIFFER.** A check you were watching may not run at all on the new commit. Re-list `gh pr checks <n>` after every push rather than merging on a workflow name you remember.
- **Merge on state, not on a remembered green.** Require `gh pr view <n> --json mergeable,mergeStateStatus` = `MERGEABLE`/`CLEAN`, then `gh pr merge <n> --merge`. Immediately after a push, `gh pr checks` is usually `pending` with nothing listed — checks register seconds later; poll rather than concluding the gate is missing.
- **Never chain a long sleep into the merge in one command.** A `sleep` longer than the tool call's own cap (~420s) is killed mid-chain, so the `gh pr merge` after it never executes and the returned output reads as if nothing happened. Poll in bounded increments (≤300s), then merge in a SEPARATE call, so one timeout cannot swallow the action.
- **Sibling PRs that touch the same file conflict the moment the first one lands.** Merge serially and re-read `mergeable` for the rest after each merge. For a `CONFLICTING` branch: `git checkout <branch>`, `git rebase origin/main`, resolve BY HAND against upstream intent (an import list another PR just rewrote is the usual hunk), re-run the suite, `git push --force-with-lease`, wait for the new run, then merge.
- **Merged is not shipped.** On a repo whose deploy is triggered by the merge, say which surface is now in flight and what proves it live (the deploy job's own conclusion, then a version-distinguishing probe against production) instead of reporting "shipped" from the merge.

## Pitfalls

- **`gh search prs` returns empty** for many valid queries (stale index). Use `gh api /search/issues?q=is:pr+is:open+author:USER` instead.
- **Field name casing**: REST `gh api` returns snake_case (`created_at`, `head.ref`, `user.login`). `gh pr view --json` returns camelCase (`createdAt`, `headRefName`). Don't mix in the same jq query.
- **`/pulls/{n}/comments` vs `/issues/{n}/comments`**: review-thread comments with file:line are on `/pulls/{n}/comments`. Issue-level discussion is `/issues/{n}/comments`. Codex-bot inline notes are the former.
- **PR base is not always `main`.** Always check `.base.ref` from the PR detail. Many Max PRs target `dev`, `staging`, etc. A rebase onto `main` may produce a much larger diff than the PR's actual scope.
- **Squash-merged / fork PRs have files only on the PR head ref.** Trying to `git checkout` a file from a forked branch into a local main-less clone fails. Fix: fresh clone + `git fetch origin pull/<n>/head:pr<n>` + `git checkout pr<n>`.
- **Empty diffs in `gh pr view` may be stale.** Re-check with `git diff origin/main...HEAD --stat` directly against the head SHA. Stale stats gave a false "0 files changed" for an actual 20k-file PR in this session.
- **Codex/Claude auth failures are transient and frequent.** Always check `which codex` and `which claude`, and capture the actual error string. Don't say "AI engines unavailable" generically — quote the exit reason.
- **Don't push subagent-completed work without explicit consent.** Subagents do work; they do not auto-push. Hand back a per-PR "ready to push" list with exact `git push` commands.
- **Don't dispatch more than `delegation.max_async_children` background tasks.** The system rejects the (N+1)th. Queue remaining work, don't lower the cap unilaterally.

## Autoreview skill

Location: `~/.hermes/state/agentic-tool-watch/runs/20260605-0808-morning-summary-autoreview/skills/autoreview/scripts/autoreview`

Engines: `codex` (default), `claude`, `droid`, `copilot`. Thinking levels: `low|medium|high|xhigh` for codex/claude. Always `--thinking high` for triage work.

Usage:
```bash
python3 <skill-path>/scripts/autoreview \
  --mode branch --base origin/<base> \
  --engine codex --thinking high \
  --json-output /tmp/pr_status/<id>.review.json \
  --output /tmp/pr_status/<id>.review.txt \
  --repo .
```

If `codex` returns `usage limit` error, retry `--engine claude --thinking high`. If both fail, report both exit codes.

## Reference recipes

See `references/` for:
- `references/health-rating-algorithm.md` — full scoring formula
- `references/codex-note-patch-flow.md` — step-by-step for the squash/fork PR case
- `references/subagent-task-template.md` — drop-in goal text for the fan-out

## Verification before claiming done

For every PR rollup or unblock cycle, before reporting back to Max:
- [ ] All 17 (or N) PRs in the rollup have real data (no null days, no fabricated status)
- [ ] Health ratings sum to something sensible (not all 5s, not all 1s)
- [ ] External PR bot poll: actual count of bot reviews/inline comments, not assumption
- [ ] Patches apply with `git apply --check` (verified on a fresh clone, not just the in-memory diff)
- [ ] No `git push` happened without explicit Max consent in the current turn
- [ ] Each background subagent's status reported (delegation_id + outcome)

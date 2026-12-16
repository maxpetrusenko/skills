---
name: pr-portfolio-unblock
description: "Use when Max has many open PRs (5+) across his own repos and external forks and wants a rollup with per-PR next moves, parallel unblock actions, and bot-polled verdicts — and especially when he says things like 'status for all PRs', 'unblock my PRs', 'go fix the stuck ones', 'pool the bots', or wants agent-per-PR fanout for rebase+autoreview+push."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [github, pr, portfolio, rebase, autoreview, subagent, fanout, parallel]
    related_skills: [github-operations, github-pr-workflow, github-triage, github-code-review]
---

# PR Portfolio Unblock

Class-level skill for the workflow of pulling data on every open PR authored by Max, classifying each (own vs external, what blocks it), dispatching parallel work, and producing a rollup that maps each PR to a concrete next move.

This is **not** the same as `github-triage` (which is read-only and is for community issues/PRs you don't own) or `github-pr-workflow` (which is the happy path for a single new PR). It is the operational skill for "I have 17 open PRs and I need to know what to do about each one."

## When to use

- Max asks for "status for all PRs", "PR rollup", "what's blocking my PRs", "go unblock them", "fix the stuck ones"
- There are 5+ open PRs authored by Max across own repos and forks
- Each PR needs a per-PR next move and (usually) at least one action: rebase, autoreview, comment, close, push, fix CI
- The work is parallelizable — most of it can fan out to one subagent per PR

## When NOT to use

- Max wants to work on **one specific PR** end-to-end (use `github-pr-workflow`)
- The PRs are in a community repo where Max is not the author (use `github-triage`)
- Max wants a code review on someone else's PR (use `github-code-review`)

## Operating rules

1. **One subagent per PR.** Max has been explicit about this. Do not batch multiple PRs into one orchestrator subagent even if it feels faster. Each PR gets its own subagent with full terminal/file tools, dispatched in parallel via `delegate_task(background=true)`.
2. **Never force-push without explicit Max approval.** Even when the autoreview skill flags a PR as clean, you may rebase locally and prepare commits, but do not push until Max says "push them." Track all "ready to push" PRs in `/tmp/pr_status/PR_HANDOFF.md` with exact push commands.
3. **Pre-flight check engines before trusting autoreview.** All three engines can fail independently. If you can't get a real review, fall back to manual review files (see "Manual review fallback" below).
4. **Verify, don't trust gh stats.** `gh pr view` can show `+0/-0` for huge diffs (stale cache — happened on agent-personas-project#11 which was actually 20,188 files / +3.5M LOC). Always re-verify with `gh api /repos/{o}/{r}/pulls/{n}/files?per_page=1` or `git diff origin/main...HEAD --shortstat` from a local clone before drawing conclusions.
5. **Poll bots on every external PR** before deciding "needs human follow-up." A PR with no human activity for 60+ days still has CI, codex/greptile/etc. as a verdict source. If no bots and no humans, "needs another follow-up comment" is the right answer.
6. **Local repos first, fork clones second.** For your own PRs, use the local checkout at `~/Desktop/Projects/{repo}` if it exists. For external PRs to forks (personas-pipeline, openskills, evals), do a fresh clone with `git clone --depth=1 https://github.com/{org}/{repo}.git /tmp/{repo}-clone` and fetch the PR ref with `git fetch origin pull/{n}/head:pr{n}`. Fork branches may have no common ancestor with main — `git config --local user.email/username` and `git checkout --quiet pr{n}` will work because git tolerates unrelated histories in worktrees.

## Phase 1: Pull the portfolio

```bash
# All open PRs authored by @me
gh search prs "is:pr author:@me is:open" --json number,title,state,repository,updatedAt,createdAt,url --limit 100
# If gh search returns 0 (search index lag), use the REST search API:
gh api /search/issues?q=is:pr+is:open+author:@me --paginate --jq '.items[] | {number, title, repo: .repository_url, comments}'
```

For each PR, fetch the **full** data via REST (the search index is missing `createdAt`/`updatedAt` and many other fields in default output):

```bash
gh api /repos/{owner}/{repo}/pulls/{n}  # snake_case: created_at, updated_at, head.ref, base.ref, mergeable, draft
gh api /repos/{owner}/{repo}/issues/{n}/comments?per_page=100   # issue comments
gh api /repos/{owner}/{repo}/pulls/{n}/comments?per_page=100    # inline review comments
gh api /repos/{owner}/{repo}/pulls/{n}/reviews?per_page=100     # top-level reviews
gh api /repos/{owner}/{repo}/pulls/{n}/commits?per_page=30      # commits w/ dates
gh api /repos/{owner}/{repo}/commits/{head_sha}/check-runs?per_page=50  # CI
```

Save the dump to `/tmp/pr_status/prs.json`. Don't try to keep it in chat context — it explodes.

## Phase 2: Per-PR classification

For each PR, compute a structured record with these fields (see template script below):

| Field | What it tells you |
|---|---|
| `days_open` | Staleness signal. ≥30d = stale, ≥60d = needs bump-or-close. |
| `days_since_update` | Activity freshness. If `days_since_update > 14` and no external reply in 14d, classify as "stale, no signal." |
| `last_max_update` | Most recent commit/comment/review by @maxpetrusenko. "When" + "kind" + "what." |
| `last_other_activity` | Most recent non-Max action. Empty means **zero external signal ever** — needs a follow-up. |
| `review_state` | Derived: APPROVED / CHANGES_REQUESTED / REVIEW_REQUIRED / PARTIAL_APPROVAL / NONE. |
| `mergeable` | `false` = conflict. Always verify on the remote, not just locally. |
| `ci_failed` | Check-runs with `conclusion in (failure, cancelled, timed_out)`. |
| `blockers` | Heuristic list: review state, mergeable=false, CI failures, comment text matching `/blocked\|blocker\|please (fix\|update\|rebase)\|hold\|need(s\|ed)? to\|require[ds]?/i`. |
| `next_moves` | Ordered list of concrete actions. Empty list → "looks healthy." |
| `rating` | 1-10 health score (see Phase 4). |

### Classification rules

| Situation | Next move |
|---|---|
| Own repo, no conflict, no review, low LOC | Merge directly (still requires explicit Max approval per AGENTS.md "Push only when user asks"). |
| Own repo, has conflict, no review | Rebase locally + autoreview + push. |
| Own repo, CI failing | Diagnose CI, fix, push. Don't autoreview until green. |
| External fork, no human reply, 1 follow-up done | Write 2nd follow-up. If 60+ days with no reply, suggest close. |
| External fork, 2 follow-ups done, no reply, not superseded | Leave alone. The skill's "they can stay longer if not superseded" rule applies. |
| External fork, codex/greptile left review | Read the review, fix what's actionable, push the fix commit. |
| Stale `gh pr view` stats (e.g. +0/-0) but actual diff huge | `git clone` + `git fetch origin pull/N/head:prN` + `git diff --shortstat` to get truth. May be "20k data files" — strip and recreate. |
| 20k+ .jsonl or data files in the diff | Not reviewable. Recommend close-and-recreate. |
| Iron-proxy-style mega-PR with multiple P0 reviews | Don't try to fix in one pass. Either: (a) coordinate with author via top-level checklist comment, (b) push mechanical fixes as a drive-by PR forked from their branch, (c) offer substantive help (tests, E2E) and let them accept/decline. |

## Phase 3: Parallel agent fanout (one subagent per PR)

```python
# Pseudocode
for pr in [prs_blocked_on_conflict or prs_blocked_on_review]:
    delegate_task(
        background=True,
        role="leaf",
        toolsets=["terminal", "file"],
        goal=f"""Finalize {pr['repo']}#{pr['number']}: <one-paragraph PR context, branch, base, blocker>.

Repo: <absolute path or fresh clone command>
Autoreview skill: /Users/maxpetrusenko/.hermes/state/agentic-tool-watch/runs/20260605-0808-morning-summary-autoreview/skills/autoreview/scripts/autoreview

Steps:
1. cd <repo> && git fetch origin
2. Checkout the PR's head branch (`gh pr view N --repo X/Y --json headRefName -q .headRefName`)
3. Rebase onto the actual base: `git rebase origin/<baseRefName>` (NOT origin/main if base=dev).
   Resolve conflicts preserving the PR's intent.
4. Run autoreview with codex first, fall back to claude, fall back to droid:
   `python3 <autoreview> --mode branch --base origin/<base> --engine codex --thinking high --json-output /tmp/pr_status/<pr>.review.json --output /tmp/pr_status/<pr>.review.txt --repo .`
   If all 3 fail with auth/rate/credit errors, REPORT the failure and STOP. Do not fabricate findings.
5. If autoreview produced real findings: apply ONLY mechanical P0/P1 fixes. Commit each separately.
6. Force-push: `git push --force-with-lease origin <branch>`. (Authorized for own PRs only when Max says "if pass autoreview skill = unblock".)
7. Verify: `gh pr view N --json mergeable,mergeable_state,state,url`.

Report: engine used, finding counts, top 3 with file:line, commits made, push result, final URL.
"""
    )
```

### Capacity

Default `delegate_task` async capacity is 3. If you have more than 3 PRs to fan out, queue the rest — the layer will auto-fire as slots free. Iron-proxy-style analysis tasks can be background leaf tasks too.

### What the subagent should NOT do

- Close or merge the PR (only Max can).
- Force-push to a branch Max hasn't authorized.
- Open new PRs (drive-by patches need explicit go).
- Post comments to external repos without Max's say-so.
- Invent review findings when engines fail.

## Phase 4: Rating (1-10)

Each PR gets a health score. Higher = closer to merge.

```python
def rating(pr, days_open, review_state, blockers, last_other, last_max):
    score = 5
    if days_open >= 90: score -= 3
    elif days_open >= 60: score -= 2
    elif days_open >= 30: score -= 1
    elif days_open < 7: score += 1
    if review_state == "APPROVED": score += 2
    elif review_state == "CHANGES_REQUESTED": score -= 2
    elif review_state == "REVIEW_REQUIRED" or review_state == "NONE": score -= 0
    elif review_state == "PARTIAL_APPROVAL": score -= 1
    if pr.get("mergeable") is False: score -= 2
    elif pr.get("mergeable") is True: score += 1
    if pr.get("draft"): score -= 1
    failed = [c for c in check_runs if c.get("conclusion") in ("failure","cancelled","timed_out")]
    if failed: score -= 1
    last_any = max(updated_at, last_max, last_other)
    if last_any and (NOW - last_any).days <= 3: score += 1
    elif last_any and (NOW - last_any).days >= 45: score -= 2
    elif last_any and (NOW - last_any).days >= 21: score -= 1
    if last_other is None and days_open >= 7: score -= 1
    return max(1, min(10, score))
```

Sort the rollup by `(rating asc, days_open desc)` so the worst-and-oldest surface first.

## Phase 5: Manual review fallback (when engines are dead)

When autoreview's codex/claude/droid all fail with auth/credit/rate errors (real symptom on 2026-06-17: codex usage limit, claude "Credit balance is too low" / 401, droid no `FACTORY_API_KEY`):

1. Don't sit and wait. Switch to manual review immediately.
2. For each PR, produce `/tmp/pr_status/{owner}-{repo}#{n}.manual-review.md` with:
   - Actual diff (`git diff origin/<base>...HEAD --stat` from local clone or worktree)
   - What the PR does in 1-2 sentences
   - Severity-tagged findings (P0/P1/P2/P3) you can identify without LLM review
   - "To push" command sequence
3. Focus areas for manual review:
   - The known codex/greptile inline notes that are already in the PR
   - Obvious bugs (e.g. mismatched metric names, wrong base class, off-by-one)
   - Security smells (hardcoded secrets, no chmod on private keys, broad `except Exception`)
   - Style consistency with the rest of the repo
4. Limitations: explicit. "I cannot assess: type-safety, error-handling coverage, performance, design-level tradeoffs without autoreview." Be honest.

## Phase 6: Rollup output

Produce a per-PR block sorted by (rating, days_open):

```
[1/10]  {repo}#{number}  — {title}
        open {days}d  |  last update {days_since_update}d  |  review: {state}  |  mergeable: {bool}  |  +{add}/-{del} ({files} files)
        your last update: {days}d ago — {kind}: "{what}"
        external last reply: {days}d ago by @{user} — {kind}: "{what}"
        blockers ({n}):
          • {blocker}
        next moves:
          → {move}
        url: {url}
```

After per-PR blocks, a rollup by status:

```
By rating
  1/10 — N PRs   (blocked, stale, no human reply)
  2/10 — N PRs   (stale, no reply)
  ...

By status
  Merge conflict: N PRs   — list
  CI failing: N PRs        — list
  Draft status: N PRs      — list
  Empty diff: N PRs         — list
  Stale (60d+ no reply): N — list
```

Finally a "3 highest-leverage moves this week" callout. End with the path to the full JSON dump and the per-PR detail files.

## Pitfalls

- **Stale `gh pr view` stats.** A PR with 20k files can show `+0/-0` because GitHub's diff cache is per-PR and large diffs can take minutes to compute. Always verify with `git diff` from a local clone or worktree.
- **Force-push is destructive.** Max has AGENTS.md "Push only when user asks" + "Destructive ops forbidden unless explicit." `git push --force-with-lease` requires explicit authorization. When the task says "rebase+autoreview+push" Max has authorized it for the specific PR scope. Do not extrapolate to other PRs.
- **Don't merge own-repo PRs without asking.** Even trivial 3-line own-repo PRs need an explicit "merge it." AGENTS.md is clear.
- **Bots ≠ humans.** numman-ali/openskills had zero bot activity despite being open for 110+ days. "Pool the bots for verdict" returns nothing → default to "needs another follow-up" not "looks healthy."
- **One agent per PR, not one orchestrator containing N agents.** When fanning out, dispatch at the top level with N parallel `delegate_task` calls. An orchestrator subagent will bottleneck context and serialize work.
- **Subagent context is not the parent's.** Subagents have NO memory of this conversation. Pass repo paths, branch names, exact commands, expected outputs in the goal/context field. Don't say "as discussed" or "as I noted."
- **Don't fabricate review output.** If autoreview engines all fail, say so. Writing plausible-looking review JSON to `/tmp/pr_status/{pr}.review.json` is worse than admitting the engines are down.
- **The 2026-06-17 autoreview outage** is illustrative: codex said "usage limit, try again Jun 19th", claude said "Credit balance is too low" + 401, droid had no `FACTORY_API_KEY`. Expect this class of failure. Always pre-flight with `which codex claude` and a cheap probe call before committing to an engine.

## Companion artifacts

The Python tool `git diff --numstat | awk '$3 ~ /\.py$/ {a+=$1; b+=$2; n+=1} END {print ...}'` is the right way to count LOC by extension on a PR. The standard `git diff --stat` truncates big numbers (e.g. shows `+13` for files with 1,300+ additions). Use `--numstat` to get full counts.

For inspecting a fork branch with no common ancestor (e.g. personas-pipeline pr109/110), the recipe is:

```bash
git clone --depth=1 https://github.com/{org}/{repo}.git /tmp/{repo}-clone
cd /tmp/{repo}-clone
git fetch origin pull/{n}/head:pr{n}
git checkout pr{n}         # git tolerates unrelated histories
# apply your patch, commit, then push:
git push --force-with-lease origin HEAD:<actual_branch_name_in_fork>
```

Where `<actual_branch_name_in_fork>` is the value of `gh pr view {n} --repo {org}/{repo} --json headRefName -q .headRefName`. Forks usually have a `max:`, `codex:`, or `exp/`-prefixed branch.

## Related skills

- `github-operations` — umbrella for all GitHub work
- `github-pr-workflow` — single-PR happy path (rebase, commit, push, open, CI, merge)
- `github-triage` — read-only bulk triage of community issues/PRs (sisyphus-bot style)
- `github-code-review` — review someone else's PR (read-only)

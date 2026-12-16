# PR Triage Template — Per-PR Audit Dump

A per-PR audit dump is the standard output for "audit all my open PRs" or "show me the state of all repos." The structure below is the one that emerged from auditing 17 open PRs in a single session. The key insight: each PR gets a **severity-rated block** with a single-line summary, so the parent can sort the output by rating and present the worst-and-oldest first.

## Top-level rollup format

```text
════════════════════════════════════════════════════════════════════════════════
  PR STATUS — N open PRs authored by <user> (<date>)
════════════════════════════════════════════════════════════════════════════════

ZERO PRs are green. Everything is either blocked, idle, or both.
Median age ≈ <X> days. No PR has an external human review or approval.

THEMES
  • <N> PRs are <X>+ days old.
  • <N> PRs have merge conflicts that need rebasing.
  • <N> PRs are oversized (<N> files) — splitting would help.
  • <N> PRs are empty (the work wasn't actually pushed).

The <N> highest-leverage moves this week
  1. <specific action that would unblock the most>
  2. <second>
  3. <third>

ROLLUP

By rating
  1/10 — <N> PRs   (blocked, stale, no human reply)
  2/10 —  <N> PRs   (stale, no reply)
  3/10 —  <N> PRs   (only codex-bot review, no human)

By status
  Merge conflict (not mergeable): <N> PRs
    <pr-list>
  CI failing: <N> PRs
    <pr-list>
  Draft status: <N> PRs
    <pr-list>
  Empty diff (+0/-0): <N> PRs
    <pr-list>
```

## Per-PR detail block (max 10 lines per PR)

```text
[<rating>/10]  <owner>/<repo>#<N>  —  <title>
        open <Nd>  |  last update <Nd>  |  review: <STATE>  |  mergeable: <bool>  |  +<add>/-<del> (<files> files)
        your last update: <days_ago>d ago — <kind>: "<what>"
        external last reply: <days_ago>d ago by @<user> — <kind>: "<what>"
        [CI failing: <check1>, <check2>]  [if any]
        blockers (<N>):
          • <blocker1>
          • <blocker2>
        next moves:
          → <action1>
          → <action2>
          → <action3>
        url: <html_url>
```

## Rating scale (1-10)

The rating is a **single number that captures "how likely is this to land soon and is the work sound?"** It is NOT a quality score of the code itself.

| Score | Meaning | Action |
|---|---|---|
| 1-2 | Blocked, stale, no human reply, no signal | User decides: close or push harder |
| 3-4 | Only bot reviews, conflicts, or codex P1s unanswered | Specific fix + re-ping |
| 5-6 | Real human review in progress, or known branch | Wait, or follow up on comments |
| 7-8 | Approved or LGTM, ready to merge | Push / merge |
| 9-10 | Approved + CI green + no conflicts + fresh activity | Immediate merge |

## Rating factors (weighted)

- **Days open / staleness** — open ≥60 days: −2; ≥30 days: −1; <7 days: +1
- **Review decision** — APPROVED: +2; CHANGES_REQUESTED: −2; REVIEW_REQUIRED/NONE: 0
- **Mergeable** — true: +1; false: −2
- **Draft** — true: −1
- **CI** — any failing checks: −1
- **Last activity freshness** — ≤3 days: +1; ≥45 days: −2; ≥21 days: −1
- **External reply presence** — no reply + ≥7 days: −1
- **Comments** — 0 comments + ≥14 days: −1

## Per-PR manual review template

Save each as `/tmp/pr_status/<pr>.manual-review.md` (use `#` not `:` in filename; e.g. `maxpetrusenko-com#1.manual-review.md`).

```markdown
# <owner>/<repo>#<N> — Manual Review (autoreview unavailable)

PR: https://github.com/<owner>/<repo>/pull/<N>
Branch: `<head>`
Local state: <rebased onto origin/<base>; N trivial conflicts resolved>

## Actual diff (after rebase)
<git diff --stat output>

## Real change: <N lines in <file>>

<the actual code change, not regenerated artifacts>

## Review (manual, since codex/claude/droid all 401/limit)

### Correctness — PATCH IS CORRECT (intent + implementation)
- <observation about intent + how the change implements it>
- <any tests, security checks, etc. that confirm>

### Real findings
**File:** `<file>:<line>`
**Issue:** <description, severity, suggested fix>

### Quality — minor
- <optional nits; defer to follow-up PRs>

### Test coverage
- <what's tested, what's not>

## Recommendation
<APPROVE | REQUEST CHANGES | DO NOT PUSH | CLOSE + RECREATE>

## To push
<exact commands including branch name, force-push, verification command>
```

## Pending list (handoff doc)

Write `/tmp/pr_status/PR_HANDOFF.md` after the per-PR files. It tells the user what's ready vs what needs decision vs what's stuck.

```markdown
# PR HANDOFF — <date>

## Background agents — all <N> returned
| ID | PR | Result |
|---|---|---|
| deleg_<id> | <pr> | <autoreview result, no push, no commits> |
| ... | ... | ... |

## Manual reviews written
| File | PR | Verdict |
|---|---|---|
| /tmp/pr_status/<pr>.manual-review.md | <owner>/<repo>#<N> | <APPROVE/DO NOT PUSH/etc> |
| ... | ... | ... |

## Codex-fix commits ready (none pushed)
| Branch | Commit | PR | Fixes |
|---|---|---|---|
| <branch> | <hash> | <pr> | <P1: ...> |
| ... | ... | ... | ... |

## Rebases ready locally (none pushed)
- <pr> — branch `<name>`, tip <hash>

## Awaiting decisions
1. <pr> — push?
2. <pr> — close?
3. <pr> — rebase + push?
...
```

## What to skip (low-signal / external)

External PRs that have **no bot activity AND no human review AND a long stale period** are usually best handled as a 2-comment follow-up then close. The session's `numman-ali/openskills` PRs were 1-2/10 by this scale: no codex, no greptile, no dependabot — only Max's 1 ping from 86 days ago. Right action: "2nd ping OR close, user decides."

For external PRs with active bot review (e.g. codex P1/P2 inline), the right action is to read those notes, fix locally, and push the fix to a fork branch (don't drive-by to the main repo unless you know the maintainer wants it).

## Working tree hygiene during multi-PR triage

The session had this issue repeatedly: `main` checkout had dirty unrelated work, PR-branch checkouts inherited those uncommitted files, force-push attempts triggered safety guards. Mitigations:

- Before switching branches: `git stash` dirty main-state (or commit it to a WIP branch)
- Use `git worktree add` for each PR you want to work on in parallel (avoids branch switching)
- The `/tmp/<pr>-review-*` worktree pattern (per subagent) is clean because each worktree has its own working tree

## Done-without-pushing pattern

When the user has explicitly said "do the work" for internal repos, the safe action is:

1. Rebase + apply fix + commit (no push)
2. Show the user the local state
3. Wait for explicit "push it" before force-push

This is what the session did for `chatbox#2` (commit `f903b3b` ready, push denied by safety guard until Max said go) and `maxpetrusenko.com#1` (commit `99cba12` ready, same status). The merge of own-repo trivial PRs (iii#1, MeridianLogistics#2) was safe because `gh pr merge` doesn't force-push.

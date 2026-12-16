# Subagent task template for fan-out PR unblock

## When to use

Dispatch one `delegate_task(background=true, role="leaf", toolsets=["terminal","file"])` per PR you're unblocking. Don't batch multiple PRs into one orchestrator task — Max has explicitly required one agent per PR.

## Template

```yaml
goal: |
  Finalize <owner>/<repo>#<n>: <verb>.

  PR: <owner>/<repo>#<n>  (<title>, +A/-B, F files, open Xd, mergeable=true/false)
  Reason: <one-line context, e.g. "stale 4+ months, no human reply">

  Repo: <absolute path to Max's local checkout>
  Autoreview skill: /Users/maxpetrusenko/.hermes/state/agentic-tool-watch/runs/20260605-0808-morning-summary-autoreview/skills/autoreview/scripts/autoreview
  <State context: "branch was rebased in prior session, tip at <sha>" or "no local work done yet">

  Authorization: "Max said 'prs for our repos can be unblocked if pass autoreview skill'"
  → force-push IS allowed for this PR if autoreview passes.
  → Do NOT push if autoreview fails or flags design-level concerns.

  Steps:
  1. cd <repo path>
  2. Confirm branch state. `git status && git log --oneline -5` on PR head branch.
     (Handle dirty stash: `git stash list`; only pop if it matches the documented stash name.)
  3. If base is NOT `main` (check `gh pr view <n> --json baseRefName`):
     → rebase onto `origin/<base>`, not `origin/main`. (Wrong base = wrong diff size.)
  4. Run autoreview:
     python3 <autoreview-path> --mode branch --base origin/<base> \
       --engine codex --thinking high \
       --json-output /tmp/pr_status/<id>.review.json \
       --output /tmp/pr_status/<id>.review.txt --repo .
     If codex fails, retry --engine claude --thinking high.
     If BOTH fail, report both exit codes. NEVER fabricate findings.
  5. Read /tmp/pr_status/<id>.review.json. Apply ONLY mechanical P0/P1 fixes:
     - typos, missing imports, off-by-one
     - missing test, missing docstring, wrong type hint
     - DO NOT make architectural changes
     - Commit each fix separately: "fix(<area>): address codex P{0,1} in <file> — <one line>"
  6. Force-push: `git push --force-with-lease origin <branch>`
  7. Verify: `gh pr view <n> --json mergeable,mergeable_state,state,url`

  Report back:
  - Autoreview engine, P0/P1/P2 finding counts, top 3 findings with file:line
  - Commits made (sha + one-line msg)
  - Force-push result
  - Final PR URL + mergeable state

  Do NOT close/merge the PR. Do NOT touch main. Do NOT pop unrelated stashes.

toolsets: ["terminal", "file"]
role: "leaf"
background: true
```

## Variations

### For external PRs (force-push NOT allowed by default)

Replace the authorization line with:
```
Authorization: External PR. Do NOT force-push.
Produce patches in /tmp/pr_status/<id>.patch and a working clone at /tmp/<repo>-pr<n>/.
Hand back the exact push command for Max to run.
```

And replace step 6 with: skip — just report the local commit hash and the push command.

### For "investigate and recommend, don't push" PRs

For huge PRs (e.g. >5000 LOC, 100+ files) or PRs with no actionable review possible, swap the entire flow for:
1. Investigate: `git checkout pr<n> && git diff origin/<base>...HEAD --stat | tail -20`
2. Identify what the branch contains (mock data, real code, docs, etc.)
3. Recommend: split-and-resubmit / close-and-recreate / ship-as-is / wait
4. Do NOT run autoreview (pointless on this size) and do NOT push.

## What one subagent result looks like

The subagent's final message is auto-injected back into your turn when complete. Summarize to Max:
- 1-2 lines: "PR #N rebase + autoreview done, pushed, mergeable now: clean"
- Detail: engine used, finding counts, what you committed, push result
- Path to review JSON

If the subagent blocked on safety guard (no consent), surface that clearly: "force-push refused; do you authorize?"

## Capacity and queuing

`delegation.max_async_children` is typically 3. The (N+1)th background subagent is rejected with "Async delegation capacity reached". When this happens:
- Don't retry. Don't lower the cap unilaterally.
- Tell Max: "Iron-proxy analyst is queued; will fire when one of the 3 background agents completes."
- Once one completes, dispatch the queued one.
- Or run the queued work inline (synchronously) if Max agrees.

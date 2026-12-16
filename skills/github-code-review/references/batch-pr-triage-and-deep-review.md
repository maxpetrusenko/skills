# Batch PR Triage + Deep-Review Workflow

A two-pass workflow for "I have N open PRs to triage, with one or two that need a real deep review." The end-to-end review workflow in the parent SKILL.md assumes a single PR; this support file handles the realistic case of 15+ open PRs where you need to triage, sort, and only deep-review the ones with signal.

## When to Use

- "Status for all PRs?" — batch-triage the full list, then deep-review the top 1-2 by signal.
- "Look at this PR" + you discover the same author has 6+ other open PRs needing similar attention.
- You are a frequent PR-cleaner for a multi-repo account (own + external) and the pattern repeats.
- A public review request is involved (e.g. author posted "would love more eyes" on the PR).

## Pass 1: Batch Triage (5-15 minutes, scalable to 50+ PRs)

### Pull all open PRs authored by you in one shot

```bash
gh search prs "is:pr is:open author:YOUR_GH_USER" --json number,title,repository,updatedAt,createdAt,url --limit 100
```

If the search API returns empty, fall back to a search API call:

```bash
gh api /search/issues?q=is:pr+is:open+author:YOUR_GH_USER --paginate --jq '.items[] | {number, title, repo: .repository_url, createdAt, updatedAt, comments: .comments, html_url}'
```

### Per-PR data pull (do in parallel via a single Python script)

For each (owner, repo, number) tuple, pull in parallel:

```python
import concurrent.futures, subprocess, json

def fetch_pr(args):
    owner, repo, n = args
    r = subprocess.run(["gh", "api", f"/repos/{owner}/{repo}/pulls/{n}"], capture_output=True, text=True)
    detail = json.loads(r.stdout) if r.returncode == 0 else None
    # also pull issue_comments, review_comments, reviews, commits, check_runs
    return (owner, repo, n, detail, comments, reviews, check_runs)

with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    results = list(ex.map(fetch_pr, pr_list))
```

**Field-naming gotcha:** `gh api` JSON output uses **snake_case** (`created_at`, `mergeable_state`, `head_ref_name`). GitHub's web UI uses TitleCase. The first time you script this you'll write `createdAt` and get None everywhere. Always check with a one-line probe:

```bash
gh api /repos/OWNER/REPO/pulls/1 --jq '{number, created_at, state, draft, mergeable}'
```

### Rating heuristic (1-10)

For each PR, compute a "mergeable-soon" score:

```
start at 5
+1 if days_open < 7
-1 if days_open >= 30
-2 if days_open >= 60
-3 if days_open >= 90
+2 if review_decision == "APPROVED"
-2 if review_decision == "CHANGES_REQUESTED"
-1 if review_decision == "REVIEW_REQUIRED" (no human yet)
+1 if mergeable is True (no conflict)
-2 if mergeable is False
-1 if draft
-1 if CI failing
+1 if last_any_activity within 3 days
-1 if last_any_activity >= 21 days
-2 if last_any_activity >= 45 days
-1 if no external human reply AND days_open >= 7
clamp to [1, 10]
```

Sort by `(rating asc, days_open desc)` — worst + oldest first. That's the order to address.

### "What the bots said" check (use only what's actually there)

External PRs often have NO bots configured. Don't assume a codex/greptile review exists. Poll:

```python
for owner, repo, n in external_prs:
    reviews = json.loads(subprocess.run(["gh","api",f"/repos/{owner}/{repo}/pulls/{n}/reviews?per_page=100"], capture_output=True, text=True).stdout)
    inline = json.loads(subprocess.run(["gh","api",f"/repos/{owner}/{repo}/pulls/{n}/comments?per_page=100"], capture_output=True, text=True).stdout)
    ic = json.loads(subprocess.run(["gh","api",f"/repos/{owner}/{repo}/issues/{n}/comments?per_page=100"], capture_output=True, text=True).stdout)
    bot_in_any = [c for c in reviews + inline + ic if "bot" in ((c.get("user") or {}).get("login","")).lower()]
    print(f"{owner}/{repo}#{n}: bots_present={bool(bot_in_any)}")
```

If `bots_present=False`, the only "reviewer" is your own past comments + the maintainer's silence. In that case the question becomes "is this PR even worth another follow-up?" If you can't reach the maintainer with a focused @-mention, recommend close.

## Pass 2: Deep Review (only for top 1-2 by signal)

### When to skip deep review

- rating >= 7 (already green, just needs nudge)
- diff <= 50 lines (read in 5 min, no agent needed)
- 0 substantive human reviews (no signal to compare against; your review would be the first)

### When to go deep

- author publicly asked for review ("would love more eyes")
- security-sensitive surface (auth, secrets, sandboxing, network egress)
- 5+ review rounds already happened (your value-add is dedup + finding what was missed)
- one of your own repos and you've been ignoring it for 30+ days

### Deep-review loop

1. **Read the prior reviews first.** `gh api /repos/OWNER/REPO/pulls/N/reviews?per_page=100` → filter non-empty bodies → save to `/tmp/pr_status/PR-N-reviews.md`. Same for `/comments` (issue) and `/comments` (inline). Read these BEFORE the diff. If 6 humans already commented, your value is finding what they missed, not restating what they said.

2. **Checkout the PR locally.** Use the worktree pattern (don't disturb main):

   ```bash
   git worktree add --detach /tmp/PR-N-review pr-N
   cd /tmp/PR-N-review
   git log --oneline -10
   wc -l agent/.../foo.py hermes_cli/.../bar.py
   ```

3. **For each finding, cite `file:line`.** No "the security could be improved" — instead "iron_proxy.py:1861-1868 — the sibling branches on 1816 and 1848 honor `allow_env_fallback`; this one doesn't." That level of specificity is what makes a public review comment credible vs noise.

4. **Tag every finding as NEW / CONFIRMED / DISPUTED / WITHDRAWN** vs prior reviewers. NEW means you found it after 6 humans + 18 issue comments. CONFIRMED means you saw it (cite them). DISPUTED means you think the prior assessment is wrong. WITHDRAWN means the prior flagged something that you think is actually fine (e.g. an P1 that the v3 commit already closed).

5. **Dedup issues by cluster.** Build a 3-column table: P0 (exploitable as designed) / P1 (posture undermined) / P2 (cleanup). Each row: cluster, finding, source, status (closed in v2 / still open / disputed). This is the artifact that goes into your public comment.

6. **Public comment shape (200-400 words).** When the author asked publicly:

   - 1-2 sentence warm-but-substantive opening ("Saw your ask for security review. Not a maintainer, heavy user.")
   - "Things this PR does well" with file:line citations (3-5 items).
   - "Things I want fixed before this merges" with file:line + patch sketch (2-3 items).
   - "Things that look like problems but aren't" — this is what makes you sound senior, not nitpicky (3-5 items).
   - One sentence offer: "Happy to ship CLI tests as a follow-up if you want."
   - One sentence verdict: "Net: merge-ready once conflict clears. Solid work."

   **No** checklist-only comments. **No** "Looks good to me" without specifics. **No** cheerleading. The reader should be able to take your file:line + sibling-pattern observation and write the fix in 5 minutes.

6a. **Structured problem→solution statements (when Max asks for "prompts I can copy paste").** When the user wants to actually use the review findings themselves (e.g., to draft their own follow-up PR, write a test, or quote in a different channel), the narrative-shaped public comment above isn't enough. Produce a SECOND companion artifact in the shape Max asked for explicitly: each finding is a discrete block with `Problem → File:line → Fix → Confidence` fields, copy-paste ready. Template per finding:

```
### Statement N: [one-sentence bug/claim]
- **File:line:** [exact]
- **Problem:** [what's wrong, with 1-2 sentences of evidence — quote the relevant code if it fits]
- **Fix:** [concrete change, with effort estimate]
- **Confidence:** 0.0-1.0 + named source (e.g. "read line 1861-1868 directly", "@sxuff 2026-06-17 review")
```

Group by severity (P0 / P1 / P2) in the output. Add a final "Confirmed TRUE claims worth amplifying" section so the reader can quote the PR's strengths verbatim. This format came from Max saying "i need to see the problem and the solution as prompt statements seperately i can copy paste to review" — it means: don't just write prose, surface the findings as discrete actionable items the user can act on without rewriting. If the user says "drafts" or "what are the options" or "I want to see the tradeoffs," they want this format, not a 400-word paragraph.

6b. **Post the comment when Max says "comment or update for pr means move forward and means its progress."** This is Max's signal that "act on the PR" is the goal, not "draft something for me to review first." When Max says this, post the structured review you have. Don't wait for an additional "go post" — the "comment or update = progress" framing is the authorization. The same applies to: "ship it," "do the work," "make progress," "move forward." These are all action signals; act. If you don't yet have the artifact, write a brief one and post it.

### When you don't have a code-reading model available (engine auth dead)

If `delegate_task` subagents all fail because codex/claude/droid are rate-limited or out of credits, do the deep review YOURSELF. Read the source end-to-end. Cite file:line the same way. The credibility of the comment comes from the file:line citations, not from which model wrote it. The github-code-review skill is "review PRs" — it's model-agnostic.

## Pitfalls

- **Search API returns empty.** GitHub's PR search index is often stale. Fall back to `gh api /search/issues?q=is:pr+is:open+author:USER` (paginated) — works every time.
- **GitHub stats cache lies.** `gh pr view N --json additions,deletions,changed_files` can show +0/-0 when the branch was force-pushed recently. Read the actual diff via `gh pr diff N` or check the worktree.
- **Force-push via safety guard is a hard wall.** The end-to-end workflow in SKILL.md doesn't mention the orchestrator-level user-consent gate. Plan to ASK Max before any `git push --force-with-lease` and surface the diff for them to read. Don't work around the block — it exists for a reason.
- **"mergeable: NO" can be a 1-line textual conflict.** Check `git merge-base origin/main origin/feature-branch` before assuming the conflict is structural. If `merge-base` equals the PR branch's parent, it's just a textual diff that someone (often a third party) can resolve in a comment.
- **A 0% coverage PR with 7+ CLI handlers deserves its own follow-up PR, not a drive-by.** Don't try to ship CLI tests in the same PR as the feature — they're orthogonal review surfaces. Offer the tests as a follow-up.
- **Never re-flag closed items.** When a finding has been resolved in v2/v3/v4, the vN commit refutes it. Restating a "P0 IMDS deny" finding that's been closed for 3 rounds is noise. Check the issue's status field before including it.
- **Internal vs external has different rules.** Internal (your own repos): do the work — rebase, fix, force-push, merge. External: only do high-signal follow-ups; respect maintainer's pace; prefer closing over ghost-pinging. Max's rule: "internal repost do the work, for external only do if high signal, but can do follow up."
- **Subagent "completed" ≠ subagent "produced output."** When dispatching a `delegate_task` background subagent, exit 0 means the subagent ran to completion — it does NOT mean it produced a review artifact. If the engine (codex/claude/droid) is rate-limited or out of credits, the autoreview harness returns 0 with no JSON written. Verify the output file exists (`ls /tmp/pr_status/...`) before claiming the work is done. If the subagent died without output, do the work yourself and cite file:line — the credibility of the result comes from the citations, not from which model wrote it.
- **Don't bury the work.** If you produced a 47KB research dossier and 14KB of problem→solution statements but the user only sees 320 words of narrative, they'll say "where is the research? i dont see it mentioned in the prs or comments." Surface the structured statements as a primary artifact, not as an appendix. The narrative is the wrapper; the statements are the payload.
- **"Why are the 3 subagent drafts all the same?"** When you dispatch parallel subagents for the same review (codex-review, claude-review, research), they all converge on the same surface findings because they all read the same diff. The differentiating value is in (a) confirming vs surfacing NEW findings, (b) tone of the public comment, and (c) the threat-model calibration. If 3 subagents all flag the same 2 P0s, that IS the answer — but each one should be hunting for what the others missed. The `agent-personas-project#9` rebase bug that the third subagent found (the missing `fb36701c` ancestor commit) is the kind of finding only a deep subagent with full context can surface.

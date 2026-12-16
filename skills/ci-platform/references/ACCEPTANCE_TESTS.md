# Acceptance tests — the ten checks that define an accepted lane

Run these before arming, and re-run the sweep after any change to the lane. Drive everything through
labels and the provider API; **never** edit the queue's database, branch or PR to move a scenario
forward — a test that only passes because you wrote to the queue's state proves nothing.

Style: one-liner `gh`/`git`/`curl` commands, independent clones/branches, and one evidence table as
the deliverable. A harness big enough to need its own debugging has already cost more than the tests.

## The evidence table (fill while you go)

```
head SHA | candidate SHA | candidate tree | base main | landed main | landed tree | verify check id | actor
```

Assertions for every row:

- `candidate tree == landed tree` (compare **trees**, not commits: the landed commit is a fresh merge
  commit with the same tree).
- landed commit's parents `== [previous main, that PR's tested head]`.
- gate on `merged` — `pull_request.merge_commit_sha` exists on UNMERGED PRs and proves nothing.

Reading a tree: `gh api repos/<o>/<r>/commits/<sha> --jq '.commit.tree.sha'` (the top-level `.tree`
only exists on the full-sha `git/commits` endpoint, which also wants 40 chars).

## Part 1 — queue scenarios (A-E)

### A. Serialized landing (concurrent enqueue)

Label three PRs back to back, all with green heads:

```
gh api -X POST repos/<owner>/<repo>/issues/<n>/labels -f labels[]=merge-queue
```

Advance each as its candidate branch `gitea-mq/<n>` appears — mint the required check green **on that
candidate sha** (a green check on the PR head does not carry over).

PASS: three strictly serial landings; per row `candidate tree == landed tree`; each first parent =
previous main; each second parent = that PR's tested head.
FAIL: two candidates built on the same base, or any landing whose second parent is not a head that
was verified.

### B. Head mutation while queued

1. Label a PR; when the candidate branch appears, RECORD its sha and tree (the branch is deleted at
   landing).
2. Push another commit to the PR branch.
3. **Only now** mint the required check green on the STALE candidate sha.

PASS: nothing lands on the stale tree; the log shows `dequeued PR pr=<n> was_head=true` then
`removed PR due to new push pr=<n>`; the PR lands later only via a fresh candidate whose parents
include the NEW head.
FAIL: any landing whose tree equals the stale candidate's tree.

### C. Failure isolation

Label three PRs in order; mint `success` on the first candidate, `failure` on the middle, `success`
on the third.

PASS: first landed; middle logged `check failed pr=<n> check=<name>` and did not land, releasing the
lane; third landed on the updated main (first parent = the first landing).
FAIL: a red PR blocking the queue behind it.

Landing log signature: `all checks passed pr=<n>` -> `dequeued PR pr=<n> was_head=true` ->
`removed merged PR from queue pr=<n>`.

### D. Conflict (two PRs, one line)

Land the first, then label the second.

PASS: the log shows `merge conflict pr=<n>`, trunk does not move, the entry is dropped
(`head-of-queue was removed, will retry next cycle`) with the label removed — the operator must
rebase and re-label. That is the accepted outcome.
FAIL: a silent stale resolution landing.
Trap: for a conflicting PR the candidate branch can point at trunk's own sha — check the parents
before treating "candidate exists" as progress.

### E. Restart recovery

Label one PR, wait for its candidate, and deliberately do NOT mint the check. Snapshot queue state,
restart only the queue container, wait for health, snapshot again.

```
docker exec <db> psql -U <user> -d <db> -At -c \
 "select 'ENTRIES '||coalesce(json_agg(row_to_json(t))::text,'[]') from queue_entries t; \
  select 'REPOS '||coalesce(json_agg(row_to_json(r))::text,'[]') from repos r;"
```

PASS: same entry id/state/merge-branch sha before and after; minting the check on the surviving
candidate produces exactly ONE new trunk commit with `landed tree == candidate tree`.
FAIL: two new commits, or a second parent that is a different head. Expect a
`deleting stale merge branch ...` line for leftover candidates.

## Part 2 — lane checks (the phases and the guards)

### 6. Exact tree == landed tree (the sweep)

For every commit on trunk in the window, match it to a candidate whose tree is identical:

```
gh api "repos/<o>/<r>/commits?sha=main&per_page=60" \
  --jq '.[] | select((.parents|length)==2) | "\(.sha[0:8]) \(.commit.tree.sha[0:12])"'
```

PASS: `landings without a matching verified candidate = 0`, plus serialization (each first parent is
the previous landing).
Note: under concurrency, identity for a landing whose trunk moved mid-verification is enforced by the
**post-merge re-verify**, not by the candidate — report which layer enforced it per landing instead of
a flat "identity holds".

### 7. Candidate image reuse fired (Phase 1)

Prove the trunk build consumed the tree tag: read the build job's steps from the jobs API and assert
the **compile step's conclusion is `skipped`** and the tree-tag step/output says `reused=true`.

```
gh api repos/<o>/<r>/actions/runs/<run-id>/jobs \
  --jq '.jobs[] | select(.name=="build") | .steps[] | "\(.number) \(.conclusion) \(.name)"'
```

PASS: `reused=true` and the compile step `skipped`, with the tree tag present in the registry
(`docker manifest inspect <registry>/<image>:tree-<tree>` succeeds on the build host).
FAIL: a retag success that leaves a wrong `RELEASE_SHA` — assert the deployed `/api/status` reports
the **landing** sha (the re-stamp exists for exactly this).

### 8. Positive proof skip (Phase 2)

Land a PR whose candidate tree equals the landed tree and assert main's verify skipped the heavy steps:

```
gh api repos/<o>/<r>/actions/runs/<trunk-run-id>/jobs \
  --jq '.jobs[] | select(.name=="verify") | .steps[] | "\(.conclusion) \(.name)"'
```

PASS: heavy steps `skipped`, the step summary carrying `proof_run=<id>` / `proof_job=<id>`, and the
job still reporting the `verify` check on the landed commit (a skipped *step*, never a skipped job).
FAIL: a skip with no proof ids, or a proof id from another workflow.

### 9. Missing-proof fallback

Force the miss the natural way: land a PR whose trunk moved during its candidate verification (its
landed tree then has no candidate proof), or point the lookup at a tree with no candidate run.

PASS: the heavy steps **ran in full** (conclusions `success`, not `skipped`) and the run stayed green.
FAIL: a skip on an unproven tree, or a red run caused by the proof lookup itself.
A fallback that has never been exercised is not a fallback.

### 10. Unauthorized actor fail-closed

With `DEPLOY_LANE_ENFORCED=true` and the lane actor in `DEPLOY_LANE_ACTORS`:

- push a commit to trunk as a **non-lane** actor (direct push or merge button);
- then check the push-triggered run's jobs.

PASS: the `verify` job may run (it is not the gate), but the **build and deploy jobs are `skipped`**;
nothing is pushed to the registry for that sha; and the audit job opens/refreshes one issue titled
`untested landing on main` carrying the landing evidence (commit, tree, actor, source PR, candidate
tree, image digest).
FAIL: any build, any registry push, any deploy, or a second audit issue (dedupe must hold).
Second half: with `DEPLOY_BREAK_GLASS=true` the same push **does** build and deploy — the override is
explicit, and a skipped upstream job must not cascade-skip it (carry the break-glass clause on every
upstream job).

## Traps that manufacture a false result

- **Unquoted `&` in a `gh api` call** — the shell splits the URL; the call prints nothing and reads as
  "no PRs found".
- **Reading the candidate after landing** — the branch is deleted; capture sha/tree at mint time.
- **An unmerged PR's `merge_commit_sha`** — a test-merge placeholder; check `merged`.
- **"no label + not merged" read as hung** — both the failure and conflict paths remove the label;
  that is the terminal state of a rejected PR.
- **Assuming a label enqueued a PR** — it only enqueues when the head already satisfies the required
  checks.
- **A brand domain that is not the app** — marketing host vs app host differ; take the hostname from
  the live gate's workflow file.
- **Reading a superseded gate as a cancelled deploy** — per-branch concurrency cancels the previous
  landing's QA gates; only a cancelled BUILD or DEPLOY job is a finding.
- **Reading a green landing as deployed** — a post-landing `verify` failure skips build and deploy
  entirely.
- **Calling a red trunk gate a content failure** — re-read the same sha on another runner first.

# Accepting a landing lane before it is armed

Use when a merge queue / landing lane already exists and must be PROVEN before it is
enforced on a production repo. The acceptance list is fixed (five scenarios plus one
sweep); the working style is deliberately minimal — one-liner `gh`/`git`/`psql` commands,
no bespoke harness. A framework big enough to need its own debugging has already cost
more than the tests it runs, and the deliverable is the evidence table.

Drive every test through labels and the provider API. Never edit the queue's database,
branch, or PR to move a scenario forward — a test that only passes because you wrote to
the queue's own state proves nothing about the queue.

## Setup

- N agents = N independent clones (one per agent), one branch and one PR each, so the
  pushes and PR heads are genuinely independent. Agent identity in the commit is useful
  evidence (`git -c user.name="agent-a" -c user.email="agent-a@<host>" commit`).
- Every PR head needs the queue's required check green before the label will enqueue it
  (the label path tests the PR head first; a labeled PR with no green head is skipped
  silently, which looks like "the queue ignored me").
- Where the repo has no hosted CI, mint the check with the queue's OWN App credentials:

```
# on the queue host, using the key path the queue already uses
APPID=$(docker exec <queue-container> printenv <APP_ID_VAR>)   # container, never .env
POST https://api.github.com/repos/<owner>/<repo>/check-runs
  {"name":"<required-check-name>","head_sha":"<sha>","status":"completed",
   "conclusion":"success"}
```

The check NAME must be the string the provider returns for a real PR head (defaults to
 the job key, not the workflow's display name) — see the SKILL rule on required-check names.

- Private repo on a free plan: no branch protection is needed as long as the queue falls
  back to its configured required checks; its startup will warn that protection is
  unavailable. Treat that warning as expected, not as a failure.

## The evidence table

One row per PR, captured as you go:

    head SHA | candidate SHA | candidate tree | base main | landed main | landed tree |
    verify check (id/sha) | actor

Assertions:

- `candidate tree == landed tree`. Compare TREES, not commits: the landed commit is a
  fresh merge commit with the same tree and parents as the candidate but a new
  committer/timestamp.
- `landed commit parents == [previous main, that PR's tested head]` — the second parent is
  what proves the tested revision is the one that landed.
- Gate on `merged`. `pull_request.merge_commit_sha` is populated on UNMERGED PRs (a
  test-merge placeholder) and proves nothing.

## The sweep

For every commit on trunk inside the window, match it to a candidate whose tree is
identical, and count the ones with no match. The invariant to report is
`landings without a matching verified candidate = 0`, plus the serialisation check (each
landed commit's first parent is the previous landing).

## Scenario A — concurrent enqueue

Label three PRs back to back (they must have green heads first):

```
gh api -X POST repos/<owner>/<repo>/issues/<n>/labels -f labels[]=merge-queue
```

Then advance them: whenever branch `gitea-mq/<n>` (or the queue's configured candidate
branch shape) appears, mint the required check green on THAT sha. The queue only moves a
candidate forward on a check reported against the candidate sha, so a green check on the
PR head does not carry over.

PASS: three serial landings, candidate tree == landed tree for each, each first parent =
previous main, each second parent = that PR's head. Serial landings mean no two
candidates were built on the same base.

## Scenario B — head mutation while queued

1. Label the PR; wait until the candidate branch exists; RECORD the candidate sha and tree
   immediately (the branch is deleted when the PR lands).
2. Push another commit to the PR branch.
3. Only NOW mint the required check green on the STALE candidate sha — that is the race
   being tested: an old verification arriving after the head moved.

PASS: nothing lands on the stale tree. The log shows the invalidation
(`dequeued PR pr=<n> was_head=true` then `removed PR due to new push pr=<n>`), the label
is usually removed, and the PR only lands later via a fresh candidate whose parents
include the NEW head. If the label was dropped, re-mint the check on the new head and
re-label to finish the scenario (the fresh candidate lands with the new head as its
second parent and the stale candidate's tree never appearing on trunk).
FAIL: any landing whose tree equals the stale candidate's tree, or a merged PR whose
landed second parent is not the head that was tested.

## Scenario C — failure isolation

Label three PRs in order (sequential labels give deterministic queue positions), then
mint `success` on the first candidate, `failure` on the middle candidate when it appears,
`success` on the third.

PASS: first landed; middle logged `check failed pr=<n> check=<name>`, did not land, and
released the lane; third landed with the first PR's landing as its first parent (i.e. on
the updated main). A red PR that blocks the queue behind it is a FAIL.

Log signatures for a landing: `all checks passed pr=<n>` → `dequeued PR pr=<n> was_head=true`
→ `removed merged PR from queue pr=<n>`; the candidate branch is deleted.

## Scenario D — conflict (two PRs changing one line)

Land the first PR, then label the second.

PASS: the second cannot silently land a stale resolution — the log shows
`merge conflict pr=<n>`, trunk does not move, and the entry is dropped
(`head-of-queue was removed, will retry next cycle`) with the label removed, i.e. the
operator must rebase and re-label. That is the accepted outcome; silent landing is a FAIL.

Trap: for a conflicting PR the candidate branch can exist pointing at trunk's own sha.
A branch whose parents do not include the PR head is not a candidate — check the parents
before treating "candidate exists" as progress.

## Scenario E — restart recovery

Label one PR, wait for its candidate, and deliberately do NOT mint the check (the entry is
mid-flight). Snapshot the queue's state, restart ONLY the queue container, wait for health,
snapshot again.

Schema-free snapshot (dumps whole tables as JSON without knowing the columns):

```
docker exec <db-container> psql -U <user> -d <db> -At -c \
 "select 'ENTRIES '||coalesce(json_agg(row_to_json(t))::text,'[]') from queue_entries t; \
  select 'REPOS '||coalesce(json_agg(row_to_json(r))::text,'[]') from repos r;"
```

PASS: same entry id, state and merge-branch sha before and after; the merge branch still
points at the same sha; minting the check on that surviving candidate produces exactly ONE
new commit on trunk with the landed tree equal to that candidate's tree. Two new commits,
or a landing whose second parent is a different head, is a FAIL.
Startup also cleans up: a `deleting stale merge branch ...` line for a candidate left over
from a conflicted or abandoned entry.

## Scenario F — a delta the release manifest does not cover

Symptom: the entry sits in `testing`, the candidate ref exists, and nothing was ever
dispatched for it — the queue is waiting for a check that cannot be produced.

```
git ls-remote origin 'refs/heads/<prefix>/<n>'                                # ref exists
gh api "repos/<o>/<r>/actions/runs?branch=<prefix>/<n>"          --jq .total_count  # 0
gh api "repos/<o>/<r>/commits/<candidate-sha>/check-runs"       --jq .total_count  # 0
```

Mechanism: the required check is carried by the workflow whose `push` trigger is filtered
to the application manifest, and the candidate delta (trunk + the PR) matches none of those
paths, so no workflow is dispatched and the check can never appear. The entry holds until
the check timeout and is then ejected with no verdict and no line in the PR. Adding the
test-only paths to the PR-side filter does NOT help: the candidate branch is what has to
match.

Run this scenario on any repo whose release manifest is narrower than the set of paths a
change may touch, and record BOTH attempts — the refused candidate (`runs=0`, `checks=0`)
and the accepted one (a run on the candidate ref within about half a minute, the required
name present in its check-runs, landing a few minutes later). That pair is the proof of
what admitted it.

Rider rules: one line in a ledger file under a manifest-covered directory (`.github/ci/**`),
naming the PR, the delta and the run that verified it. Never widen the RELEASE manifest to
admit a test-only change, and never add a second workflow whose job carries the required
check name (see the SKILL rule on duplicate check contexts).

## Arming note

Read the actor off the workflow run the landing TRIGGERED (`gh api
"repos/<owner>/<repo>/actions/runs?branch=main"` → that run's `.actor.login`), and
cross-check the PR's `.merged_by.login`. For an App-driven landing that is the App's own
bot login, `<app-slug>[bot]` — a distinct login, not the merge identity. The merge COMMIT's
committer is the provider's generic merge identity (`GitHub <noreply@github.com>`) and an
EMAIL is not the `github.actor` token a job condition compares, so arming a list with it
matches nobody and fails closed. Let the first armed landing be the audit's evidence
rather than asserting a count.

## Production-side run (unarmed, on the real repo)

Two real low-risk PRs, the second labeled while the first's build/deploy is still in
flight. The canary suite is already proven — do not re-run it here; every extra landing is
production risk for no new information. Then capture, read-only:

```
gh api repos/<o>/<r>/commits/<sha> --jq '{sha:.sha[0:8],tree:.commit.tree.sha,parents:[.parents[].sha[0:8]]}'
gh api "repos/<o>/<r>/actions/runs?branch=main&per_page=60"   # then per run: /actions/runs/<id>/jobs
curl -sS https://<app-host>/api/status                        # release.sha + image
```

- candidate tree vs landed tree per PR. Trees live at `.commit.tree.sha` on the commits
  endpoint; the top-level `.tree` is only on `git/commits`, which wants a FULL sha and
  returns an empty body for a short one — that empty body reads as "no such commit".
- the bot actor from the landing's own run (`<app-slug>[bot]`), never the committer.
- the trunk pipeline per landing, per JOB: `verify`, `build`, the deploy job, and the
  post-deploy gates. A run-level `failure` does not say which leg died, and a run-level
  green can hide a gate that graded nothing.
- deploy ORDER from the deploy job's `started_at`/`completed_at` per run, proving the
  deploys completed in commit order.
- the deployed revision from the app itself, not from the run list.

Traps that manufacture a false FAIL here:

- **A brand domain that is not the app.** Marketing host and app host differ, and a brand
  domain can be a parked/for-sale page while the marketing host answers 404 on the API
  path. Take the hostname from the live gate's workflow file.
- **Reading a superseded gate as a cancelled deploy.** Per-branch concurrency cancels the
  previous landing's QA gates; that is normal. Only a `cancelled` BUILD or DEPLOY job is a
  finding.
- **Reading a green landing as "deployed".** A post-landing `verify` failure skips `build`
  and the deploy job entirely, so trunk moves and production does not: check the job list.
- **Calling a red trunk gate a content failure.** Re-read the same sha on another runner
  first — a runner-local `_work` checkout holding a bad generated file fails only there.

## Traps that manufacture a false result

- **Unquoted `&` in a `gh api` call.** Through a shell, `gh api repos/o/r/pulls?state=open&per_page=50`
  splits at `&`: the first half runs in the background and the rest become assignments,
  so the call prints nothing and reads as "no PRs found". Pass argv, or quote the URL.
- **Reading the candidate after it is gone.** The branch is deleted on landing, so a
  snapshot taken afterwards reports "no candidate" and a phantom tree mismatch. Capture
  sha/tree at mint time and re-read by SHA if you need it later.
- **Treating an unmerged PR's `merge_commit_sha` as a landing.** It is the test-merge
  placeholder; check `merged`.
- **Reading `"no label + not merged"` as hung.** Both the failure and the conflict paths
  remove the label; that is the terminal state of a rejected PR.
- **Assuming a label enqueued a PR.** It only enqueues when the PR head already satisfies
  the required checks; otherwise the label sits there and nothing is tested.

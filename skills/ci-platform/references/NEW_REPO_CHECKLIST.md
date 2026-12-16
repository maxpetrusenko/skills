# Onboarding a repo onto the fast deploy lane — 30-60 minute checklist

Intended to get another app onto the lane in one sitting, with the evidence each step must produce.
Do not skip the evidence column: the failure modes in HANDBOOK section 13 are all silent, and the
only defence is a recorded observation per step.

**One rule dominates the order: ARM LAST.** `DEPLOY_LANE_ENFORCED=true` changes what runs. Arming
before one end-to-end landing is proven freezes trunk — pushes land and silently do not deploy.

Time budget: steps 1-4 ~15 min, steps 5-6 ~10 min, steps 7-10 ~20-30 min (one real landing), step 11
~5 min plus observation.

---

## 0. Preconditions (5 min)

- Repo builds a container image today, and its build does NOT depend on the app host (the host must
  never build: the reference host has zero free swap and an on-host build once OOM-killed co-tenants).
- A runner pool exists and has spare seats:

  ```
  gh api /repos/<owner>/<repo>/actions/runners \
    --jq '.runners[] | "\(.name) \(.status)/\(.busy)" + (.labels|map(" \(.name)")|add)'
  ```

- The queue host, its Postgres and the public endpoint are reachable from the forge (see
  CONFIG_REFERENCE section C).
- **Read the repo's CI contract tests first** (e.g. `tests/ci-contract.test.mjs`). They assert the
  literal commands inside the required-check job and the path lists in the triggers. Any change here
  that does not match them turns the REQUIRED check red for every candidate — the queue then waits
  forever and `CHECK_TIMEOUT` ejects innocent PRs.

  **Evidence:** the file paths of the contract tests, and which workflow/job/step each one asserts.

## 1. Copy the templates (5 min)

```
mkdir -p .ci-platform
git checkout -b chore/<app>-fast-deploy-lane
cp <ci-platform skill>/templates/verify.yml          .github/workflows/<app>-pr-verify.yml
cp <ci-platform skill>/templates/build-push-image.yml .github/workflows/build-push-image.yml
# deploy.yml and audit.yml are JOB FRAGMENTS: paste them under `jobs:` in build-push-image.yml
cp <ci-platform skill>/templates/actionlint.yaml     actionlint.yaml
cp <ci-platform skill>/scripts/{tree-proof.sh,image-reuse.sh,collect-ci-metrics.py} .ci-platform/
chmod +x .ci-platform/*.sh .ci-platform/*.py
```

Replace **every** placeholder (`grep -rn '<PLACEHOLDER>\|<.*-label>\|<app-uuid>' .github .ci-platform`
must return nothing you meant to keep) and mark what is app-specific: toolchain commands, the
application path manifest (identical in both workflows), image name, container host, app UUID, status
endpoint, critical specs.

**Evidence:** `actionlint .github/workflows/<app>-pr-verify.yml .github/workflows/build-push-image.yml`
reports no error (runner-label warnings disappear once `actionlint.yaml` lists your labels).

## 2. App + private key (10 min)

Create the App (`Contents`, `Pull requests`, `Checks`, `Issues`, `Commit statuses` RW; `Metadata` R;
`Administration` RW only if you want ruleset auto-setup), set the webhook URL to the public endpoint,
select the events, generate the key, install the App **on the target repo**.

**Evidence:** `GET /installation/repositories` lists the repo, and the queue's startup line prints
`repos=[<owner>/<repo>]`. `WARN auto-setup failed ... no installation covers ...` = the install is
missing. Webhook creation/event selection is UI-only: prove it with `GET /app/hook/deliveries` (recent
`status_code` 200) plus an unsigned POST answering 401.

## 3. Configure the queue (5 min)

In the queue's compose env (`/opt/gitea-mq/.env` on the queue host, keys in your secret store):

```
GITEA_MQ_GITHUB_REPOS=<owner>/<repo>          # add it; installation scope is the other half
GITEA_MQ_REQUIRED_CHECKS=verify               # byte-for-byte the job key
GITEA_MQ_MERGE_LABEL=merge-queue
GITEA_MQ_CHECK_TIMEOUT=30m                    # must exceed the worst case INCLUDING queue wait
GITEA_MQ_BATCH_MAX=1                          # keep 1 for squash/rebase repos
GITEA_MQ_EXTERNAL_URL=https://<queue-host>    # byte-for-byte the App's webhook URL
```

Recreate the queue container, then create the entry label:

```
gh api -X POST repos/<owner>/<repo>/labels -f name=merge-queue -f color=6f42c1
```

**Evidence:** startup log `listen=:8080 repos=[...] poll_interval=...` and `managed=N`.

## 4. Runner labels and timeouts (5 min)

Map the shared pool and the one deploy seat. Keep the deploy seat out of every watchdog/auto-restart
list, give each runner service its own workspace, `DOCKER_CONFIG` in `$RUNNER_TEMP`, and a tool-cache
under `${{ runner.temp }}`. Timeout convention: gate 15, build 20, deploy 30, fallback 45, audit 10.

**Evidence:** the runners API shows the labels; a canary workflow on each label completes.

## 5. Repo variables, DISARMED (5 min)

```
gh variable set DEPLOY_LANE_ENFORCED -R <owner>/<repo> -b false
gh variable set DEPLOY_LANE_ACTORS   -R <owner>/<repo> -b '<app-slug>[bot]'   # no spaces
```

Read the actor off the run the landing triggers, never off the merge commit:

```
gh api "repos/<owner>/<repo>/actions/runs?branch=main&per_page=5" \
  --jq '.workflow_runs[] | "\(.id) \(.actor.login) \(.event)"'
```

**Evidence:** both variables set, `DEPLOY_LANE_ENFORCED=false`, and the actor value recorded.

## 6. Canary: the queue at all (10 min)

Open a trivial PR (a README typo is fine), let `<app>-pr-verify.yml` go green, add `merge-queue`.

**Evidence, in order:** the queue creates the candidate branch `gitea-mq/<n>`; the candidate runs
build-push-image.yml; on the candidate's green `verify` the PR merges; trunk moves; the build job runs
and pushes `:<sha>` **and** `:tree-<tree>`; the deploy job pre-pulls on the host and only goes green
when the running container's image id equals the pre-pulled id.

If nothing happens: the label only enqueues when the head ALREADY satisfies the required checks, and
the label is idempotent — wait for green, then remove and re-add it. A red/running head produces no
entry, no comment and no log line.

## 7. Prove tree equality (5 min)

```
gh api "repos/<owner>/<repo>/commits?sha=main&per_page=20" \
  --jq '.[] | select((.parents|length)==2) | "\(.sha[0:8]) \(.commit.tree.sha[0:12]) parents=\([.parents[].sha[0:8]]|join(","))"'
```

**Evidence:** for the canary landing, `candidate tree == landed tree`, first parent = previous main,
second parent = the tested head. `landings without a matching verified candidate = 0`.

## 8. Prove the fallbacks (5 min)

Two forced misses, no framework needed:

- **verify fallback:** land (or `workflow_dispatch`) a run whose tree has no candidate proof, and read
  its verify steps from the jobs API — they must be `success`, not `skipped`.
- **image fallback:** on the build job, look for a tree with no `:tree-<tree>` tag (any pre-lane
  commit) and confirm `Build and push the image` ran (`success`) rather than being `skipped`.

**Evidence:** one run per fallback with the step conclusions recorded. A fallback never exercised is
not a fallback.

## 9. Arm enforcement (2 min)

Only now:

```
gh variable set DEPLOY_LANE_ENFORCED -R <owner>/<repo> -b true
```

**Evidence:** the next lane landing deploys normally (its `actor=<app-slug>[bot]` is in
`DEPLOY_LANE_ACTORS`), and a direct human push to trunk produces skipped build+deploy jobs plus one
`untested landing on main` issue. That pair is acceptance check 10.

## 10. First ten landings (observation)

```
python3 .ci-platform/collect-ci-metrics.py <owner>/<repo> --store ci-metrics.json --limit 25 --waste
```

Read: identical-tree rate (the ceiling for any candidate-path saving), the per-class verify medians,
the proof-skip share, and the waste number **with its definition**. Warn on: a proof-skip share of 0
(the lookup is broken or the actor list is wrong), any landing with no matching verified candidate,
and a deploy that went green without the image-id proof.

**Evidence:** the store file committed or attached to the onboarding PR, plus the ten landing rows.

## 11. Done — and what NOT to do next

Rollout is complete when checks 1-10 of `ACCEPTANCE_TESTS.md` have one row each in the evidence table.

Do not: add a build engine, add a cache server, add cross-job caching, weaken the tree proof, weaken
the actor gate, or start another architecture phase. Re-open only on a materially different
measurement (>=30% across jobs, nothing changed about what runs, what gates it, or who is trusted).

## Rollback (any step, cheapest first)

1. `DEPLOY_LANE_ENFORCED=false` — everything keeps working, any push builds and deploys again, the
   audit stops filing. No commit.
2. Delete a proof or a `:tree-<tree>` tag to downgrade a single landing (by design).
3. Empty `GITEA_MQ_GITHUB_REPOS` (and remember the installation scope).
4. Manual `workflow_dispatch` of the fallback deploy.
5. Revert the workflow files.

Re-run the acceptance sweep before re-arming.

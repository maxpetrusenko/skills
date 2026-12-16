# The fast deploy lane — handbook

Repo-agnostic playbook for a serialized landing lane with exact-tree proof, tree-tagged image
reuse, proof-based verify skipping, deploy actor enforcement and an untested-landing audit.
Derived from the live TantraStudio lane (github.com/maxpetrusenko/TantraStudio); the worked example
lives in `MIGRATION_EXAMPLE_TANTRASTUDIO.md`, config in `CONFIG_REFERENCE.md`, the onboarding run in
`NEW_REPO_CHECKLIST.md`, and the acceptance list in `ACCEPTANCE_TESTS.md`.

The rule of this handbook: **anything that is not measured is not a reason to change the lane.**
Every number quoted here was measured on this lane and carries its n.

---

## 1. What problem this architecture solves

Without a lane, one PR merge pays for the same tree several times, and trunk is written by more than
one thing:

- the PR head is verified (the required check),
- the merge commit lands on a trunk that may already have moved (merge skew: the tested tree is not
the landed tree),
- trunk is usually rebuilt and re-verified from scratch,
- the image is compiled again even though the identical tree was already compiled,
- and nothing proves that production is serving the landed revision.

A landing lane fixes this with three claims, each enforced by a different mechanism:

1. **One writer of trunk.** The queue merges; nothing else does.
2. **Identity is the tree.** The landed tree must equal the tree that was verified.
3. **Work is done once per tree.** With a proof for a tree, the trunk-side heavy verify is skipped;
with an image for a tree, the trunk-side compile is skipped.

Measured on the TantraStudio lane: PR-head verify median 6.12m, candidate verify median 4.98m,
trunk-side proof-hit verify ~0.90m against a ~6.2-6.4m full fallback, clean PR-ready -> live ~10-13m,
and the identical-tree rate (the ceiling for any candidate-path saving) 11/43 = 0.26.

## 2. Required infrastructure

| Piece | Purpose | Notes |
| --- | --- | --- |
| Forge App (private key, App ID) | queue opens the candidate branch, merges, mints its own checks | installation must cover the target repo; user-owned Apps cannot be granted a repo by API |
| Postgres | queue state (entries, candidate branches, checks) | 17-alpine is enough |
| Publicly reachable HTTPS endpoint | the App's webhook target | must equal `GITEA_MQ_EXTERNAL_URL` byte for byte |
| Runner pool A (`contabo-builder` shape) | verify, gates, bookkeeping, browser suites | shared; many runners |
| Runner pool B (`contabo-deploy` shape) | image build + deploy | **one slot**; keep it out of every watchdog restart list |
| One runner service per host | jobs get their own workspace | never a shared persistent clone |
| Container host running the app | where the image is pulled and run | Coolify or plain docker |
| Registry (GHCR) | `:<sha>`, `:latest`, `:tree-<tree>` tags | package write on the deploy job token |

## 3. GitHub App / gitea-mq setup

- Create the App, set the webhook URL to the public endpoint, pick the events the queue needs
  (`push`, `pull_request`, check events, `installation`), generate a private key.
- **Webhook creation and event selection are UI-only** on GitHub: `PATCH /app/hook/config` answers
  404 until a hook exists, and `PATCH /app` (where `hook_attributes`/`default_events` live) also
  answers 404 for an App JWT. Prove the hook is live from the provider instead:
  `GET /app/hook/deliveries` shows recent deliveries with `status_code` 200s, and an unsigned `POST`
  to the endpoint must answer 401. A startup log with **no** `update app hook config ... 404` line
  means the hook already existed and the queue synced url/secret/content-type to it.
- Permissions the queue needs: **Contents RW**, **Pull requests RW**, **Checks RW**, **Issues RW**,
  **Commit statuses RW**, **Metadata R**. `Administration: read & write` is requested only so the
  queue can create a `gitea-mq` ruleset on the default branch; **omit it deliberately** on a repo
  where rulesets/branch protection are unavailable — auto-setup is skipped and nothing depends on
  protection, because the queue falls back to `GITEA_MQ_REQUIRED_CHECKS`.
- Install the App on the target repo (installation scope = what the queue's discovery can see; the
  config allowlist is a second, narrower gate). Read-back: `GET /installation/repositories` plus the
  queue's startup `repos=[...]` / `managed=N` line.
- Deploy the queue as its own compose project (own unix user/container, never the user that executes
  PR code), pin the image tag, and keep a runbook for a patched image (`merge-queue-operations`
  rule 21).
- Verify readiness from the queue's own startup lines: `listen=:8080 repos=[...] poll_interval=...`
  and `managed=N`; `WARN auto-setup failed repo=... no installation covers <owner>/<repo>` means the
  App install is missing, and "no ruleset call in the log" proves nothing until that install exists.

## 4. Repo permissions

Least privilege, per job:

| Job | `permissions:` |
| --- | --- |
| PR-head verify | `contents: read` |
| main/candidate verify | `contents: read`, `actions: read` (the Phase 2 proof lookup reads runs/jobs) |
| build + push | `contents: read`, `packages: write` |
| deploy | `contents: read` (+ the host/registry secrets it needs) |
| audit | `contents: read`, `pull-requests: read`, `packages: read`, `issues: write` |

## 5. Required labels and check names

- **Entry label:** `merge-queue` (measured tantrastudio value of `GITEA_MQ_MERGE_LABEL`). Adding the
  label enqueues; removing it removes the entry. **The label is idempotent and the queue only
  evaluates a PR whose head already satisfies the required checks** — re-fire by removing and
  re-adding the label.
- **Required check name:** exactly `verify` (measured: `GITEA_MQ_REQUIRED_CHECKS=verify`). This is a
  **job key**, not a workflow title. Commas are the queue's list separator, so a job named
  `Test, typecheck, lint, build` can never be expressed — rename the job.
- Take the string from the provider, not from the YAML:
  `gh api repos/<o>/<r>/commits/<pr-head-sha>/check-runs --jq '.check_runs[].name'`.
- Never put a heavy report-only suite in the required list, and ensure `GITEA_MQ_CHECK_TIMEOUT`
  (measured: `30m`) exceeds the worst-case gate **including queue wait**.
- Other workflows read job names as interfaces: a live/audit gate may grade the deploy job by name
  (measured: `Deploy to Coolify`) — renaming it makes that gate grade nothing.

## 6. Runner labels

Measured convention:

- `[self-hosted, linux, x86_64, contabo-builder]` — shared pool: verify, gates, bookkeeping, browser
  suites; several runners, concurrency is the point.
- `[self-hosted, linux, x86_64, contabo-deploy]` — **one seat**: image build, deploy, rollback, live
  gates. Its whole reason to exist is that a deploy must never queue behind PR/browser traffic.
- Never schedule bookkeeping (audit, report-only) onto the deploy seat.
- Check seats before promising a ship:
  `gh api /repos/<o>/<r>/actions/runners --jq '.runners[] | select(.labels[].name=="<label>") | "\(.name) busy=\(.busy)"'`.
- Isolate docker config per runner (`DOCKER_CONFIG` in `$RUNNER_TEMP`), pin tool-cache destinations to
  `${{ runner.temp }}`, and never let two runners share one persistent clone.

## 7. Environment variables

Full list in `CONFIG_REFERENCE.md`. The five that carry the architecture:

- `DEPLOY_LANE_ENFORCED` (repo **variable**, `'true'` to arm)
- `DEPLOY_LANE_ACTORS` (repo variable, comma-separated, **no spaces**)
- `DEPLOY_BREAK_GLASS` (repo variable, `'true'` for a deliberate emergency override)
- `GITEA_MQ_REQUIRED_CHECKS` (= `verify`)
- `GITEA_MQ_BATCH_MAX` (= `1` for a squash/rebase repo: batching lands merge commits)

Rule: lane state lives in **repo variables**, not in the workflow file, so arming/disarming needs no
commit and the audit reads the same value the gate uses.

## 8. Exact-tree proof model

What the main-side verify trusts, and why it is sound:

1. **Tree identity, never commit-sha equality.** `git rev-parse HEAD^{tree}` on the landed commit is
   compared against the tree of a candidate commit. A PR merged onto a trunk that moved while its
   candidate was verified has a **different** tree, so no proof can match and the full verify runs.
2. **The proof is a recorded candidate `verify` job with `status=completed` and
   `conclusion=success`**, located by job name on a run of this same workflow on a `gitea-mq/**`
   branch — a green `verify` from another workflow cannot stand in for it.
3. **Window and exclusions:** the candidate run must be within the last 24h and cannot be this run.
4. **Actor gate on the skip itself:** only a landing whose `github.actor` is in the lane list may
   skip. An unconfigured lane (`,,`) or an unexpected actor runs the full verify, so nobody can
   obtain a skipped verify for content the lane did not land.
5. **Fail-open, exhaustively:** not-main, unreadable tree, API error, rate limit, no matching
   candidate, malformed response — every one leaves `skip=false` and the heavy steps run as before.
6. **Audit trail:** on a skip, the proof run id and job id are written to the job summary, so a
   skipped verify can be traced back to the candidate that earned it.

Implementation: `scripts/tree-proof.sh` (extracted from the working workflow).

## 9. Candidate image reuse (Phase 1)

Every run that reaches the build job — candidate or main — publishes the image under the tree it
actually compiled:

```
docker buildx build --push --tag "$image_ref" --tag "$latest" --tag "$REGISTRY/$IMAGE_NAME:tree-$tree" .
```

The build job can only be reached after a green `verify`, so **a tag's existence is evidence a verify
passed**. The trunk-side build then asks whether an image for **its own** tree exists and reuses it.

Two traps decide whether this is safe:

- **Baked release identity.** If the Dockerfile bakes `GIT_SHA`/`IMAGE_REF` into
  `RELEASE_SHA`/`RELEASE_IMAGE` (read by the app's status endpoint and asserted by the live gate), a
  plain retag is WRONG: the reused image would report the candidate's sha and the live gate goes red.
  **Re-stamp** from a two-line Dockerfile that only re-declares those two ENV values — layer-identical
  provided those lines live in the final stage, after the compile.
- **Fail open.** Wire the reuse to a step output and gate the compile step on
  `steps.<id>.outputs.reused != 'true'`. Every failure mode (no tag, registry unreadable, pull fails,
  re-stamp fails) ends in the full build. Say so in a comment; readers assume the opposite.
- **A fast build is not proof.** Read the job's `steps[]` from the jobs API: the reuse path shows the
  compile step's conclusion as `skipped`. A reused run and a warm full build land in the same few
  minutes, so per-step conclusions are the only clean evidence.
- **Wait, then build.** With the main verify skipped, main's build can reach the registry before the
  candidate finished publishing the tree tag (measured: bounded wait, 12 x 10s, then full build).

Implementation: `scripts/image-reuse.sh`.

## 10. Main verify skip (Phase 2)

The only verify-deduplication that survives a moved trunk, because the key is the tree. Authority is
the recorded candidate `verify` success (section 8); there is no local cache to go stale. **The heavy
steps are skipped, not the job** — the `verify` check still reports on the landed commit, so the
required check and the audit keep working:

```yaml
- name: Install dependencies
  if: steps.tree_proof.outputs.skip != 'true'
```

Measured: proof-hit main verify ~0.90m against a ~6.2-6.4m full fallback. The share of landings that
can hit is the identical-tree rate, measured **11/43 = 0.26**.

Confirmed live on the newest landing at the time of writing (run 35611714199, commit 56bef448): the
verify job reports `success` with `Install dependencies` and `Unit tests` as `skipped`, and in the SAME
run the build job reports `Reuse the verified image of this exact tree when the lane already built it`
as `success` with `Build and push the image` as `skipped` — Phase 1 and Phase 2 hitting together. That
per-step conclusion pattern is the acceptance assertion (ACCEPTANCE_TESTS.md checks 7 and 8); a step
summary alone would not distinguish a reuse from a warm full build.

## 11. Actor enforcement

Arming means a human push to trunk stops producing a build and a deploy. Two repo variables and one
expression, applied to **every job that can reach production**:

```yaml
if: ${{ success() && (vars.DEPLOY_LANE_ENFORCED != 'true' || contains(format(',{0},', vars.DEPLOY_LANE_ACTORS), format(',{0},', github.actor))) }}
```

Notes that cost real time when missed:

- **Both sides are comma-padded** so a short actor name cannot match a longer list entry.
- **`DEPLOY_LANE_ACTORS` must have no spaces** (`a[bot],b[bot]`). The audit warns about spaces,
  because a space-padded list would otherwise skip the build while reporting nothing.
- **Take the actor from the run the landing triggered**:
  `gh api "repos/<o>/<r>/actions/runs?branch=main"` -> `.actor.login`. For an App-driven landing that
  is `<app-slug>[bot]`. Never the merge commit's committer (`GitHub <noreply@github.com>`) — an email
  is not the `github.actor` token and arming it matches nobody.
- **Break-glass is explicit and separate** (`DEPLOY_BREAK_GLASS == 'true'`), never implied.
- **Arm last** (skill rule 2): before the first end-to-end landing, arming only freezes trunk.

## 12. Fallback behavior

| Situation | Behaviour |
| --- | --- |
| No proof for the landed tree | full verify runs on main |
| Proof lookup errors / no `actions: read` | full verify runs on main |
| `DEPLOY_LANE_ACTORS` unset or empty | `,,` matches nobody: full verify; the build gate is inactive while `DEPLOY_LANE_ENFORCED != 'true'` |
| No `tree-<tree>` image | full build |
| Registry unreachable / pull or re-stamp fails | full build (warning, not a failure) |
| `docker manifest inspect` never succeeds | bounded wait expires, then full build |
| Queue or webhook down | nothing lands, nothing deploys; production keeps serving the previous image |
| Registry outage / broken deploy runner | manual dispatch path (builds on the deploy host, still actor-gated, still wait-and-prove) |
| Emergency hotfix | `DEPLOY_BREAK_GLASS=true`, then disarm |

## 13. Failure modes

- **Silent deploy gap (the one that matters).** A post-landing `verify` failure **skips** `build` and
  the deploy job, so trunk moves and production does not. This is what the audit job exists to
  report, and nothing else will while it is unarmed.
- **Cancelled deploy by workflow-level concurrency.** A workflow-level `cancel-in-progress: true`
  kills the whole run — including the deploy job, whose own job-level group does **not** shield it.
  Observed on this lane: prod sat 15 hours stale after a push cancelled the deploy. Fix: no
  workflow-level group; per-job groups, `cancel-in-progress: false` for deploy.
- **Queue ignoring you.** A labelled PR with a red or running head check produces no entry, no
  comment and **no log line**; the label is idempotent, so a second add fires nothing. Wait for
  green, then remove + re-add the label.
- **Cascade skip.** A skipped `gates`/`verify` job cascades and skips dependents — carry the
  break-glass clause on every upstream job too, or a break-glass deploy still deploys nothing.
- **Check-name mismatch.** `GITEA_MQ_REQUIRED_CHECKS` must match the job key byte for byte, or the
  queue waits forever and `CHECK_TIMEOUT` ejects an innocent PR.
- **Candidate branches re-triggering everything.** Every other workflow needs
  `branches-ignore: ['gitea-mq/**']`; the lane's own workflow needs `branches: [main, 'gitea-mq/**']`.
- **Stale branches executing a retired trigger.** `pull_request` runs use the workflow file from the
  PR's own head/merge commit, so an open branch created before a trigger change keeps firing the old
  suite. Audit the trigger on the RUN's `event`, not on trunk's copy.
- **Runner-local state read as a content failure.** Re-read the same sha on another seat before
  blaming the change.
- **Disk/OOM on the builder or the app host.** Prune buildkit cache and stale images on a schedule;
  check both hosts before blaming CI.
- **`gh api --jq` is gojq and rejects `--arg`/`--argjson`** (exit 1, "unknown flag: --arg"). Inside a
  FAIL-OPEN lookup that error is invisible: the lookup reports "unavailable" and quietly runs the full
  path forever. Run filters through a local `jq`, and smoke-test a new lookup on a tree that is
  KNOWN to have a proof, or you cannot tell "no proof" from "broken query".
- **Deploy "green" but not serving.** Read the app's own status endpoint, not the run list.

## 14. Acceptance tests

A lane is accepted by the list in `ACCEPTANCE_TESTS.md`: five queue scenarios (concurrent enqueue,
head mutation, failure isolation, conflict, restart recovery) plus five lane checks (exact tree ==
landed tree sweep, candidate image reuse fired, positive proof skip, missing-proof fallback,
unauthorized actor fail-closed). The deliverable is the one-row-per-PR evidence table, not tooling.

## 15. Metrics to collect

Use `scripts/collect-ci-metrics.py` (accumulating store; every metric re-derived from the store):

| Metric | Why it matters |
| --- | --- |
| identical-tree rate | the hard ceiling on any candidate-path saving (measured 11/43 = 0.26) |
| PR-head verify median | the cost of one retry; the required-check gate |
| candidate verify median | the queue's own gate |
| main verify, proof-hit vs fallback | proves Phase 2 is working (0.90m vs 6.2-6.4m) |
| proof-skip share | is the lane actually hitting its own proofs |
| landed -> build start / deploy done | where the critical path really is |
| runner-minutes per landing | capacity, and the honest denominator for any cache claim |
| flake retry rate per class | wasted verify minutes (measured 6/133 = 4.5% over 8 days) |

**Quote the definition with the number.** Two are in play on this lane: the narrow one (failed
attempts' verify time + retry delay, over 43 landings) read ~0.43m waste per landing across the 8-day
window, while the collector's broader `--waste` block (every failed/cancelled verify run + every
retried run, over every landing in the store) read 1.22m per landing on a 25-run sample. Same lane,
same week, different definitions — a waste number without its definition is noise.

Don't trust a narrow window: a 17-run slice of this lane read 12% retries while the same lane over 133
runs measured 4.5%.

## 16. When NOT to optimize further

Measured and closed on this lane:

- **Cross-job first-party caches do not survive the job boundary**: eslint 0-2% across jobs, tsc none
  or slower than cold, the bundler cache cannot leave the workspace without bespoke copying.
- **The candidate-path cache ceiling is the identical-tree rate: 11/43 = 0.26.** At 0.26 even a
  perfect cache cannot pay for its own machinery — this is what killed the Turborepo engine wrap (the
  PR was closed `wontfix`, never merged).
- **A cache must earn its machinery with >=30% across jobs**, with no change to what runs, what gates
  it, or who is trusted. Same-job warmth proves nothing (each CI job gets a fresh workspace).
- **Do not add:** a new build engine, a cache server, a generalized harness, or a further architecture
  phase. Do not weaken the exact-tree proof or the deploy-lane enforcement to buy speed.
- **Phase 2 is the practical optimum** under current measurements. Prefer proof reuse.
- **The remaining lever is flake rate**, because a retry costs a full verify. Fix flakes with minimal,
  fidelity-preserving changes; never weaken an assertion to make CI green.

Re-open only if: healthy PR-ready -> live is consistently above ~15 minutes, the retry rate stays
materially high after a fix, or runner failures become a significant source of delay again.

## 17. How to onboard a new repo

Follow `NEW_REPO_CHECKLIST.md`. Summary:

```
new repo
-> copy the four templates, replace <PLACEHOLDERS>
-> set up the App + private key, install it on the repo
-> configure the queue (repos list, required check, label, BATCH_MAX=1)
-> point the App webhook at the public endpoint, verify deliveries
-> map runner labels (shared pool + one deploy seat)
-> set repo variables with DEPLOY_LANE_ENFORCED=false
-> canary: acceptance scenarios A-E
-> prove tree equality on the sweep
-> prove the fallback (remove a proof; prove the full verify runs)
-> arm enforcement (DEPLOY_LANE_ENFORCED=true + DEPLOY_LANE_ACTORS)
-> measure the first 10 landings
-> done
```

## 18. How to roll back

Ordered, cheapest first:

1. **Disarm enforcement:** set `DEPLOY_LANE_ENFORCED=false`. Everything keeps working, but any push
   builds and deploys again and the audit stops filing issues. No commit needed.
2. **Keep the fail-opens:** removing a candidate's proof or an image tag is safe by design — the full
   verify and the full build run. This is the intended "downgrade one landing" lever.
3. **Leave the queue running but idle:** empty the repo allowlist (`GITEA_MQ_GITHUB_REPOS=`) —
   remember the installation scope is the other half; a repo still in the installation reappears in
   discovery.
4. **Manual path:** `workflow_dispatch` the fallback deploy (builds on the deploy host, still gated,
   still wait-and-prove). Coolify's own Redeploy button also returns to on-box build automatically.
5. **Revert the workflow files** as normal git reverts; each template is self-contained and adds no
   provider setting, so a revert restores the previous behaviour without touching config.

After any rollback, re-run the acceptance sweep before re-arming.

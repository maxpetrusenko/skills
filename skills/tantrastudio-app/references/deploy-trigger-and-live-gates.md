# Deploy trigger, live gates, and the rollout-mix trap

## The chain, end to end

1. Push to `main` -> `.github/workflows/fast-coolify-deploy.yml`.
2. Job `gates` (unit incl. the offline golden path, typecheck, lint) must pass; job
   `deploy` starts only then, and only on push to main or dispatch.
3. `deploy` SSHes to the VPS and POSTs `/api/v1/deploy`, then **polls the running
   container's image tag until it carries `${{ github.sha }}`** (Coolify tags the image
   it builds with the commit sha). A queued deploy is not a live deploy - without that
   wait, a green job only meant "accepted" and every live check graded the previous
   build.
4. `live-golden-path-gate.yml` fires on `workflow_run` from a **successful**
   `Fast Coolify Deploy` on main (dispatch still works), with `WAIT_FOR_DEPLOY=1`. It
   runs the live golden-path gate plus `.github/scripts/cadence-gate.mjs` against the
   build that just shipped. Its first step grades the **`Deploy to Coolify` job**
   conclusion, not the workflow's: e2e/browser are deliberately non-gating, so a red
   browser job must not skip the live contract, and a cancelled deploy must not be
   reported as a live failure.
   That step calls the Actions jobs API, so the workflow MUST declare
   `permissions: actions: read` alongside `contents: read`. With `contents: read`
   alone the call returns `403 Resource not accessible by integration` and every real
   post-deploy run dies at step 1 (see the false-failure section below).
5. Jobs `e2e` and `browser` run in parallel with the deploy. They carry
   `continue-on-error: true`: a red suite shows as a red job but no longer reddens the
   workflow conclusion, so it cannot email a failure for a run whose deploy passed.
   They never gate production either way.

`browser-tests.yml` is the suite's own lane (paths `tests/browser/**`, `tests/e2e/**`,
`site/**`, `playwright*.ts`, `package.json`). Spec-only changes used to run NOWHERE -
they are not in the deploy workflow's paths - so a fix to a spec got no verdict at all.
It never touches Coolify.

## False-failure emails: a red run is not a broken deploy

Symptom: Max gets a stream of GitHub failure emails from this repo while the site and
the handoff are perfectly healthy. Two independent causes, both of which only redden
an email - neither is a production defect. Check the run's JOB verdicts before
believing the headline (`gh run view <id> --json jobs`).

1. **`Live Golden-Path Handoff Gate` fails at step 1 on every real run.** The
   "Confirm the triggering deploy actually succeeded" step calls
   `gh api repos/<owner>/<repo>/actions/runs/<id>/jobs`. Listing workflow jobs needs
   `actions: read`; the workflow declared only `contents: read`, so the call 403s and
   the step exits 1. **Tell:** every `event=workflow_run` run is red while every
   `event=workflow_dispatch` run is green - the step is guarded by
   `if: github.event_name == 'workflow_run'`, so dispatch never exercises it and the
   bug is invisible until a real post-deploy run happens. Fix: add `actions: read`.
2. **`Fast Coolify Deploy` is red from its own report-only suites.** The `e2e` and
   `browser` jobs are named "report only, never gates the deploy" but without
   `continue-on-error: true` a red suite still sets the WORKFLOW conclusion to
   `failure`, and GitHub emails on the workflow conclusion. The `Deploy to Coolify`
   job is green in the same run. Fix: `continue-on-error: true` on those jobs - the
   job keeps its own red X, so visibility is unchanged.

Beware the tempting third read: a red `browser` job whose failures are all
`tests/browser/nav-*.spec.ts` on marketing routes (`/`, `/blog/...`) is the suite
pointing at the wrong base URL, not a nav regression - the static-site routes need
`playwright.static.config.ts`. `browser-tests.yml` is the lane that gets that right.

Reasons a workflow_run run reports `skipped` instead of red or green: the job's `if:`
requires `github.event.workflow_run.head_branch == 'main'`, so a `pull_request` run of
Fast Coolify Deploy (which also triggers on PRs) fires the gate and correctly skips it.

## Diagnosing "the push did not ship"

```
gh run list --workflow fast-coolify-deploy.yml --limit 5 --json databaseId,headSha,conclusion
gh run view <databaseId> --json jobs     # read PER-STEP verdicts first
coolify app deployments list dj6dgxzvwuyn7e43shdtbu4m
```

- `Deploy to Coolify: skipped` = an earlier step failed. This is the usual cause: one
  job ran unit -> typecheck -> lint -> e2e -> browser -> deploy, so a red Playwright
  suite meant the deploy step never executed. No Coolify row, no new image, and a
  "fixed" commit invisible in production.
- No row at all + no run = a trigger problem. There is NO repo webhook
  (`gh api repos/maxpetrusenko/TantraStudio/hooks` -> `[]`) and Coolify's API is not
  internet-reachable (public `187.77.7.226:8000` times out; the CLI's default context
  is the Tailscale address `100.109.220.85:8000`). The GitHub Action IS the trigger -
  fix the workflow, never chase a webhook.
- `--log-failed` on a Playwright job dumps thousands of lines and buries the skipped
  step. Read the step verdicts, then drill in.

## A rollout is not a deploy: two containers serve at once

Coolify keeps the old container healthy while the new one starts, so the proxy answers
from EITHER build for a minute or two. A live check run in that window reports a mix of
old and new behaviour and looks like a half-applied fix (old-build echoes and canned
copy alongside the new handoff reply). Always confirm a single image is serving before
trusting a live result:

```
ssh -o BatchMode=yes -i ~/.ssh/contabo_vmi3203669_ed25519 max@173.249.52.27 \
  "sudo docker ps --format '{{.Image}}\t{{.Status}}' | grep -i tantrastudio"
```

Two lines = still rolling. One line whose tag is your sha = a clean sample.

## Ship from a CLEAN WORKTREE

The working copy at `~/Desktop/Projects/tantraStudio` can sit many commits behind
`origin/main` while its files look current: origin-only files missing from disk, and
`git diff origin/main -- <path>` reporting untracked-but-present files as DELETED.
Committing from that tree deletes origin's newer work - the feature-preservation
failure mode. Recipe:

```
git worktree add /tmp/ts-ship origin/main -b <branch>
# for each file your lane changed, verify the base first:
git show origin/main:<path> | diff - <path>      # only YOUR change should appear
# copy ONLY those files into the worktree, then:
pnpm install --frozen-lockfile
pnpm test:unit && pnpm test:golden-path && pnpm typecheck
git add <exact files> && git diff --cached --name-only && git commit
git push origin <branch>:main
```

If `git show origin/main:<path> | diff - <path>` reveals deletions of newer work, the
local file is a stale base: hand-merge your change onto origin's version instead of
copying it. Untracked files are invisible to `git diff`, so they read as deletions -
check `git ls-files --error-unmatch <path>` before concluding the file is gone.

## Test counts: untracked tests are not CI reality

`tests/public-chat-golden-100.test.mjs` exists on disk but is untracked, so
`pnpm test:unit` counts it locally and CI does not. Real numbers come from the clean
worktree. Never report a local red from an untracked file as a shipping blocker; never
silence it either - name the file and who owns it.

## Live gate commands

```
node .github/scripts/cadence-gate.mjs                 # S1 loop transcript, S2 duplicate
                                                     # idempotency, S3 human handoff,
                                                     # S4 golden path, S5 widget wiring
REPORT_PATH=/tmp/cadence-gate.json node .github/scripts/cadence-gate.mjs
WAIT_FOR_DEPLOY=1 pnpm test:golden-path:live          # golden path + consent + CORS
```

Both scripts write their report even when the run fails; a 504 during a rolling restart
must never eat the verdict. Gate visitors must be RUN-SCOPED (`ci-...-${GITHUB_RUN_ID}`),
never a fixed id: a stable visitor accumulates a thread, so the next run's identical
scripted answers look like duplicate inbound and the funnel legitimately escalates -
the gate then reports `human_follow_up` on a healthy build.

## A NEW ROUTE NEEDS A NEW BASELINE ENTRY, OR THE DEPLOY GATE FAILS (2026-09-12)

`.github/workflows/seo-indexing-gate.yml` runs `python3 .github/scripts/sd-check.py
--config .github/scripts/sd-gate.toml` with `report_only = false` in that file, and
`publish-site.yml` runs the same validator in enforcing mode. Its `coverage_manifest`
is `site/sitemap.xml` and its `baseline` is `tests/fixtures/sd-baseline/tantra/`, so a
route added to the sitemap WITHOUT a baseline record fails with
`[E] coverage <route> coverage-manifest route has no baseline entry`; the workflow that
fails is titled `SEO Indexing Gate` and its job is `Local build SEO check (pre-deploy)`.
Adding a page and forgetting this step is exactly how a green local run ships a red CI.

Fix, from the repo root:

```bash
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml   # see the findings
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml --update-baseline
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml   # MUST be error=0
```

Order matters: capture AFTER fixing any `missing-required` finding, or the baseline
records the broken shape. Then confirm the churn is only your route's JSON plus
`_index.json` (`git status tests/fixtures/sd-baseline/tantra/`) - a wide diff means you
re-captured other routes' state, so revert and reconsider.

Same rule class: any `Place` node in JSON-LD must carry the policy's required
`address` property (`[E] missing-required ... Place is missing the required property
address`). Omit the node when there is no real place to assert - do not invent an
address to satisfy the validator.

## THE PUBLISH LOCK CAN BE HELD BY A HUNG BROWSER JOB

`Publish Marketing Site` serializes deploys. A superseded run whose
`Mobile hamburger nav (browser)` job hangs stays `in_progress` for 10+ minutes and
QUEUES the next push's deploy behind it: the new run sits at `pending` and the site
keeps serving the old build (the fresh URL still 404s, the live page is a soft-404
"drifted away"). Clear it with `gh run cancel <superseded-run-id>`, then watch the new
run - the job that publishes is `Validate, Deploy, IndexNow`. Verify the LIVE artifact
afterwards (status AND real content), never the green job alone.

## A new site route needs a structured-data baseline entry, and a baseline-only commit does not deploy

`publish-site.yml` runs `python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml` in DIR MODE ENFORCING. Its `coverage` rule fails every route present in `site/sitemap.xml` (the `coverage_manifest`) that has no record in `tests/fixtures/sd-baseline/tantra/`:

    [E] coverage  /limits  coverage-manifest route has no baseline entry

Adding a page to `gen-sitemap.py`'s CORE list therefore reddens CI on a step that NONE of the ten local runbook gates covers (`check-jsonld.py` pins only `block-parse`), and the step sits BEFORE the deploy step, so the entire publish is skipped while every local gate exits 0.

Add the record without recapturing the tree:

1. `python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml --update-baseline --baseline /tmp/sd-scratch`
2. Copy only the new routes' files out of `/tmp/sd-scratch` into `tests/fixtures/sd-baseline/tantra/`. A `/choose/x` route's file is `choose__x.json` (slashes become `__`).
3. Splice that one key into `_index.json`'s `routes` (plus any `findings` entries for it) with `json.dump(..., indent=2, sort_keys=True)` so the diff stays additive. Re-run the checker without `--update-baseline` and confirm `error=0`.

A full `--update-baseline` pointed at the REAL baseline path rewrites every record and produces a ~12,000-line diff. Never do that for one new page.

**The workflow's `paths:` filter lists `site/**`, `functions/**`, `site-tools/**` and `.github/scripts/*` but NOT `tests/fixtures/sd-baseline/**`, so a commit that only fixes the baseline triggers no run at all.** Dispatch it with `gh workflow run publish-site.yml --ref main` (the workflow has `workflow_dispatch`), or land the baseline entry in the same commit as the page. A `workflow_dispatch` run also executes the `Mobile hamburger nav (browser)` job, which is gated `if: github.event_name != 'push'` and holds the single self-hosted `mini-tantra` runner for several minutes while `Validate, Deploy, IndexNow` sits `queued` with `runner_name` empty. That is a queue, not a hang.

# Publish path: the Cloudflare Pages deploy from `main`

How the marketing site actually ships, and how to tell when it did not. Verified 2026-09-14.

## The one job that ships

`publish-site.yml` has two jobs:

| job | display name | runs-on | what it does |
| --- | --- | --- | --- |
| browser | `Mobile hamburger nav (browser)` | `[self-hosted, linux, x86_64, contabo-builder]` | Playwright nav suite; `if: github.event_name != 'push'`, so push runs show it `skipped` |
| publish | `Validate, Deploy, IndexNow` | `[self-hosted, linux, x86_64, contabo-builder]` | 18 gates, then Setup Node, Doppler secrets, `wrangler pages deploy`, IndexNow ping |

Self-hosted runners (install at `/opt/actions-runner/tantra-builder-N`, service user `ghrunner`): `tantra-builder-1` … `tantra-builder-4`, labels `self-hosted, linux, x86_64, contabo-builder`. The macOS `mini-tantra` runner (`self-hosted, macOS, ARM64, mini`) is no longer on the publish path — it was the single-runner bottleneck. Job labels in the workflow must match the lowercase form GitHub returns; label matching is case-insensitive.

The publish job was moved to the builder by PR #30 (`94c5546 ci(runners): move publish-site off mini to contabo-builder`, merged as `8808874`); a LATER change (`5fb6722`) made the deploy hermetic. Do not credit one change with both — the move alone left the deploy failing at the wrangler step, so "it runs on the builder now" was true while the site still did not ship. Hermeticity is needed because the builder's *system* node is `v20.20.2` (measured: `ssh builder 'node -v'`) and `wrangler@latest` (4.131.2 at the time) requires Node >= 22. Keep both halves:

- `actions/setup-node@v4` with `node-version: '24'` runs before the deploy. `setup-node` works on this Linux builder even though `setup-python` did not work on the macOS mini (the runner user there cannot create `/Users/runner/hostedtoolcache`).
- `env.WRANGLER_VERSION` is the single place to bump wrangler. The step runs `npx --yes "wrangler@${WRANGLER_VERSION}" pages deploy site --project-name=tantra-studio --branch=main`.
- A `node -e` assertion immediately before the deploy hard-fails the step if `process.versions.node` is below 22, so a future edit that drops the Setup Node step fails loudly instead of deploying with the wrong toolchain.

Before bumping `WRANGLER_VERSION`: `npm view wrangler@<version> engines` and confirm the Setup Node major satisfies it.

## Concurrency: a PR may supersede itself, main must queue

```yaml
concurrency:
  group: publish-site-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
```

A `pull_request` run can never deploy (its write steps are gated `if: github.event_name != 'pull_request'`), so cancelling an older PR run costs nothing. A `push` / `schedule` / `workflow_dispatch` run IS the thing that ships, and cancelling it drops a deploy with no error anywhere. Measured 2026-09-14: runs 34875602205, 34876707028 and 34876791592 all ended `cancelled` while one busy runner held the group, so several main commits never deployed. GitHub keeps only one pending run per group, so a burst of main pushes collapses to (running, newest) rather than to a queue of N.

## Proving which host executed a run

`--json jobs` does not carry the runner name for self-hosted jobs. Use the API:

```bash
gh api /repos/maxpetrusenko/TantraStudio/actions/runs/<run-id>/jobs \
  -q '.jobs[] | "\(.name) :: runner=\(.runner_name // "null") labels=\(.labels|join(","))"'
```

Expect `runner=tantra-builder-N`, `labels=self-hosted,linux,x86_64,contabo-builder`. Seeing `mini-tantra` means the label edit did not land.

Step level (a run can be red for reasons other than the deploy):

```bash
gh run view <run-id> --json jobs -q '.jobs[] | select(.name=="Validate, Deploy, IndexNow") | .steps[] | "\(.number) | \(.name) :: \(.conclusion)"'
```

The steps that matter are the last four: `Setup Node`, `Fetch secrets from Doppler`, `Deploy to Cloudflare Pages`, `Ping IndexNow`. A red gate above them aborts the job, and the deploy shows `skipped` — which reads like a config choice rather than a missed ship.

## The failure signature this exists to catch

**All 18 gates green + a red or skipped deploy step = the live site is silently behind `main`.** That is the shape of every recent non-deploy: a validation failure (structured-data baseline drift) or a toolchain failure (wrangler's Node floor) stops the job before the upload, the run is red, and the site keeps serving the previous build. Nothing on the site says so.

So on every ship, after reading the step conclusions, reconcile live against main:

```bash
git fetch origin
git log --oneline <commit-that-actually-deployed>..origin/main --stat -- site/
```

Every file listed there is on `main` and NOT live. Deploy with rule 9d's route — a clean worktree cut from `origin/main` (never a behind tree; that deletes live work) and `site-tools/publish.sh`:

```bash
export CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0   # else wrangler lists accounts and aborts
./site-tools/publish.sh        # validate -> wrangler deploy -> IndexNow -> live check
```

A manual wrangler upload leaves the deployment untied to a commit (Source = your local HEAD), so a manual ship is a reconciliation, not the steady state: land the CI fix so the next push deploys.

## Related

- Structured-data baseline drift is the other gate that has aborted this job: a new or changed page needs `python3 .github/scripts/sd-check.py --update-baseline` in the same commit (rule 9h in `SKILL.md`).
- `publish.sh` refuses a dirty `site/`, `site-tools/`, `functions/` or workflow tree — commit before shipping.
- `_redirects`/`_headers` are uploaded and parsed on every deploy; re-test `/ebook` -> 301 after a manual upload.

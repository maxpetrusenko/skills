# Config reference — the fast deploy lane

Everything a lane needs, with the **measured** TantraStudio values as known-good examples. Measured
2026-09-21 from the repo API (`gh variable list`, `gh secret list`) and from the running queue
container on the builder host (compose dir `/opt/gitea-mq`). Secret VALUES are never listed here —
names only; read values from Doppler/Keychain, never from the queue's `.env`.

## A. Repo variables (lane state — no commit needed to change)

| Variable | Measured value | Meaning |
| --- | --- | --- |
| `DEPLOY_LANE_ENFORCED` | `true` (set 2026-09-21T01:03:41Z) | arm the build/deploy actor gate + the untested-landing audit |
| `DEPLOY_LANE_ACTORS` | `tantra-studio-merge-queue[bot]` (2026-09-21T01:03:24Z) | comma-separated lane actors, **NO spaces** |
| `DEPLOY_BREAK_GLASS` | unset | `true` = deliberate emergency override of the gate |

Reading the actor to put in `DEPLOY_LANE_ACTORS`:

```
gh api "repos/<owner>/<repo>/actions/runs?branch=main&per_page=5" \
  --jq '.workflow_runs[] | "\(.id) \(.actor.login) \(.event) \(.head_sha[0:8])"'
```

The value is the App's bot login (`<app-slug>[bot]`) as it appears on the run the landing triggered.
Never the merge commit's committer (`GitHub <noreply@github.com>`).

## B. Repo secrets

Measured names (2026-09-21):

| Secret | Used by | Notes |
| --- | --- | --- |
| `CONTABO_SSH_KEY` / `_HOST` / `_USER` | deploy job (host pre-pull + image-id proof), fallback deploy | required |
| `COOLIFY_TOKEN` | deploy job (PATCH app image tag + POST deploy) | required if Coolify |
| `DOPPLER_TOKEN` | other app workflows | not lane-critical |
| `BUILD_HOST_SSH_KEY` / `_HOST` / `_USER` | **legacy** — the push path stopped using them when the build moved onto the builder's own runner | keep only while the ssh-based fallback exists |
| `NOTION_TOKEN_API_MCP`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_HOME_CHANNEL` | app workflows | not lane-critical |
| `GITHUB_TOKEN` | everything | automatic; `packages: write` for the build job, `actions: read` for the proof lookup |

## C. Queue config (measured from the running container)

Compose project `gitea-mq`, host dir `/opt/gitea-mq`, services `gitea-mq` (image
`gitea-mq:v0.1.0-tantra.1`, id `abfd322227da`), `db` (`postgres:17-alpine`), `cloudflared`
(`cloudflare/cloudflared:2026.9.1`, `network_mode: host`).

| Env | Measured value | Why |
| --- | --- | --- |
| `GITEA_MQ_GITHUB_REPOS` | `maxpetrusenko/TantraStudio` | the allowlist; **installation scope is the other half** |
| `GITEA_MQ_REQUIRED_CHECKS` | `verify` | must match the job key byte for byte |
| `GITEA_MQ_MERGE_LABEL` | `merge-queue` | entry label |
| `GITEA_MQ_BATCH_MAX` | `1` | batching lands merge commits; keep 1 for squash/rebase repos |
| `GITEA_MQ_CHECK_TIMEOUT` | `30m` | must exceed the worst-case gate INCLUDING queue wait |
| `GITEA_MQ_SKIP_QUEUE_IF_UP_TO_DATE` | `false` | do not land on the PR-level check alone |
| `GITEA_MQ_EXTERNAL_URL` | `https://mq.tantrastudio.app` | must equal the App's webhook URL byte for byte |
| `GITEA_MQ_GITHUB_APP_ID` | `5013084` | non-secret; this is where the acceptance run mints checks from |
| `GITEA_MQ_GITHUB_PRIVATE_KEY_FILE` | `/etc/gitea-mq/app.pem` | path only; never print the key |
| `GITEA_MQ_GITHUB_WEBHOOK_SECRET` | (name only) | App webhook signing secret |
| `GITEA_MQ_GITHUB_POLL_INTERVAL` | `60s` | fallback when a webhook is missed |
| `GITEA_MQ_IDLE_POLL_INTERVAL` | `15m` | idle re-canvass |
| `GITEA_MQ_LISTEN_ADDR` | `:8080` | published on the host loopback; the tunnel exposes it |
| `GITEA_MQ_CACHE_DIR` | `/var/cache/gitea-mq` | queue's own working cache |
| `GITEA_MQ_LOG_LEVEL` | `debug` | acceptance evidence lives in these logs |
| `GITEA_MQ_DATABASE_URL` | `postgres://gitea_mq:***@db:5432/gitea_mq?sslmode=disable` | name/defaults only |
| `GITEA_MQ_BISECT_MAX_STEPS` | upstream default (unlimited) | irrelevant at `BATCH_MAX=1` |

Read non-secret config from the **running container**, never from the secret-bearing `.env`:

```
docker inspect <svc> --format '{{range .Config.Env}}{{println .}}{{end}}' \
  | grep -E '^(GITEA_MQ_[A-Z_]+|BATCH_MAX|CHECK_TIMEOUT)=' | grep -viE 'key|secret|password|token'
# or, where the image has a shell:  docker exec <svc> sh -c 'printenv GITEA_MQ_REQUIRED_CHECKS'
```

(The `gitea-mq` image is scratch-based: `docker exec ... printenv` fails with "executable file not
found in $PATH", which is NOT a broken container — use `docker inspect` or the `db` container.)

## D. Runner labels

| Label set | Jobs | Concurrency |
| --- | --- | --- |
| `[self-hosted, linux, x86_64, contabo-builder]` | PR-head verify, main/candidate verify, gates, audit, browser suites | several runners; sharing is the point |
| `[self-hosted, linux, x86_64, contabo-deploy]` | image build, deploy, rollback, live gates | **one seat**; never put bookkeeping here |
| `[self-hosted, macOS, ARM64, mini]` | non-Docker workflows | not lane-critical |

Timeout convention (measured): gate-class jobs `15` min (n=120: median 5.1m, p90 6.6m, max 7.9m),
build `20`, deploy `30`, fallback build-and-deploy `45`, audit `10`.

## E. GitHub App permissions (queue)

| Permission | Level | Why |
| --- | --- | --- |
| Contents | read & write | push candidate branches, merge to trunk |
| Pull requests | read & write | read heads, comment, labels |
| Checks | read & write | read the required check, mint its own status |
| Commit statuses | read & write | same, for repos using statuses rather than checks |
| Issues | read & write | labels |
| Metadata | read | mandatory |
| Administration | read & write | **only** for ruleset auto-setup — omit where rulesets are unavailable |

## F. Labels and check names

| Name | Value | Where it must match |
| --- | --- | --- |
| entry label | `merge-queue` | repo label + `GITEA_MQ_MERGE_LABEL` |
| required check | `verify` | job key in PR-verify **and** main/candidate workflow + `GITEA_MQ_REQUIRED_CHECKS` |
| deploy job name | `Deploy to Coolify` (example) | graded by name by the live/audit gate |
| audit issue title | `untested landing on main` | deduped by exact title |
| candidate branch prefix | `gitea-mq/` | trigger globs, run classification, proof lookup |

## G. Workflow-level env (measured)

| Var | Value | Note |
| --- | --- | --- |
| `REGISTRY` | `ghcr.io` | |
| `IMAGE_NAME` | lowercase `owner/repo` | compute with `tr`, not `${VAR,,}` (bash 3.2 on one runner) |
| `COOLIFY_APP_UUID` | `sqg8nsbluilspwmnppzlkye2` | app-specific |
| `BUILD_HOST_DIR` | `/home/max/tantrastudio-build` | app-specific; legacy ssh path |
| `BUILD_MEMORY_MAX` / `BUILD_MEMORY_SWAP_MAX` | `5G` / `512M` | defence in depth on the build path |
| `BUILD_MIN_AVAILABLE_MB` / `BUILD_MIN_SWAP_FREE_MB` | `4000` / `256` | preflight admission control |

## H. What a NEW repo must set

1. `DEPLOY_LANE_ACTORS` (its own `<app-slug>[bot]`) and `DEPLOY_LANE_ENFORCED=false` until armed.
2. `GITEA_MQ_GITHUB_REPOS` += the new repo (installation must cover it too).
3. The repo's path manifest, toolchain commands, image inputs, container host/app id, status endpoint.
4. Its own runner labels if the hosts differ; keep the **one deploy seat** property.
5. Replace every `<PLACEHOLDER>` in the copied templates (`grep -c '<PLACEHOLDER>'` must be 0).

## I. Verification commands

```
gh variable list -R <owner>/<repo>                       # lane state
gh secret list   -R <owner>/<repo>                       # required secret names present
gh api repos/<owner>/<repo>/commits/<pr-head-sha>/check-runs --jq '.check_runs[].name'   # real check name
gh api /repos/<owner>/<repo>/actions/runners             # labels + busy flags
curl -sS -o /dev/null -w '%{http_code}\n' https://<queue-host>/healthz    # from OFF the box
```

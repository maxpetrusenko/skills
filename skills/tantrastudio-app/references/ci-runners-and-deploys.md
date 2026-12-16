# CI/CD runners and deploy paths

## The rule

**`mini-tantra` is for agents only.** Max's standing instruction (2026-09-14) is that the mini
should not be consumed by CI. TantraStudio CI runs on the Contabo builder box's own runners.
`mini-tantra` stays registered as a fallback but should be referenced by no workflow.

If you find a TantraStudio job pinned `runs-on: [self-hosted, mini]`, that is drift — move it.

## The runners

    mini-tantra        macOS ARM64   labels: self-hosted, macOS, ARM64, mini, macos-arm64
    tantra-builder-1   Linux X64     labels: self-hosted, Linux, X64, x86_64, contabo-builder
    tantra-builder-2   Linux X64     labels: self-hosted, Linux, X64, x86_64, contabo-builder
    tantra-builder-3   Linux X64     (observed serving publish-site.yml)

Builder runners live at `/opt/actions-runner/tantra-builder-{1,2}`, run as user `ghrunner`, and are
supervised by systemd units named
`actions.runner.maxpetrusenko-TantraStudio.tantra-builder-<N>.service`.

**When checking whether a runner exists, look in the right place.** `ssh builder` lands as `root`,
so `ls ~/actions-runner` finds nothing and `systemctl is-active github-runner` is inactive even
though two runners are running fine. Use `ls /opt/actions-runner/` and
`systemctl list-units 'actions.runner*'`. This mistake has already produced a false "there is no
runner on the builder" report.

**Check which runner a job actually landed on before reasoning about the policy.** A site run can
land on a builder runner even though the rule below says static-site CI does not belong there —
when you see that, the workflow's `runs-on` was changed or a label caught a different runner. Read
`runner_name` from the job before concluding either way.

## Scaling runners beyond this repo

The GitHub account is `maxpetrusenko` and its type is **User**, not an organization. GitHub
offers self-hosted runners at repository, organization and enterprise level — **never at user
level**. So every repo under the personal account needs its OWN registration, which is why the
builder carries `tantra-builder-{1,2}` scoped to this one repo.

Max does have orgs: `appDevelopment-tech`, `agent-persona`, `balance-vision`. **Org-level runners
are the scalable route** — one registration serves every repo in the org — but it requires the
repos to live in that org. Default to per-repo registration; propose an org move only when the
number of repos needing runners justifies it.

**Do not put static-site CI on the builder.** Cloudflare Pages deploys are `wrangler pages deploy`
— seconds of work, no Docker, no build cache worth sharing. Moving them to a self-hosted runner
buys nothing and costs maintenance plus attack surface. The builder is for work that needs it:
Docker/image builds, and heavy Linux-capable suites (Playwright) that would otherwise queue
behind a single runner.

**Security rule:** never attach a self-hosted runner to a repo that accepts untrusted fork PRs —
a runner executes repo code on Max's box. Keep it non-root (`ghrunner`) with no prod credentials.
All his repos are private so this holds today; do not break it later.

## Builder capability

    present: python3 3.12.3 (workflows assert >= 3.11), docker 29.8.0 (+buildx), git, curl, jq
    absent:  node, pnpm, npm, gh, no cached Playwright browsers
    6 vCPU / 11 GiB RAM / 175 GB free — idle most of the time; room for more runner instances

node/pnpm being absent is normally fine: `pnpm/action-setup@v4` and `actions/setup-node@v4`
install their own toolchains into the runner tool cache, which persists across runs.

**Playwright is the real risk on a bare Ubuntu box:** `playwright install chromium` can leave you
with a browser that will not launch for lack of system shared libraries. Use
`playwright install --with-deps chromium` (apt under the hood; the box has root). This affects
`browser-tests.yml`, `publish-site.yml`'s browser job and `fast-coolify-deploy.yml`'s two
report-only browser jobs.

`gh` is absent on the builder — any workflow that shells out to it will fail there.

## A self-hosted runner's TOOLCHAIN decides whether the deploy step runs

Green gates prove nothing about the deploy step when the box's own runtime is too old. `wrangler`
requires **Node ≥ 22**, and a builder runner carrying Node 20 gets 20-odd steps green and then:

    Wrangler requires at least Node.js v22.0.0. You are using v20.20.2.

Fix it by pinning the toolchain inside the job (`actions/setup-node@v4` with
`node-version: '22'`, which installs into the runner tool cache) or by installing Node 22 on the
box — never by letting the step pick up whatever `node` the box happens to expose. Any job that
runs a version-sensitive CLI (`wrangler`, `pnpm`, `node --test`) on a self-hosted runner must
assert its own runtime version instead of inheriting the machine's.

**A failed run does not tell you what production is serving — read the failing STEP.**

    gh api repos/<owner>/<repo>/actions/runs/<id>/jobs \
      --jq '.jobs[] | {name, conclusion, runner_name,
              failed: [.steps[] | select(.conclusion=="failure") | .name]}'

One site run showed 24 steps with only `Deploy to Cloudflare Pages` failed and `Ping IndexNow`
skipped, while the live bytes had in fact changed — a manual `wrangler pages deploy`, or an earlier
run, had put them there, and the failed step never uploaded anything. So: curl the served page and
compare size and content before claiming either that a deploy landed or that it did not, and never
re-run a deploy just because the run conclusion is red.

## Existing macOS workarounds are deliberate — do not remove them

These look like cruft and are not:

- `seo-indexing-gate.yml` and `publish-site.yml` avoid `actions/setup-python` on self-hosted
  runners because that action targets `/Users/runner/hostedtoolcache` — the GitHub-HOSTED macOS
  layout — and dies with `mkdir: /Users/runner`. They check the machine's `python3` directly
  instead. Harmless on Linux.
- `build-push-image.yml` uses `tr` rather than bash-only substitutions because the macOS runner's
  `/bin/bash` is 3.2 ("bad substitution").
- `build-push-image.yml` deliberately excludes `mini-tantra` from the image-build job — the prod
  VPS has already been OOM-killed by a build, so builds run on the builder only.

## Deploy paths — two different ones, do not mix them up

    marketing site (site/)  -> Cloudflare Pages project `tantra-studio`
                               `wrangler pages deploy site --project-name=tantra-studio --branch=main`
                               token: Doppler project `tantra-studio`, config `dev`
    app (Next.js)           -> Docker image on the builder -> ghcr -> Coolify on Contabo
                               workflows: build-push-image.yml, fast-coolify-deploy.yml

The app and the marketing site are separate pipelines with separate credentials. A change under
`site/` never needs the Docker path, and an app change never deploys the marketing site.

## Deploy-lane coalescing

Both `build-push-image.yml` and `fast-coolify-deploy.yml` carry a job-level concurrency block on
the deploy job:

    concurrency:
      group: deploy-prod
      cancel-in-progress: false

This is intentional and correct. Omitting `queue` gives GitHub's default `single` behaviour, which
replaces the *pending* run while letting the in-progress one finish — so a burst of pushes
coalesces into one deploy of the newest commit. Adding `queue: max` would be wrong: it makes every
queued run execute in turn, i.e. N sequential deploys. The build job's concurrency is deliberately
left decoupled so every commit still builds.

## Querying GitHub when the Mac's DNS misbehaves

If `gh` fails with `x509: certificate signed by unknown authority`, the OS resolver cache is
serving a bad address (a transient gateway/captive-portal event is the usual cause — the Mac's
resolver #1 is Tailscale MagicDNS, #2 the AT&T/ARRIS gateway). `dig` bypasses the cache, so `dig`
will show the correct IP while `curl`/`gh` do not — that mismatch is the tell. Fix with
`sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`, or just work around it by running
API calls from the builder box, which has its own clean network path:

    gh auth token | ssh builder 'read -r T; curl -sS -H "Authorization: Bearer $T" https://api.github.com/...'

Never disable TLS verification to work around this.

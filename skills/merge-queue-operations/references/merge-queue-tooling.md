# Merge-queue tooling: what to adopt, and what rules it out

## Step 0 — verify a candidate before you trust its README

Stars and a README claim nothing about maintenance. Query the API and read the fields that matter (archived, pushed_at, license, open issues):

```sh
curl -sS https://api.github.com/repos/<owner>/<repo> | python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('full_name'),d.get('stargazers_count'),'archived=',d.get('archived'),'pushed=',d.get('pushed_at'),'license=',(d.get('license') or {}).get('spdx_id'),'issues=',d.get('open_issues_count'))"
```

A 404 on a repo you were told exists means it is gone, private, or was never public — say so instead of repeating the recommendation. Archived = read the design, do not build a dependency on it.

## The landscape, by the constraint it actually satisfies

**GitHub native merge queue.** Enabled as a branch-protection / ruleset setting (`Require merge queue`, plus `merge_group` events in the workflow triggers). It therefore requires a protected branch and required status checks. Check whether that is even possible before proposing it: `gh api repos/<owner>/<repo>/branches/main/protection` → 403 "Upgrade to GitHub Pro…" (or 401/404 with no auth) means unavailable, and on a private repo on a free personal plan it is unavailable. A public mirror or a plan upgrade is the only path to it; do not present it as a config toggle.

**Mic92/gitea-mq** — Go, one service + Postgres + a forge App; Gitea/GitHub/Forgejo. Enqueues via a label or the auto-merge button (no bot commands), creates `gitea-mq/<pr>` merging the PR into the target, runs CI there, marks its own status, performs the merge. Has batching, skips its own run when the head of the queue already contains the target tip, and supports stacked PRs. The label path is what makes it attractive where the platform cannot require checks. Cost: Postgres, an App private key, and a publicly reachable webhook endpoint.

Mechanics to settle before you promise it (all from its README, and each one changes the rollout plan):

- `GITEA_MQ_REQUIRED_CHECKS` supplies the required check contexts when branch protection has none — that is the whole reason it works on a plan without protected branches, and it means the check name must match byte for byte.
- Commas are its list separator, so a gate job literally named `Test, typecheck, lint, build` cannot be expressed in that variable. Rename the job (e.g. `verify`) before configuring the queue.
- With `BATCH_MAX != 1` it tests up to N queued PRs on one `gitea-mq/batch/<id>` branch and fast-forwards the target on green; on red it bisects (split, retest the first half from the CURRENT tip, land passing halves, eject the failing singleton). A semantic conflict split across halves can land BOTH, so keep the batch modest.
- Batching lands merge commits regardless of the repo's configured merge method, so a squash-or-rebase repo must stay at `BATCH_MAX=1`. `GITEA_MQ_BISECT_MAX_STEPS` defaults to unlimited.
- `CHECK_TIMEOUT` (default 1h) must exceed the worst-case gate INCLUDING queue wait, or the timeout itself ejects an innocent PR. Never put a heavy report-only suite in the required list.
- `GITEA_MQ_SKIP_QUEUE_IF_UP_TO_DATE=true` (default) lands an already-rebased PR on the strength of its own PR-level check, so the PR workflow must post the SAME check name the queue requires or those PRs sit pending forever.
- Its GitHub App asks for Administration read & write in order to create a `gitea-mq` ruleset on the default branch, and the README states auto-setup is SKIPPED when that permission is absent. On a repo where rulesets are unavailable, omit that permission deliberately: no ruleset is attempted and nothing depends on branch protection.
- The App pushes `gitea-mq/**` branches, so every OTHER workflow needs `branches-ignore: ['gitea-mq/**']` (and the gate needs `branches: ['gitea-mq/**']`) or each batch re-triggers the whole pipeline — including the heavy suites you just moved off the critical path.
- It needs a real Postgres plus either a publicly reachable `GITEA_MQ_EXTERNAL_URL` or polling, and its private key is a trunk-write credential: run it as its own unix user or container, never on the same user that executes PR code on the CI box.
- Its first-run log is the wiring checklist: `listen=:8080 repos=[...] poll_interval=...` says what it believes it serves, and `WARN auto-setup failed repo=... error="github: no installation covers <owner>/<repo>"` means the App is not installed there — so "no ruleset call in the log" proves nothing until that install exists. A rejected hook sync logs `update app hook config: PATCH ... 404 Not Found`, which means the App has no webhook AT ALL yet (a settings-UI step), not that its token is wrong. The inverse reading is the trap: a startup with NO such line means the hook already existed and the tool has just synced its url, secret and content type (`PATCH /app/hook/config` succeeds only once a hook object exists), so never hand over UI steps on the strength of that log — establish live-ness from the provider instead (`GET /app/hook/deliveries` with recent `status_code` 200s, and an unsigned `POST` to the endpoint answering 401).

**uber/submitqueue** — Go, Apache-2.0, actively developed. A true speculative submission queue: rebases/validates several changes in parallel against predicted future states of HEAD, isolates the offending change on failure and retries the rest. Providers: fake, local bare git, and real GitHub PRs. Runs as gateway + orchestrator + runway + MySQL (docker compose). Right answer for a deep queue and plentiful runners; heavy for a single repo, and its landing target is a branch push, so it sits IN FRONT of the existing deploy trigger rather than replacing it.

**Forward-Future/DeployBot** — Python CLI (pip from git) + optional MCP server, drives everything through `gh`. Authority lives in labels plus authenticated comments; it records deploy intent, freezes bursts, promotes the exact reviewed head, follows trunk through production, and pauses after failures. `deploybot status --json|doctor|metrics|inspect <pr>`. Aimed at coding agents (Codex/Claude/Cursor/MCP) acting while a human names the merge word — the closest thing to a queue FOR a multi-agent PR flow. Young; pair it with a rollback path.

**funador/claude-code-merge-queue** — npm, MIT, no runtime deps. A LOCAL lane queue for parallel coding agents: git-worktree lanes with per-lane ports, serialized land/build/test so push races and duplicate heavy builds cannot happen, a worktree-create hook, promote script, integration branch plus optional production branch. Solves the agent-side race, NOT trunk skew; cheap to trial without touching the forge.

**zaptech-dev/fila** — tiny and bors-inspired: enqueue by comment, batch or sequential strategies, merge each PR into one integration ref, run CI once, fast-forward trunk. Read it as the minimal reference implementation of rules 1-6; do not depend on a single-maintainer project for trunk.

**bors-ng** — the origin of batch + bisect, archived and feature-frozen upstream (self-hostable via Docker + Postgres if you must). Read the design (staging branch, batch rollups, `bors.toml`); do not adopt it for new work.

**kubernetes/test-infra (Tide/Prow)** — batch merging with a real queue and retesting pool, but it wants a Kubernetes control plane. Justified only if that cluster already exists.

**chdsbd/kodiak** — actively maintained, but it is auto-update + auto-merge on labels, NOT a batching merge queue. Do not select it for this problem; it does not reduce runs per landing.

**Zuul** — speculative queue with adaptive concurrency (its window grows and shrinks like congestion control) and nodepool-backed executors. The most capable, the heaviest, and it belongs to the Gerrit/opendev ecosystem; only worth it inside that ecosystem.

## Decision shortcut

1. Can this repo REQUIRE checks (branch protection / ruleset anyway)?
   - No → the native queue is out and every candidate must work without required checks: prefer a label-driven App (gitea-mq), an agent-native CLI queue (DeployBot), or the repo-native train below.
   - Yes → the native merge queue is the smallest correct answer; reach for Zuul/Prow only at real multi-repo scale.
2. Are runners scarce or plentiful? Scarce → batch (rules 4-5). Plentiful and the queue is deep → speculation is worth its discarded builds.
3. Who opens the PRs — humans or agents? Agent-created PRs need something that reads labels/comments and can act through `gh` (DeployBot, gitea-mq), and the agents must be told the rule that they do not write trunk.

## The repo-native fallback (no new service)

When nothing fits the constraints, two workflow files in the repo are enough: an enqueue workflow triggered by the label (or `workflow_dispatch` with a batch id), and a single train job that merges the pinned heads into `train/<batch-id>`, runs the train-only suite on the existing self-hosted runners, then either pushes trunk or bisects the batch and re-runs the halves. Roughly 200 lines, no database, no webhook endpoint, and it reuses the runners already paid for. State the trade honestly: it is authoritative by convention only (rule 6), and it must never be the thing that writes trunk during the prototype — prove it on a scratch branch first with `actionlint` clean.

## Providing the publicly reachable webhook endpoint

The one infrastructure dependency with no upstream default is a public HTTPS hostname that
reaches the container. A Cloudflare tunnel created over the API is the shortest path when the
host has no `~/.cloudflared/cert.pem` (a remote-managed token tunnel does not imply the local
`create`/`route dns` subcommands work). Same recipe for a preview and for a permanent host;
only the cleanup differs.

- **Auth: the account's Global API Key**, sending `X-Auth-Email` **and** `X-Auth-Key` on every
  call. The key alone answers `{"code":9106,"message":"Missing X-Auth-Email header"}`, and that
  companion email is a separate credential which may live in a DIFFERENT project/config than the
  key — enumerate secret NAMES across every project and config before reporting a credential as
  missing. A scoped token that can *list* zones and tunnels still cannot *create* one
  (`{"code":10000,"message":"Authentication error"}`); retry with the Global Key before asking
  the user for a new token, because the ask is usually unnecessary.
- **Sequence** (list first — a second create leaves an orphan tunnel nobody routes to):
  `POST /accounts/{acc}/cfd_tunnel {"name":..,"config_src":"cloudflare"}` →
  `GET .../cfd_tunnel/{id}/token` (connector token; keep it in the secret manager, not in the
  compose file) → `PUT .../cfd_tunnel/{id}/configurations` with ingress
  `[{hostname, service:"http://localhost:8080"}, {service:"http_status:404"}]` (remote-managed,
  so there is deliberately no local `config.yml`) → `POST /zones/{zone}/dns_records` CNAME
  `<sub>` → `{id}.cfargotunnel.com`, proxied.
- **Run the connector inside the queue's own compose stack** as a `cloudflared` service with
  `command: tunnel --no-autoupdate run`, `restart: unless-stopped`, and **`network_mode: host`** —
  required because gitea-mq publishes `127.0.0.1:8080` on the host, so `localhost` only resolves
  in the host's network namespace. Gate the edit with `docker compose config -q` before `up -d`:
  appending a service with `cat >> docker-compose.yml` lands it under the LAST top-level key
  (usually `volumes:`) and compose rejects the file with
  `volumes.<name> additional properties 'image','restart',... not allowed`.
- **The hostname must equal the queue's `GITEA_MQ_EXTERNAL_URL` byte for byte**, or the URL the
  queue advertises — the one pasted into the App's webhook field — resolves to the wrong place
  and the failure looks like a provider bug rather than a typo.
- **Verify from OFF the box**:
  `curl -sS -o /dev/null -w '%{http_code}' https://<host>/healthz` → `200`, plus
  `Registered tunnel connection` once per edge in the connector log. A local 200 on the host
  proves nothing about the path an external webhook takes.

## Building and shipping a patched queue image

When the queue needs a local patch, the patched image plus an uncommitted tree is operational
debt: fork the upstream, commit the patched files on a branch, tag the built image
`<upstream-version>-<project>.<n>`, `docker save | gzip` a tarball that `docker load` restores,
and pin compose to that tag with the source commit and image id in a comment — production
recovery must not depend on the upstream maintainer accepting the patch.

- **Strip AppleDouble files before the build.** Copying or tarring a source tree from macOS
  carries `._<name>` shadow files into the build context (and `.DS_Store` with them). A migration
  runner that parses its version out of the filename then dies —
  `could not parse SQL migration file "migrations/._001_initial.sql"` /
  `strconv.ParseInt: parsing ".": invalid syntax` — and the service crash-loops before it ever
  serves, which looks like a broken patch rather than a packaging artifact. Gate the build with
  `find <tree> -name '._*' -o -name '.DS_Store'` (must print nothing) and clean the context;
  do not patch the parser.
- **Recreate only the service you changed**: back the file up first
  (`cp -a docker-compose.yml docker-compose.yml.bak-<reason>-$(date +%s)`), check it parses with
  `docker compose config -q`, then `docker compose up -d --no-deps <service>`.
- **Compare image IDs, not tags, before claiming which artifact ran**: `docker ps` reports the
  tag, while `docker inspect <container> --format '{{.Image}}'` reports the id — verify the id
  belongs to the tag you built, so acceptance evidence names an immutable thing.
- **Read non-secret config from the container**, not from the queue's `.env`
  (secret-bearing and blocked): `docker exec <svc> sh -c 'printenv <VAR1> <VAR2>'` — this is also
  where the App ID for minting check runs comes from.

## App installation scope: getting the lane onto another repo

A queue's discovery source only sees repositories its App installation covers, so adding a repo is
an installation change PLUS a config entry (SKILL.md rule 20). The installation half is the step
that resists automation:

- **A user-owned App cannot be granted a repo by API.**
  `PUT /user/installations/<id>/repositories/<repo_id>` answers
  `403 {"message":"You do not have permission to modify this app on <owner>"}` for a classic PAT
  **and** for the App's own user-to-server token; an App JWT answers `401 Bad credentials`. The same
  user token READS scope fine (`GET /user/installations/<id>/repositories` → 200), so read-back is
  available even when the write is not. An **org-owned** App does accept the write — re-homing the
  App under an organisation is the durable fix when repo grants have to be programmatic.
- **For a user-owned App, hand over a numbered UI step, then verify from the API**:
  `<github>/settings/installations/<installation_id>` → Repository access → *Only select
  repositories* + the repo (minimal scope) or *All repositories* → Save. Confirm with
  `GET /installation/repositories` (installation token) **and** the queue's startup `repos=[...]` /
  `managed=N` line — the click is not a measurement.
- **Blast radius is the config allowlist, not the installation.** "All repositories" on the
  installation still leaves the queue acting only on the repos in its own list; say so when the
  user weighs the two UI options, so the choice reads as credential scope rather than as what the
  lane may touch.
- **Minting a user-to-server token (device flow) needs the App setting first**:
  `POST /login/device/code` → `400 device_flow_disabled`, and enabling it is UI-only — `PATCH /app`
  answers 404 for an App JWT, exactly as it does for `hook_attributes`, so the App's own settings
  endpoint is a dead end for every plausible "just automate the toggle" idea. Once enabled: start
  the flow, show the user the `user_code` (it is a pairing code, not a credential), poll
  `POST /login/oauth/access_token` with
  `grant_type=urn:ietf:params:oauth:grant-type:device_code` from the host holding the client secret,
  and keep the resulting token out of the transcript (`chmod 600` on that host). It authenticates as
  the owner and reads installations, but it does not unlock the user-owned-App grant above.

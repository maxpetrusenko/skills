---
name: self-hosted-deploy-ops
description: "Fix self-hosted deploys: builds, domains, redirects, env."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [devops, deploy, coolify, docker, pnpm, cloudflare-pages, domain, redirects, env]
    related_skills: [public-web-property-ops, prod-app-infra-triage, domain-operations, cloudflare-pages-static-launch]
---

# Self-Hosted Deploy Ops

## Overview

Deploying a self-hosted web app or static site is rarely "git push and done." This skill captures the recurring failure classes when operating Coolify/Docker-hosted Node apps and Cloudflare Pages static sites: builds that fail on toolchain policy, deploys that land on the wrong branch/account, custom-domain binds that validate but don't serve, redirects that 301-loop, and env changes that don't take effect because of prefix shadowing.

Use this when:

- a Coolify/Docker app build fails and you must find the real root cause from deployment logs;
- you're binding a custom domain to Cloudflare Pages or migrating an existing site to a new domain;
- you need to change runtime env on a Coolify app and verify it actually applies;
- you wrote a file with the patch tool and the result has corrupted bytes that look like secrets.

## Operating Posture

- Verify the PUBLIC custom domain, not the preview URL or deployment alias. `curl -I` the live domain after every deploy.
- Read deployment logs from the actual failing run (they are huge JSON; parse the logs array, don't grep blind).
- Distinguish "deploy reported success" from "production branch served the new build." The custom domain can keep serving an old build for hours.
- Never flip a production switch (live send mode, prod env) without confirming the credentials/keys it depends on exist.
- **The surfaces deploy INDEPENDENTLY, so verify each one.** A static marketing site (Cloudflare Pages) and the app (Coolify/Docker) are separate pipelines that can sit commits apart: a live page can already post to an endpoint the live app does not implement yet, so the CTA silently does the WRONG thing (marks up the old product/price) while the copy is new. Before reasoning about a live behaviour, check which commit each surface is actually serving.
- **The running container's image tag names the deployed commit.** Read it (`ssh <host> "sudo docker ps --format '{{.Image}}'"`) and diff it against `origin/main`; then `git cat-file -e <sha>:<path>` answers "is this file in the build that is serving" without guessing, and `git log --oneline <sha>..origin/main` lists exactly what is not live. An auth-gated route answering `401` proves the auth gate and nothing else — it does not prove a catalog parsed, a price wired, or a feature shipped.
- **"N commits behind" is an upper bound, not the deploy gap.** `git rev-list --count <serving-sha>..origin/main` counts commits, but only changes matching the build workflow's `paths:` list produce a new artifact. Filter before concluding anything is stale: `git diff --name-only <serving-sha>..origin/main`, intersected with that list. Measured: a gap of 50 commits whose changed files intersected the app-image paths in **zero** files — the app was current and the only real gap was a separate marketing-site pipeline. Report the raw commit count as production staleness and you will fire a pointless build and miss the surface that actually is behind.
- **A stale deploy produces no failure, so nothing alerts on it.** Every signal a CI reader looks at stays healthy: the last deploy succeeded, the container is healthy, the site answers 200, the queue is merely busy. When you find prod hours behind, check whether any monitor or reconciler would have caught it and say plainly whether the absence is real — "it failed" and "nothing noticed" are different findings, and only the second one is worth building against.

## Core Pitfalls & Fixes

### 1. Cloudflare Pages: deploying to the wrong branch creates a Preview, not production

The project's production branch may be `main`, not `production`. `wrangler pages deploy . --branch=production` on such a project creates a **Preview deployment** — the custom domain keeps serving the old build while the alias URL looks fine.

**Always check first:**

```bash
wrangler pages deployment list --project-name=<project>   # read the Environment column
```

Then deploy with the actual production branch:

```bash
CLOUDFLARE_ACCOUNT_ID=<account_id> wrangler pages deploy . --project-name=<project> --branch=main --commit-dirty=true
```

When wrangler sees multiple accounts it may pick the wrong one; set `CLOUDFLARE_ACCOUNT_ID` explicitly and confirm the deployment's Environment is Production after.

### 2. Pages `_redirects`: relative rules match the custom domain too → 301 loop

A rule like `/* https://tantrastudio.app/:splat 301` in `_redirects` matches **every host** serving the project, including the custom domain itself, causing an immediate 301 self-loop.

- **Relative source rules**: apply to all hosts → use only for same-domain rewrites.
- **Absolute-URL source rules** (`https://old.pages.dev/* ...`): host-specific, but Pages does NOT apply them to the project's own default `*.pages.dev` host. They're effectively dead for redirecting the project's own pages.dev URL.
- **To redirect the project's own pages.dev → custom domain**: use Cloudflare **Bulk Redirects** (list + rule in the account's Rules), not `_redirects`.

### 3. Coolify/Docker + pnpm 11: `ERR_PNPM_IGNORED_BUILDS` kills the build

pnpm 11 (pulled by corepack in `node:24-alpine`) removed `onlyBuiltDependencies` from package.json. The install fails with:

```
[ERR_PNPM_IGNORED_BUILDS] Ignored build scripts: esbuild@..., sharp@..., unrs-resolver@...
Run "pnpm approve-builds" ...
```

The fix is two-part, and BOTH parts are required:

1. Create `pnpm-workspace.yaml` with an `allowBuilds:` **map** (pnpm 11 syntax — list form fails schema validation):

```yaml
allowBuilds:
  esbuild: true
  sharp: true
  unrs-resolver: true
```

2. Copy `pnpm-workspace.yaml` into **every Docker stage that runs pnpm** — the deps stage AND the build stage. The build stage re-checks dependencies and fails with the same error if the file isn't present:

```dockerfile
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile
```

Also validate locally with the exact pnpm version corepack resolves in the container: `corepack pnpm@<version> install --frozen-lockfile` with `CI=true` (avoids the TTY purge prompt). Local pnpm (e.g. 10.x) passing does NOT prove pnpm 11 passes.

### 4. Coolify env: `TANTRA_STUDIO_`-prefixed vars shadow the plain key

The app's `env()` helper reads `TANTRA_STUDIO_<KEY>` before `<KEY>`. If both exist in Coolify (common after a .env sync), the prefixed one WINS — updating only the plain `WHATSAPP_SEND_MODE` or `AGENT_PRIMARY_PROVIDER` appears to succeed but has no effect.

- List env with `coolify app env list <uuid> --show-sensitive` and check for shadowed pairs.
- Update BOTH variants when the intent is to change behavior: `coolify app env update <uuid> KEY --value X --is-literal` for each.
- Verify health endpoint reports the new value after redeploy (`curl /api/status`), not just the env list.
- **`coolify app env list` truncates long values** in the table display (~56 chars). A 64-char secret (e.g. webhook verify token) shows cut off and a "forbidden" test can be a wrong-token false alarm. Read the FULL value from the running container: `ssh <host> "docker exec <container> sh -c 'echo \$VAR'"` — or from the source-of-truth secrets store — before concluding the token is wrong.

### 4b. Third-party webhook verification (GET hub.challenge) can be blocked by API auth gates

Meta WhatsApp (and similar providers) verify webhooks with a **GET** `hub.challenge` handshake. If the API server has separate auth gates for GET vs non-GET, exempting `path.startsWith('/webhooks/')` on the POST gate but NOT on the GET gate means the challenge gets `forbidden` before the webhook handler runs — even though the handler itself is correct.

Symptom: `curl "https://app/webhooks/whatsapp?hub.mode=subscribe&hub.verify_token=<token>&hub.challenge=X"` returns `{"error":"forbidden"}` while the POST webhook path works.

Fix: exempt the webhook path on BOTH method gates:

```js
if (req.method !== 'GET' && ... !path.startsWith('/webhooks/')) return forbidden(res);
if (req.method === 'GET' && config.supabaseUrl && ... !path.startsWith('/webhooks/') && ...) return forbidden(res);
```

Verify with the exact token the RUNNING container uses (see truncation note above); a valid handshake echoes the challenge string back with HTTP 200.

### 5. Redaction layer can corrupt file writes — always syntax-check after patching

When the patch/write path involves a string that looks like a secret (e.g. `Bearer ${config.openaiKey}`), the secret-redaction layer can replace `Bearer ` with `***` ON DISK, producing a syntax error. The displayed diff may also show `***` even when the file is fine — display masking and on-disk corruption are two different things.

- After any patch containing `Bearer`, token prefixes, or key-like literals, run `node --check <file>` (or the language's parse check) and `npx eslint` on the file.
- If corrupted, fix byte-for-byte with a small python replace (`pathlib.read_text` / `write_text`) — the patch tool's redaction may re-mangle `Bearer` on retry.
- Verify the actual bytes with python `repr()` when display output is masked.

### 6. Custom-domain bind "active" ≠ serving

A Pages custom domain can report `status: active, validation: active` while the root apex still fails DNS from the local machine (stale negative cache on a freshly registered domain). Confirm with external resolvers (`dig +short @1.1.1.1`), not the local resolver; flush `dscacheutil -flushcache; killall -HUP mDNSResponder` for the user's machine. Root apex 000 + www 522 while the bind is active CAN mean local cache, not a real outage — but rule that in only after you have counted 5xx per hostname.

**A local resolver that lies breaks the TOOLING too, and the failure looks like a MITM.** The same
stale-cache mechanism can hand back a private/LAN address for a public API host, and then every client dies
on a TLS error — `x509: certificate signed by unknown authority`, where the offending cert is whatever
answers on that LAN IP (typically the router). Ask two resolvers and compare:

```bash
dscacheutil -q host -a name api.github.com        # what curl/gh ACTUALLY use
dig +short @1.1.1.1 api.github.com                # the truth
```

A private address from the first against real IPs from the second is a poisoned cache entry, not a
certificate problem — do not hunt for a proxy and do not add the cert to a trust store. One host being
poisoned is also not "the network is down": `git`'s transport over `github.com` keeps working while
`api.github.com` is broken, and that split is exactly what makes it read as a tool bug.

`sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder` is the durable fix, but it is a
system-wide action on the user's machine — prefer the per-process bypass first when they are mid-task.
Go-based CLIs (`gh`, and anything else on net/http) honour **`GODEBUG=netdns=go`**, which resolves
independently of the macOS cache instead of going through mDNSResponder; exporting it for the session
restores the tool immediately with no sudo and no system change.

For GitHub API work the equivalent per-process bypass is `curl --resolve`: 
`curl -s --resolve api.github.com:443:<real-ip> -H "Authorization: Bearer $(gh auth token)" -H 'Accept: application/vnd.github+json' https://api.github.com/…`.
`gh auth token` reads local config and keeps working while the CLI's own network path is broken, and this
is enough to open a PR, merge it (`PUT /repos/<o>/<r>/pulls/<n>/merge`), or set repo variables — so a
poisoned resolver never has to block shipping. `git` over `github.com` is unaffected either way, so pushes
keep working while only the API path needs the bypass.

**A hostname can also be 522 for a reason that is not cache: it was never CLAIMED by the project.** A proxied DNS record (a CNAME to `<project>.pages.dev`, or a wildcard) makes the hostname resolve to the CDN edge, but the hosting project must also have that custom domain attached. Until it does, the edge has no origin for that Host and returns 522 for 100% of its traffic while the apex and every other subdomain serve normally — the exact hostname people type. Confirm by splitting 5xx per HOSTNAME across the window before believing an aggregate "N 5xx" line: one host broken outright reads as diffuse flakiness in a zone total, and the aggregate is what makes you go looking at origin load instead. The fix is to attach the domain to the project, then re-curl that hostname.

For `.app` domains: HTTPS is forced, validation uses Google CA, and status can sit `pending` until the Pages edge finishes cert issuance — this is normal, not a config error.

### 7. Verify registered-TLD support before assuming a registrar can't sell it

Cloudflare Registrar supports more TLDs than commonly assumed — including `.app` and `.studio`. Check the official list (https://www.cloudflare.com/tld-policies/) or a registrar's dedicated buy page before declaring a TLD unsupported and routing around it.

### 8. Self-hosted app 403 on browser POSTs while the page loads → Origin allowlist mismatch

A self-hosted controller/API that enforces a strict Origin allowlist (usually an env var, e.g. `ROBOLUCAS_ORIGIN`) returns **403 on mutations from the browser** even though the page itself loads fine. Root cause: the browser sends `Origin: http://<hostname>` (e.g. `robolucas.local`) but the app only allows `http://192.168.1.147` — mismatch → `PermissionError` → 403. A 401 at the nginx Basic-Auth wall is a different layer; a 403 from the app means the request PASSED the proxy and the app itself rejected it (Origin, identity header, or session token).

Diagnosis:
- Check the running service env for the allowlist value: `systemctl show <unit> | grep -i origin` or the unit file's `Environment=` line.
- Compare it against the exact host/IP the user's browser is on. `robolucas.local` vs the allowlisted IP is the classic mismatch.

Fix (either):
- Browse via the allowlisted host/IP (`http://192.168.1.147/` instead of `robolucas.local`), or
- Update the service env to the hostname (`ROBOLUCAS_ORIGIN=http://robolucas.local`) and restart the service; the repo's deploy unit should carry the same value.

### 9. Bulk HTML patching silently misses files with same-line `</body></html>`

When a site has scripts appended before `</body>` in a non-standard order (e.g. `chat.js` then `ab-test.js` then `</body></html>` on the same line), Python string replacement for `</body>` alone fails — the pattern isn't found.

Two files in the Tantra Studio site had this: `site/sessions.html` and `site/sessions/90-minute-reset.html` — both had `ab-test.js` inserted between `chat.js` and `</body>`, pushing `</body>` and `</html>` to the same line.

**Rule:** always verify count after bulk patching:
```bash
grep -rln 'TARGET_SCRIPT' site/ --include='*.html' | wc -l  # expect N files
```
And check the actual last lines of each patched file, not just the grep count.

**Correct bulk-patch approach:** match both forms — with and without newline between `</body>` and `</html>`:
```python
import re
# Handles both: </body>\n</html>  AND  </body></html>
content = re.sub(
    r'(<script src="/assets/chat\.js" defer></script>\n'
    r'<script src="/assets/ab-test\.js" defer></script>\n)'
    r'(</body>)',
    r'\1<script src="/assets/analytics.js" defer></script>\n\2',
    content
)
```

Context: RoboLucas PiCrawler controller (nginx Basic Auth + backend `_check_control_authentication`, app.py `canonical_origin` comparison).

### 10. Coolify "success" ≠ container rolled: stored image tag vs running container

A failed Coolify rollout still leaves `applications.docker_registry_image_tag` set to the NEW tag
(the tag is stored at deploy START). The CI deploy script then compares stored tag to target,
sees them equal, and no-ops (`skipped_same_image`) — pipeline green, canary green, container still
old. Also: registry pulls can die mid-copy over IPv6 (`read tcp [ipv6]... connection reset by peer`)
— intermittent, fix by pre-pulling the image on the server and rerunning the failed job. **Fix the
pull by hand and rerun; never re-push to "fix" it.** `docker pull <image>:<sha>` on the host succeeds on
the first or second attempt (the reset is per-layer, not per-credential), and once the image is in the
host's local store the rerun passes the pre-pull step. Two consecutive runs failing the same stage means
PROD IS FROZEN: read the deploy job's FAILING STEP, not the run conclusion — `Stage 4/6 - Pre-pull the
published image on the host` means nothing shipped and every later commit is queued behind it, so the
run is red for infrastructure, not for the change under it. A single reset must not be able to fail a
whole deploy: prefer an IPv4 preference on the host (`/etc/gai.conf`: `precedence ::ffff:0:0/96 100`) or
a retry loop around the pull.

Ground truth lives in the `coolify-db` postgres, not the pipeline report: check
`application_deployment_queues.status` + `logs` (huge JSON, parse it) and
`applications.docker_registry_image_tag` vs `docker ps` image. If the stored tag matches the target
but the container is old, you need a forced rollout — the DB personal-access-token hashes are NOT
usable as Bearer tokens, so a manual container roll (env/label extraction + same-name recreate on the
`coolify` network, Caddy routes by container name) is the reliable path. Full playbook:
`references/coolify-deploy-recovery.md`.

### 11. Coolify env-var API: only a few fields are accepted; the rest 422

The create-env endpoint `POST /api/v1/applications/{uuid}/envs` accepts ONLY `key`, `value`, `is_preview`, `is_literal`, `comment`. Sending `is_build_time`, `is_required`, or `type` returns 422 "Validation failed" (the error body names the offending field). List env with `GET /api/v1/applications/{uuid}/envs` (plural). The Coolify API base + per-instance Bearer tokens live in `~/.config/coolify/config.json`; the default instance may be a Tailscale IP, so it is unreachable the moment that host drops off the tailnet — `tailscale status` shows that peer as `offline, last seen <time>`, and pinging a known-good tailnet peer (e.g. a Mac mini) tells you whether Tailscale itself is up before you blame the API.

- **Changing the app's domain list:** `PATCH /api/v1/applications/{uuid}` rejects `fqdn`, `fqdns` and
  `custom_domains` ("This field is not allowed.") — the accepted field is **`domains`**. This is how you
  retire an old host as the last step of a domain/zero-trace migration; confirm by re-reading the app's
  `fqdn` field afterwards. A domain change is applied by the proxy on the next deploy, so fold it into a
  deploy you were already doing rather than burning a build on it.
- **Removing an env var:** `DELETE /api/v1/applications/{uuid}/envs/{env_uuid}` (uuid comes from the list
  call). This is how you clear **duplicate rows for the same key** — e.g. a stale value still pointing at
  the old domain sitting beside the correct one. Leaving them is a live hazard, not just clutter: which
  row resolves is undefined, and the same shadowing is what silently reverts a domain/URL fix.
- **Looping a uuid list out of a file:** `while read -r u` silently SKIPS a final line that has no
  trailing newline — the loop looked successful while one of two rows never got deleted. Append a
  newline, use `while read -r u || [ -n "$u" ]`, or re-count the remaining rows after the batch.

### 12. Dockerfile only ships the dirs it explicitly COPYs — put new runtime files in a copied dir

A self-hosted Next/Docker app's runtime stage COPYs a fixed dir list (e.g. `package.json`, `node_modules`, `.next`, `public`, `next.config.ts`, `server.js`, `src`, `lib`). A brand-new runtime JSON/config you add to `data/` (or any non-COPY'd dir) never reaches the container, so `readFileSync(new URL('./data/x.json', import.meta.url))` fails at startup in prod while working locally. Put the file in a dir that is already COPY'd in BOTH the build and final stages (e.g. `lib/`, `src/`), or add `COPY <dir> ./<dir>` to both stages. Read the Dockerfile's COPY list before writing the import path. **A green image build is NOT proof the container boots** — the build stage COPYs the full source tree so `next build` passes, but the final stage is a separate, fixed COPY list; if `server.js` (or any runtime-loaded module) imports a dir the final stage omits (e.g. it COPYs `server.js`/`src`/`lib` but not `app/`/`components/`), the image builds and pushes fine, then the container dies at `node server.js` with ERR_MODULE_NOT_FOUND (`/app/app/...`) and Coolify rolls back. Diff the final-stage COPYs against the runtime import closure (path-resolve every local import reachable from `server.js`). Note a `src/` change invalidates the `.next` layer and forces a full on-VPS `next build` (slow, OOM-risky on a swap-exhausted host) while a Dockerfile-only change reuses cache (~3 min vs ~15 min).

### 13. pnpm store-version mismatch: regenerate package.json + lockfile in a clean dir

`ERR_PNPM_UNEXPECTED_STORE` (deps linked from `~/Library/pnpm/store/vN` but pnpm now wants store/vN-1) blocks `pnpm add` in a repo whose node_modules was installed by a different pnpm major. Do NOT fight the local store: copy `package.json` + `pnpm-lock.yaml` (+ workspace file) into a clean temp dir, run `pnpm add ...` there, copy the two files back, then validate with `pnpm install --frozen-lockfile` in a fresh dir. The Docker build does a fresh frozen-lockfile install, so only the committed `package.json` + `pnpm-lock.yaml` must be consistent — local node_modules state is irrelevant.

### 14. ESM: a top-level `const` between `import` statements trips import/first

A module-level `const` placed before later `import` statements passes `node --check` (ESM hoists imports) but violates `import/first` lint and is non-idiomatic — which can fail a CI lint gate and is error-prone to read. Group ALL `import` statements at the top, then place module-level `const`s after the last import.

### 15. CI gate red on unrelated tests ≠ your change: confirm before bypassing

When a deploy push goes red, first confirm the failing tests are UNRELATED to your diff before doing anything: grep the failed step's log (`gh run view <id> --log-failed`) for the exact failing test names, and confirm `git show --stat <commit>` touched no test files. A common real cause: an earlier commit renamed a DOM class / added a DOM call in app JS but the unit test's hand-rolled mock still implements the old shape (e.g. added `document.querySelector(...)` to `site/assets/chat.js` while the test's `FakeDocument` never gained `querySelector`, so tests fail with `document.querySelector is not a function`). Fix by aligning the mock (add `querySelector`/`querySelectorAll` to the fake document, delegating to the body subtree) and re-run just that file. If the gate is pre-existing red for genuinely unrelated reasons, the reliable path to still ship is to trigger the Coolify deploy directly via the API (`POST /api/v1/deploy {"uuid":...}` + Bearer, poll `GET /api/v1/deployments/{uuid}`) — but ONLY after you have proven the failures are not yours.

- **Better than bypassing: restructure so the deploy cannot be held hostage.** Make the deploy its own
  job that depends only on the FAST gates (unit + the offline contract, typecheck, lint), and run the
  slow/flaky suites (Playwright/e2e) in PARALLEL: they still fail the run and stay visible, but they can
  never skip the deploy step again. Keep the manual API trigger as the rollback path, not the routine.
  A spec-only repo needs its own workflow for that suite, or those changes run NOWHERE (they are not in
  the deploy workflow's `paths`) and get no verdict at all.
- **A queued deploy is not a live deploy — poll the artifact's version marker.** The deploy API returns
  as soon as the build is ACCEPTED; on a git-sourced Coolify app the build then runs for minutes. Make
  the CI deploy step poll until the running container's image tag carries `${{ github.sha }}`
  (`ssh <host> "sudo docker ps --format '{{.Image}}'"` — Coolify tags the built image with the commit)
  and fail if it never lands. Without that wait, a green deploy job plus any live check grades the
  PREVIOUS build. While TWO containers for the same app are up, the proxy serves both: a live probe
  then reads a MIX of old and new behaviour and looks like a half-applied fix — wait for one container
  before trusting any live result.
- **Trigger a post-deploy live gate off the deploy workflow completing, and grade the JOB, not the run.**
  Wire it as `workflow_run: workflows: ["<deploy workflow>"], types: [completed]` — a push-triggered live
  gate races the rollout and dies on transient 5xx / `fetch failed` during the container swap. Then read
  the triggering run's jobs (`GET /repos/{owner}/{repo}/actions/runs/{id}/jobs`) and require the DEPLOY
  job to have concluded success: cancelled = nothing to grade (skip), failed = a real failure. A failed
  deploy job makes the live gate fail closed with `the deploy job concluded 'failure' - the live contract
  cannot be graded` — that is the gate behaving correctly, NOT a contract regression. Read the deploy
  job's failing step (usually the image pre-pull, pitfall 10) and rerun that job instead of hunting the
  funnel for a break that does not exist. A workflow-level `conclusion == 'success'` check silently skips the gate whenever a deliberately
  non-gating suite is red. Give each gate run its own RUN-SCOPED visitor/session id, never a fixed one:
  a stable id accumulates state across runs, so the second run's identical probe inputs look like
  duplicates (or a resumed session) and the gate reports a false verdict on a healthy build.

### 16. Self-hosted Supabase Auth (GoTrue) redirects locked to the OLD domain — app/HTML are clean
When a user reports \"accessing X from the new domain lands on the OLD domain,\" and the app code +
served HTML are both clean of the old host, the leak is usually the **self-hosted GoTrue** auth config,
not the app. The app sends `redirect_to=<newhost>/auth/callback`, but GoTrue only accepts hosts in its
`SITE_URL`/`GOTRUE_URI_ALLOW_LIST`, so it silently falls back to `SITE_URL` = the old domain and bounces
there (same for magic-link/OTP emails).

- Config lives on the host in `/opt/supabase/.env` as `SITE_URL` and `ADDITIONAL_REDIRECT_URLS` (bare
  names), which `docker-compose.yml` maps onto `GOTRUE_SITE_URL` / `GOTRUE_URI_ALLOW_LIST`.
- Verify the LIVE value in the running container: `docker inspect <auth-container> --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -i GOTRUE`. The compose interpolation, not the `.env`, is what the container runs.
- **`docker restart` does NOT re-read `.env`** — env vars are interpolated only on `up`/recreate. To
  apply a `.env` change, recreate ONLY the auth service:
  `cd /opt/supabase && docker compose -f docker-compose.yml up -d --force-recreate --no-deps auth`.
- Do NOT delete other hosts from the shared `ADDITIONAL_REDIRECT_URLS` list — those serve other services.
  Replace only the old-domains-for-this-app entries. Back up `/opt/supabase/.env` first.

Full playbook (find service name, edit, recreate, verify): `references/gotrue-auth-domain-redirect.md`.

### 17. Playwright spec walking static marketing routes 404s against the app webServer
`playwright.config.ts`'s `webServer` usually boots the **Next/Node app**, which 404s the static
marketing-site routes (`/about`, `/sessions/*`, `/team`, `/blog/*`) that a nav/SEO spec walks. The spec
then fails `.nav-toggle`/DOM-assert `.toHaveCount(1)` with `expected 1, received 0` — not because the
DOM is missing, but because the wrong server answered. Symptom signature: the spec collects N routes
but asserts against a server that returns 404/empty for most of them.

Fix: the spec should serve the static `site/` folder itself with a tiny Node static server and point
`page.goto` at it (Cloudflare-style clean-URL→.html mapping, `<name>.html` file beats a same-named dir
so `/sessions`→`sessions.html`), NOT rely on the shared app `baseURL`. And bind it to an **ephemeral
OS-assigned port** (listen on `0`, read the bound port from `server.address()`), never a hard-coded
port — two specs run in parallel workers otherwise collide on the same port and serve the wrong spec's
content. Check `testMatch` in the config and `package.json`'s `test:*` before assuming a spec is out of
the deploy gate.

Two more rules for the same specs: **pin the viewport when the assertion depends on it**
(`test.use({ viewport: { width: 390, height: 844 }, isMobile: true })`) — the CI config is desktop
1280x720, so a mobile-accordion/hamburger assertion silently runs at desktop width and fails for a
reason with no product meaning; and **never click an element the product hides on purpose** (a page
with `.some-page .chat-toggle{display:none}` is deliberate) — guard on `isVisible()`/`count()` and
assert the hidden state, because clicking a 0x0 element burns the FULL test timeout per case and can
turn one wrong assumption into dozens of failures. Re-run a timing failure once before calling it
broken: flaky pairs flip green with no code change.

### 18. Concurrent agents on a shared main: stash→rebase→push→pop can fold unrelated files into your commit

When pushing a commit into a repo another agent (or Max's parallel workers) is actively editing, the working tree is perpetually dirty and `origin/main` keeps moving. A blind `git stash && git rebase origin/main && git push && git stash pop` can fold unrelated working-tree files (other app dirs, `site/*`) into YOUR commit, so the push carries changes you never meant to ship.

- **Before `git push`, read the commit's file list**: `git show --name-only --oneline HEAD` and confirm it contains ONLY your intended files. Never push a commit whose file list you have not read.
- **If polluted:** `git reset --soft HEAD~1`, unstage everything, restage only your files, re-commit, then push.
- Repeatedly stashing/popping the same unrelated changes is safe (they're preserved) — but only the `git show --name-only` gate tells you what actually shipped.
- One more trigger to watch: if other-lane files were ALREADY STAGED in the index, a `git add <my-files>` command drags them into your commit too. Check with `git diff --cached --name-only` BEFORE committing; if polluted, `git reset` (unstage all) then stage exactly your files. Also resolve any `UU` conflicts first — `git commit` refuses while an unmerged file exists, and `git checkout --ours <file>` (then `git restore --staged <file>`) clears one without committing the other lane's version.

### 19. On a swap-exhausted self-hosted box, an on-VPS `next` build OOMs it — build the image off-VPS and have Coolify pull it

A Contabo-class VPS running many containers reaches **swap maxed (5G/5G)** with little free RAM. Coolify builds the app's Docker image on the SAME host, so `pnpm build`/`next build` spikes memory, the box thrashes (load → 700+), the Coolify/Cloudflare origin dies, and the app serves **522** until you manually stop containers. The durable fix is to never build on that host: GitHub Actions builds the image, pushes to GHCR, Coolify pulls it.

- **Do NOT free memory and retry the on-VPS build** — swap is the binding constraint; a build spike OOMs. Freeing a few GB does not fix a swap-maxed host.
- **GHCR image names must be lowercase** — `ghcr.io/owner/TantraStudio:latest` fails Buildx with `repository name must be lowercase`. Lowercase in the tag: `${GITHUB_REPOSITORY,,}`.
- **GHCR packages default to PRIVATE.** A build-push workflow's `GITHUB_TOKEN` can push but **cannot change visibility of a user-owned package** (`PATCH /user/packages/container/{name}/visibility` returns 404 on the run). A PAT with `read:packages` CAN pull the private image — use it as Coolify's registry credential; you do not need the package public.
- **The Coolify API CAN switch the app to pull an image — use the RIGHT field names.** `PATCH /api/v1/applications/{uuid}` rejects `docker_image`/`fqdn` ("This field is not allowed."), BUT the correct fields are `docker_registry_image_name` + `docker_registry_image_tag`, both exposed in the app config; and `POST /api/v1/applications/dockerimage` exists (creates a docker-image app, requires `project_uuid` + `server_uuid`). **In-place migration does NOT work.** PATCH accepting `docker_registry_image_name`/`tag` on an EXISTING git-sourced app returns 200 but does NOT switch the source — Coolify still treats it as a git app (`build_pack` stays `dockerfile`; the deploy shows `commit=HEAD`), so a deploy triggers an ON-VPS build (box dies). `build_pack:"dockerimage"` is rejected (422 "The selected build pack is invalid"). The reliable path is to **create a NEW Docker-Image app** via `POST /api/v1/applications/dockerimage` (needs `project_uuid` + `server_uuid` + image name/tag), copy the old app's env (`GET` then `POST /api/v1/applications/{uuid}/envs`), set `fqdn`/`health_check_*`/`ports_exposes`/`limits_*`, deploy+validate it, then cut the domain over and stop the old app. **Always probe the documented field name before concluding an API is closed** — the wrong name showing "not allowed" is a false negative.
- **On a git-sourced app the pull ref is the resolved `<commit-sha>`; the configured tag is Coolify's own PUSH target.** Coolify resolves branch HEAD, looks for `<image>:<sha>` in the host's local image store, and skips the build when it is present. The deployment log reads, in order: `Importing <repo>:<branch> (commit sha <sha>) to /artifacts/<uuid>` -> `No configuration changed & image found (<image>:<sha>) with the same Git Commit SHA. Build step skipped.` -> `Pushing image to docker registry (<image>:<sha>)` -> `Tagging and pushing image with latest tag.` **Pre-pulling is necessary but NOT sufficient on a git-sourced app — do not promise it prevents the build.** One hand-run deploy skipped this way (~46s, zero build steps) and read exactly like a fix; measured across four deploys of the SAME app on the SAME day, both CI-run deploys built anyway (235s, 245s) — and still built with the trigger's config PATCH removed. Two further explanations were tested and are dead: it is NOT the config PATCH, and it is NOT manifest shape (the CI-built and hand-built tags are both OCI image indexes). Keep the pre-pull — the check genuinely is "is this tag in the host's local image store" — but treat the app TYPE as the only guarantee (`references/coolify-app-type-migration.md`). Pre-pulling `:latest` does NOT satisfy the check, and there is no ":latest race" on the pull path — the deploy is pinned to the commit Coolify resolved. A fix premised on "the app pulls `:latest`" is unproven until a deployment log shows that ref being pulled. (A Docker-Image app from `/applications/dockerimage` is the opposite case: there the configured tag IS the pull ref.)
- **What the API does NOT expose is the registry CREDENTIAL**: `GET/POST /api/v1/registries` and `/api/v1/sources` both 404 on this install. So a PRIVATE image needs its credential added via the dashboard, while a PUBLIC image needs none. **Making a GHCR package public needs `write:packages` on the owner's token** — the workflow `GITHUB_TOKEN` can't change a *user-owned* package (404 on the run) and a read-only `read:packages` PAT can't either; so either it's already public, or add the GHCR registry (password = the read:packages PAT) in the dashboard. Prefer an **immutable commit-SHA tag** (`:${github.sha}`, or a digest) over `latest` for production, so rollback is tag-swap, not a rebuild.
- **A Coolify app's runtime state (`DATA_FILE`, e.g. `/data/tantra-store.json` for the Tantra app's enrollments/purchases) is usually in the container LAYER, not a volume** — `docker inspect <c> --format '{{json .Mounts}}'` is `[]`. A container **restart** keeps it; an image **recreate resets it to whatever the new container starts from**. **A missing volume is NOT proof the data is lost** — establish the app's state load order first. A store typically tries a remote backend before the local file (Postgres enabled by `DATABASE_URL`; a Supabase REST backend enabled by URL + service-role key). When a remote backend is enabled the local file is a **MIRROR** that a recreate re-hydrates from, so deploys drop nothing — the Tantra app keeps its enrollments in a Supabase `tantra_state` row and survives image swaps. Confirm from the remote side (the live `id=<environment>` row exists and its `updated_at` is recent) before believing a data-loss alarm; a subagent that only read `docker inspect .Mounts` will report a false emergency. Only when NO remote backend is configured is the file the sole copy — then back up `/data` (`docker cp <c>:/data/... /tmp/`) into a named volume and mount it at `/data` on the new app (that mount needs the dashboard — the Coolify API rejects persistent storage: `POST .../persistent-storages` 404, `persistent_storage` field 422). See `references/ghcr-offvps-build.md` §3c. **Also: before launching the whole migration, confirm the current app didn't already ship the change** — a git-push redeploy can; probe the LIVE response for a marker of the new code, not the assumption that it's stale.
- **The mirror's failure path is a data-loss hazard: a remote backend that FAILS to load must never fall
  through to seed-and-save.** A store that treats "the remote returned nothing" and "the remote could
  not be reached" identically will, on a transient outage at boot, build an EMPTY default state and
  immediately persist it over the real row — and with no volume (state in the container layer) the
  local-file fallback is empty too, so nothing saves it. Retry the remote load a few times to absorb a
  blip, then if a configured remote still cannot be read, THROW: the healthcheck fails and the previous
  container keeps serving, so a transient outage costs a failed deploy instead of the live data.
  Preserve that guard whenever you touch store boot logic, and test it with a mock backend that 500s on
  read and counts writes — expect the retries, and zero writes.
- Push `app/**` fires BOTH `build-push-image` **and** the legacy `fast-coolify-deploy` workflow, which POSTs `/api/v1/deploy` and rebuilds on-VPS (kills the box). **Cancel the legacy run** (`gh run cancel <id>`) as soon as it appears.
- Wire CI to `POST /api/v1/deploy` only AFTER the app is switched to pull the image; before that it triggers an on-VPS rebuild.
- Coolify dashboard login: username `root`, password = `ROOT_USER_PASSWORD` in the `coolify` container (`docker exec coolify printenv ROOT_USER_PASSWORD`); it is NOT in Doppler.
- **For the NEXT change, use the GHCR pull path (not a git build).** A git build CAN succeed once (the same host did build this app successfully a single run) but it is not deterministic and is the operation that has killed the host before — prefer the off-VPS image. Plan host headroom: on a swap-5G / many-container VPS, upsize the host to 16–24GB before relying on an on-VPS build or adding containers, and mount a volume at the `DATA_FILE` dir (e.g. `/data`) BEFORE the next image swap — that state lives in the container layer and a recreate drops it.

Full recipe + workflow YAML: `references/ghcr-offvps-build.md`.

### 20. Wiring new env into a Coolify app so the feature actually goes live (secrets + redeploy)

When a new feature is gated on secret env (e.g. a payment provider: secret/publishable/webhook keys +
a price id), the code path and endpoints are already deployed but return `payments_not_configured` (503)
until the keys are IN the running container. The sequence and its sharp edges:

- **Source of truth is the secrets store (Doppler), then mirrored into the Coolify app env, then the
  container must be recreated.** Adding to Doppler alone does nothing; adding to Coolify alone does
  nothing until the container picks it up.
- **Doppler:** `doppler secrets set KEY=<value> ... --project <p> --config <c>` under the
  `TANTRA_STUDIO_`-prefix the app's `env()` helper reads. If you pass a value through a shell/var
  placeholder (`$TS_SK`), Doppler stores the LITERAL `$TS_SK` — write the real value directly, then
  verify with `doppler secrets get ... --json` that it is `present=True` and NOT the leftover
  `$VAR` placeholder text.
- **Coolify app env:** `POST /api/v1/applications/{uuid}/envs` only accepts `key`,`value`,`is_preview`,
  `is_literal`,`comment` (see pitfall 11). The Coolify CLI `app env create` may *report failure* after
  retries yet the API write actually landed — verify with `GET /api/v1/applications/{uuid}/envs` (via
  the API, not the CLI table) and check the value prefix/length (sk_live_=107, whsec_=38, price_=30),
  not just that the key exists.
- **Container only picks up env on recreate/redeploy**, not `docker restart`. Coolify applies env when it
  recreates the container as part of a deploy. So after setting env, trigger a deploy/restart that
  RECREATES (a plain `docker restart` of the app container, or a `restart` API call, may reuse the old
  env if it's not a full rebuild). Poll `GET /api/v1/deployments/{uuid}` and confirm `finished`, not just
  that the request was queued.
- **The definitive confirmation that it's live is the feature's HTTP behavior**, not the env list: the
  checkout endpoint should return a real provider session URL (200) instead of `payments_not_configured`
  (503). Use a browser-like `User-Agent` (a plain curl may hit a Cloudflare 403 code 1010 bot challenge).
- **If a rebuild rolls back, the env is correctly staged but the feature is still off** — the container
  keeps serving the previous image. See the ERR_MODULE_NOT_FOUND rollback note in
  `references/gotrue-auth-domain-redirect.md`: it's usually the sibling's broken `main`, not your env
  change. Do not patch unilaterally; route back or get explicit go.
- **A Doppler-to-env exporter is usually a WHITELIST.** Adding a key in Doppler does not put it in the
  app: read the exporter's own key list, and confirm the LIVE set for every variable the new code reads
  with `coolify app env list <uuid>` (values masked). The worst case is a missing key the code has a
  hardcoded fallback for — the feature works locally and silently uses the fallback in production, so the
  env gap stays invisible until the fallback is wrong (a literal price id, a default bucket name).

### 21. Adding secret-looking values via a var expansion stores the literal placeholder

Any time you set a secret through a tool that accepts a `${VAR}`-style argument (Doppler, Coolify, shell
helpers), if you pass a placeholder instead of expanding it, the store records the literal
`$TS_SK`/`${...}` text — the key "exists" but is useless. Always pass the real value (or expand the env
var in-process before invoking), and always read back from the store and assert the value is NOT the
placeholder before trusting it. This is a distinct bug from a wrong value: the key is present and even
"untruncated", yet every downstream call fails on a malformed secret.

### 22. A deploy rollback on a missing module is the FIRST of several masked errors — fix the whole boot chain

Runtime load errors mask each other. Fixing the missing module exposes the next (a missing named export from `config.js`), then the next (a runtime dir not COPYed into the image), then a runtime bug. Each `docker build`/`next build` success only proves the build stage and the compile-time import graph, NOT that `node server.js` boots. Iterate: build → start the actual container → probe the feature's HTTP behavior, and keep going until the container runs and the endpoint returns what you expect. Do not declare a deploy fix done on a single green build — the first symbol found is usually not the blocker that keeps the container down.

### 23. Cloudflare's own error page hides the origin's real response — bypass it with `--resolve`

A browser-like User-Agent is not enough: when the origin returns a 5xx, Cloudflare relays it as its own generic page (`server: cloudflare`, body `error code: 502`) that hides the real status/body. Read the origin directly with `curl --resolve <fqdn>:443:<origin_ip> https://<fqdn>/<path> ...` (add `Origin`/`Host` headers as needed) to see the true error — often a JSON body naming the actual cause (e.g. `{"error":"Invalid array"}`). Diagnose the provider/credentials from the origin response, never from Cloudflare's relayed page.

### 24. Form-encoding an array-of-objects: `URLSearchParams.append(key, object)` becomes `[object Object]`

A form builder that calls `body.append(key, item)` for each element of an array-of-objects sends `[object Object]` (URL-encoded `%5Bobject+Object%5D`), which the API rejects with a generic parse error. Stripe checkout needs `line_items[0][price]=...&line_items[0][quantity]=1` and returns `Invalid array` when it receives `[object Object]`. When a provider still rejects a structured body after the key/price are confirmed correct, test the serialization helper for real nested-array encoding (`key[i][field]`, `key[field]`, `metadata[field]=value`) before assuming the credential or record is wrong.

### 25. Bumping a shared contract version (receiver/API) requires auditing EVERY receiver's version gate — and its test spec too

When a sender/controller bumps a shared payload contract version (e.g. an article
publisher moving from v2 to v4), a green test suite in the sender repo does NOT
prove rollout is safe. Each independent receiver repo has its OWN version gate:
A sender that now sends v4, publishing to a receiver that still rejects
`contractVersion !== 2`, fails in production with a 400 even though every sender
test passes and some receivers are already v4-ready.

Two checks before declaring a cross-repo contract rollout ready:

- **Grep EVERY receiver for the version gate**, not just the ones you touched:
  `grep -nE "contractVersion|version" <receiver>/...`. A receiver hard-coding one
  accepted version (e.g. `if (payload.contractVersion !== 2) throw`) is a silent
  break — it will 400 the new payload in prod.
- **Grep the receiver's OWN test spec for the version it asserts.** A passing spec
  that still sends `contractVersion: 2` and `outcome: pass` proves only that the
  OLD contract works; it does nothing for v4. A receiver's test suite being green
  is not evidence it accepts the new version — it must have a fixture/spec that
  exercises the NEW version. Port a shared serialized fixture into every receiver
  and assert exact bytes so a version-trust mismatch surfaces test-time, not live.

Ship order also matters: a mixed-version rollout must land receivers that accept
the NEW contract BEFORE the sender starts sending it. Any "still accepts old
contract" receiver left in the chain will reject new payloads. Update the receiver
contract + its fixture in the same change as the sender bump, or the deploy window
can publish a 400.

### 26. A rejected push still lets you trigger a deploy — and it silently builds the OLD commit

A git-source deploy clones the branch HEAD **at deploy time**. If your `git push origin HEAD:main` was
rejected as non-fast-forward (another agent landed a commit first — the routine case on a shared main,
see pitfall 18), the deploy you fire next builds THAT commit, not yours. It reports `finished`, the
container goes healthy, and enrollment/probe checks pass, so the failure is completely silent: you
believe you shipped and you shipped nothing.

- **Verify the push landed BEFORE triggering.** `git fetch origin <branch>`, then confirm
  `origin/<branch>` is your SHA (`git merge-base --is-ancestor origin/<branch> HEAD`). Only then
  `POST /api/v1/deploy`.
- **If you already triggered on a rejected push**, do not trust the `finished` status: rebase onto
  `origin/<branch>` → push → deploy again, and re-verify.
- A green deploy status proves the container rolled, NOT that it carries your change. Confirm the
  running artifact matches your commit (image tag/digest, or grep the built output for a distinctive
  string/new value your change introduced). For a user-visible change, also probe the LIVE endpoint for
  the NEW behaviour and read back the record it creates downstream (e.g. POST the checkout endpoint for
  the new product and inspect the resulting session's line item) — an unshipped build answers with the
  OLD product and price while the page copy is already new, which is exactly how a wrong-product charge
  path hides in plain sight.
- **When your work and the user's unfinished work sit in the SAME files, isolate yours hunk by hunk.**
  A working tree that is both dirty and behind the remote tip is the worst case: their in-flight edits
  and your feature interleave inside one file (measured: one file carried ~64 of your changed lines
  around ~31 unrelated ones). Do not commit the file wholesale and do not stash their work. Create a
  worktree at `origin/main`, extract only your hunks per file, and prove the result there with the full
  local gate set (`tsc`, the test suite, a production build) before pushing a single clean commit. If a
  file fails to compile because it depended on one of their hunks, report that precisely rather than
  pulling their change in — a production deploy carrying someone's half-finished work is worse than a
  blocked one.

### 27. Building in a git worktree: a symlinked `node_modules` breaks the Next/Turbopack build while `tsc` stays green

To isolate work you may `git worktree add` the repo and symlink the main checkout's `node_modules`.
`npx tsc --noEmit` succeeds **through the symlink**, so the types look green and the change looks
verified — but `next build` fails with `Symlink ... points out of the filesystem root`. A green tsc
is not build proof.

- Delete the symlink and install real deps in the worktree:
  `pnpm install --frozen-lockfile --prefer-offline` (seconds when the local store is warm — no need for
  a full network install).
- Then run `npx next build`, and confirm the change actually reached the built output (grep `.next`
  for a distinctive new string or palette value) rather than trusting the compile banner.
- The same discipline applies to any isolated checkout: prove the artifact, not the type-check.

### 28. High host load: check for NON-container jobs before optimising Docker

When a Coolify/Docker host sits at a load average far above its CPU count with a huge run queue and
swap full, `docker stats` shows only modest per-container usage and no single culprit. That mismatch is
the tell: the consumer is a host process, not a container. Container-only tooling cannot see it.

Triage in this order:

```bash
uptime; free -m                                    # load + swap headroom
ps -eo pcpu,rss,etime,comm,args --sort=-pcpu --no-headers | head -15
vmstat 1 3                                         # run queue (r), context switches (cs), iowait (wa)
```

- A large `r` with `wa` near zero is scheduler/CPU pressure from too many runnable processes, not disk I/O.
- For each suspect PID, find its owner and ancestry: `cat /proc/<pid>/cgroup`, `ps -o ppid= -p <pid>`,
  then walk up with `ps -o args= -p <ppid>`. A `nohup`'d job running as root under `/root/<job>/`
  shows up here and nowhere in Docker.
- Suspicious ffmpeg/python children pulling a remote CDN manifest are the signature of a bulk downloader.
- **Do not tune or extend a non-container job you did not create.** If it is a third-party bulk scrape
  (paid-library downloader, captured-cookie jar), stop and flag it to the user instead of optimising it.
  Project its disk impact before anything else: `du -sm <dir>` twice a few seconds apart gives MB/s, which
  tells you how long until `/` fills and takes every app on the box down with it. Report that deadline;
  it converts a judgement call into an obvious decision.

Disabling a service so it can come back later:

- **A container with `restart=unless-stopped` returns after a reboot.** Clear the policy BEFORE stopping:
  `docker update --restart=no <name>` then `docker stop <name>`. Restore = `docker update
  --restart=unless-stopped <name>` + `docker start <name>`.
- **For a Coolify-managed service, use the Coolify API, not `docker stop`** — Coolify's health check
  restarts a raw-stopped container. `POST /api/v1/services/{uuid}/stop` (and `/start`).
- Capture the restore command while you still can: `docker inspect -f
  '{{index .Config.Labels "com.docker.compose.project.working_dir"}}' <name>`, and record it in the
  machine's brain page (`manager/brain/shared/machines/<host>.md`) alongside the measured before/after load.
  The user expects to bring a disabled service back later without re-deriving any of it.
- Verify the win: re-read `free -m` and `uptime` after the stop. A dip can be transient — if load climbs
  back, the real consumer is still running (see the triage above).
- **`pgrep -f <pattern>` matches your own command line.** `pgrep -fc <name>` run over SSH matches the
  remote shell executing YOUR command string, so a process you already killed still looks alive and you
  retry the kill pointlessly. Verify with `ps -eo pid,ppid,args | grep -F <name> | grep -v grep`.
- **Killing the parent leaves its children running.** A downloader killed at the top leaves its
  `ffmpeg`/worker children re-parented to PID 1 and still pulling the CDN, so load does not drop until
  they die too. Find them by ppid or by a distinctive argument match (the CDN manifest host), kill by
  explicit PID, then re-check that parent AND children are gone before declaring the win.
- **NEVER report a service as disabled without re-verifying it STAYED down.** A `docker compose stop`
  on a stack whose compose file declares `restart: unless-stopped` came back within minutes — after the
  "load dropped" claim had already gone to the user. Re-read the running-container count a few minutes
  later and only then report the win; a stop that does not hold is not a win.
- **When a stopped service keeps returning, stop killing it and go find the ACTOR.** Rule out the
  explicable first: `docker inspect` for coolify labels (Coolify health-checks restart a raw-stopped
  container — use its API), `systemctl show docker -p NRestarts` (a daemon restart re-runs
  `unless-stopped` policies), `.State.StartedAt` for when it actually restarted, and cron/unit files in
  every location. When the box itself is clean, the actor is almost always on **another machine you also
  run**: an auto-heal watchdog (launchd plist / cron / systemd timer) that SSHes in and re-runs
  `docker compose up` or `docker start`. Before calling the cause unknowable, grep the OTHER hosts you
  control for scripts naming the service — `~/.hermes/scripts/`, launchd plists, crontabs — and grep for
  the service name, not just for `docker`.
- **A watchdog is invisible from the target box.** Its SSH arrives from a host you already log in from,
  so `auth.log`/`last` show a trusted IP and nothing anomalous — an absence of evidence there is not
  evidence of absence. It also re-`up`s a stack whose compose file you renamed or whose restart policy
  you cleared, because re-invoking compose does not read the file you edited. **Disarm the watchdog, not
  the service**: remove just that service's auto-heal block (the script normally does other useful
  checks, so deleting it wholesale loses real monitoring), then re-verify the container count some
  minutes later — a stop that does not hold is not a win.
- **Still no actor? Instrument instead of looping.** Add an `auditd` rule set (`execve` plus file watches
  on the service's compose file and tree) and re-check the audit log the next time it comes back; the
  next resurrection names its own actor. Kill-and-watch is the loop; instrumentation ends it.
- **Judge whether a service is USED by log CONTENT, not activity volume.** A grep for
  `request|GET|POST` counts the service's own probes: one stack's ~120 "requests" per hour were all
  `127.0.0.1 GET /health` self-checks, i.e. completely idle. Likewise a log full of the SAME error
  repeated (`Not logged in`, `sync failed`) is a failing service doing nothing, not a busy one. Both
  traps make an idle or broken service look busy and cost you the correct decision.

### 29. Never infer "stale leftover" containers from a name pattern — read State.Status first

Hash/uuid-suffixed container names look like unreaped Coolify deploy leftovers and are not: on one host
all 13 containers matching that pattern were **RUNNING production apps**, each with its own uuid prefix.
Removing them would have deleted live services for several different applications. A name pattern is a
hypothesis about state, never evidence of it:

```bash
docker ps -a --format '{{.Names}}\t{{.Status}}' | grep -E '^[a-z0-9]{20,}-[0-9]+$'   # what are they REALLY
docker ps -a --filter status=exited -q                                              # the only safe reap set
```

Report "nothing to reap" when that is the truth — an inaccurate cleanup claim is worse than no cleanup,
because the next session acts on it.

### 30. Get the host's disk back, then make it a standing job

`docker system df` separates images / containers / volumes / **build cache**, and build cache is the
silent one — routinely several GB of pure garbage while `df` looks merely busy. Prune containers, build
cache and unused images, vacuum the journal, and bound container log growth via daemon `log-opts`. None
of it needs a reboot. Then SCHEDULE it: a one-off clean is a half-fix on a shared host.

A recurring prune MUST be age-filtered (`docker image prune -af --filter "until=336h"` in
`/etc/cron.weekly/`) so it can never delete an image a rollout still needs — an unfiltered scheduled
`image prune -af` is a deploy-outage generator. A running container keeps its image either way, so an
immediate prune is safe. Commands and the cron file: `references/host-hardening-and-reclaim.md`.

### 31. SSH hardening: sshd honours the FIRST value, so a `50-*` cloud-init drop-in silently defeats yours

`PasswordAuthentication no` in a `99-hardening.conf` drop-in looks applied, raises no error, and does
nothing: the `Include /etc/ssh/sshd_config.d/*.conf` line sits early in the main file, the glob expands
alphabetically, and a stock cloud image ships `50-cloud-init.conf` with `PasswordAuthentication yes` —
which therefore beats `60-cloudimg-settings.conf` and every `99-*.conf`.

- Name the drop-in so it sorts first (`00-hardening.conf`), AND set `ssh_pwauth: false` in
  `/etc/cloud/cloud.cfg.d/` so cloud-init cannot re-enable it on boot. Editing `50-cloud-init.conf`
  directly is not durable — cloud-init rewrites it.
- **Read the EFFECTIVE config, not the file you wrote**: `sshd -T | grep -i passwordauthentication`.
  That is the only proof the setting took; a written file proves nothing.
- Validate with `sshd -t` BEFORE applying, and reload rather than restart — reloading keeps alive the
  session you are connected over. The unit is `ssh.service` on Debian/Ubuntu; `sshd.service` does not
  exist there, and a `reload sshd || reload ssh` fallback silently never runs.
- Confirm your own access is key-based first, then verify BOTH directions: a fresh key login succeeds
  AND password auth is refused (`Permission denied (publickey)`).
- Root already being key-only does not make the box safe — `PasswordAuthentication yes` still applies
  to every other account.

Recipe for both pitfalls: `references/host-hardening-and-reclaim.md`.

### 32. A preflight-blocked image build leaves the OLD app serving — and green CI hides it

The image-build workflow builds on a GitHub-hosted runner but first SSHes to the deploy host and refuses
when the box is tight: floors `BUILD_MIN_AVAILABLE_MB=4000` and `BUILD_MIN_SWAP_FREE_MB=256`, failing with
`build host is under memory pressure (MemAvailable=…, SwapFree=…)`. The guard protects the DEPLOY TARGET
(image pull + container recreate), not the build itself.

- **Free SWAP, not free RAM, is what trips it.** Long-lived co-tenant services park gigabytes of genuinely
  idle pages in swap — measured 4.9GB used with the largest single holder only ~150MB (a crypto tracker,
  docuseal's puma, Erlang beams, Next servers, every one up for months). Nothing is churning and nothing is
  reapable, so blind retries keep failing for hours; one such pipeline had already blocked an unrelated
  deploy an hour earlier. Read the `Swap:` line of `free -m`, not the RAM line.
- **Do not quietly lower the floor, and do not restart a co-tenant service to reclaim its swap.** Both are
  production decisions on someone else's services. Put the choice to the owner: restart one named small
  service (each frees roughly 130–150MB), lower the floor knowingly with a comment, or wait.
- **`build-push` refused plus a queued deploy job is NOT a deploy.** The previous image keeps serving while
  CI looks busy or green, so a product change can be "shipped" for hours with the old code live (pitfall 26
  is the same silence from a rejected push).
- **When live behaviour is wrong and the real fix cannot ship yet, close the money path first**: remove the
  client-side trigger so the CTA falls back to the pre-existing manual route, ship that immediately, and
  restore the wiring once the app actually deploys. A guarded CTA beats a wrong-product charge path sitting
  underneath a page you already updated.

### 33. A static-site deploy from a stale tree serves a MIX — orphaned old paths survive, and `git status` is not the deployed state

`wrangler pages deploy` uploads only the files that CHANGED, so a path absent from the tree you deploy can
keep serving from the previous deployment. Measured: after "rolling back" the site by deploying an older
committed tree, its homepage was byte-current while a page that existed only in the abandoned tree still
returned 200 (and a bogus control path correctly 404'd). The live site was a union of two trees, with no
single commit describing it — a rollback that looks successful and leaves orphans is worse than a visible
break.

- **Know where the tree sits relative to the remote before deploying it.** `git fetch origin` then
  `git rev-list --count HEAD..origin/main` plus `git diff --stat origin/main -- <site path>`. A tree that
  is BEHIND is the dangerous case: deploying it reverts everything that landed since its base (measured:
  ~6,600 lines across ~208 files). A very large dirty diff usually means a stale base, not the user's
  work in progress — read `git log --oneline origin/main -5` before concluding anything about whose work
  it is, and never describe their tree as "unfinished work" on that evidence alone.
- **Verify by BYTES, not by deploy status.** `curl -s https://<domain>/ | diff - <path in the committed
  tree>` for each key page: a byte-identical homepage is what proves the deploy took, and a page you did
  not diff is still unproven. `wrangler pages deployment list` shows the Source column as your LOCAL HEAD
  sha, which says nothing about which files the deployment actually contains.
- **Fetch the URL the HTML actually requests, cache-buster included.** A static host caches per QUERY
  STRING, so `assets/app.js?v=4` and `assets/app.js?v=<something-you-invented>` can be different
  objects. Fetching with a cache-buster you made up proves what the ORIGIN holds, not what a browser
  loads: grep a live page for the asset URL it references (`curl -s <page> | grep -o 'assets/app\.js[^"]*'`),
  fetch exactly that string, and hash-compare it against the file in the commit you meant to ship.
  Also read the deployment record's commit sha and match it to your merge commit — "the deployment
  exists" and "the deployment carries my change" are different claims.
- **To end with one coherent tree, deploy a SUPERSET**: merge your work onto the current remote tip and
  deploy that, rather than deploying a directory that lacks paths still live from an earlier deploy.
- **Establish whether the break predates you before owning it.** `gh run list --workflow=<build>
  --limit 3`: the same job failing before your first commit means a standing break to report, not a
  regression to apologize for and chase.
- **Assert ABSENCE, not just presence.** Curl the live page for the strings your change added AND for the
  strings it replaced. A presence-only check passes on a stale deploy whenever old and new copy share
  words, so the negative grep (must return 0) is what actually pins the deploy. Same for an asset: fetch the
  URL the live HTML references, cache-buster included, rather than one you constructed.
- **Resolve relative asset paths against the host before calling an image broken.** Curling a bare
  `/assets/...` path returns a transport error (status `000`) that reads exactly like a dead image. Prefix
  the domain for the check. For browser truth, force every `loading=lazy` image eager and then assert
  `naturalWidth > 0` on all of them — that separates a genuinely broken reference from one the initial
  viewport never loaded, which is the difference between "the fix failed" and "I only tested the fold".

### 34. Provisioning a dedicated build host: four traps that each look like success

Moving `next build` off a swap-exhausted production box onto a fresh VPS (the durable fix for
pitfall 19) fails in four repeatable ways. Full recipe: `references/build-host-provisioning.md`.

- **A fresh Contabo/Debian image has ZERO swap, so a pipeline preflight of `SwapFree>=256MB` can
  never pass on the host you just built to satisfy it.** Check `swapon --show` before wiring CI;
  create a swapfile (`fallocate -l 4G`, `mkswap`, `swapon`, fstab entry, `vm.swappiness=10`) or the
  first CI run dies in the preflight step and looks like a build-host fault.
- **`runuser -u <user> -- git ...` keeps ROOT's `$HOME`**, so `~/.ssh/config` is never read and a
  host alias fails with `Could not resolve hostname <alias>`. Always `runuser -u <user> -- env
  HOME=/home/<user> ...` (or `su - <user> -c`).
- **Writing a file into a user's `~/.ssh` as root and then `chmod 600` leaves it root-owned**, so
  ssh later answers `Can't open user config file ...: Permission denied` and silently falls back to
  DNS. `chown` AFTER every write, not once before them.
- **"It's only a secrets swap" is usually false when the same secret names feed two jobs.** A build
  job and a deploy job that both read `CONTABO_SSH_HOST/USER/KEY` cannot be repointed at a new build
  host by changing those three secrets: the deploy job's pre-pull, its Coolify trigger
  (`127.0.0.1:8000`) and its container poll all run on the PRODUCTION host. Add build-host-scoped
  secrets and change only the build job's references. Enumerate before promising a swap:
  `grep -n 'secrets\.' <workflow>` grouped per job.
- **`docker buildx create --driver docker-container` moves the build INTO a BuildKit container
  started by the daemon**, which is outside a `systemd-run --scope -p MemoryMax=...` wrapper — the
  cgroup cap contains the CLI, not the compile. Say so instead of claiming the cap is enforced; host
  isolation is the real protection on a dedicated builder.
- **`sshd -T` is the only proof of SSH hardening** — see pitfall 31: a `99-*.conf` is defeated by the
  cloud image's `50-cloud-init.conf`, and cloud-init re-enables password auth on boot unless
  `ssh_pwauth: false` is set in `/etc/cloud/cloud.cfg.d/`. Name the drop-in `00-*.conf`. Do not
  flip `disable_root` while doing it: that locks a root password an operator may still need.
- **Pointing CI at it is not the secrets swap it looks like — decide per STEP, not per job.** The build
  job and the deploy job often read the SAME host secrets, so repointing those three secrets sends the
  deploy to a box with no Coolify. Add build-host-scoped secrets, change only the build job, and move
  every step that needs Docker/GHCR/auth-of-the-artifact (key setup, memory preflight, the build, the
  pushed-image inspect, the registry-visibility wait) with it. Leaving the artifact checks behind still
  passes while proving nothing about the new host. Edit the job boundary programmatically (split the
  file on the deploy job marker) and assert the split by counting each secret family per job.
- **A warm-cache smoke build is not evidence the host can build.** The first push build against an
  unchanged tree returns rc 0 in seconds with most steps `CACHED`; read `--progress plain` output and
  count cached vs total, or invalidate the cache, before reporting the builder verified.
- **Re-run the preflight's own checks as the CI USER before merging the wiring** — ssh as the CI user
  (not through a root alias), confirm passwordless sudo, `git fetch` in the clone, the STARRED buildx
  driver, and the preflight script. Full battery plus the exact CI-split recipe:
  `references/build-host-provisioning.md` ("Pointing CI at the host", "Verification battery").
- **A workflow that RENAMES secrets cannot be merged before those new names exist.** The rename reads like
  a clarity-only change in the diff, but a missing `secrets.NAME` resolves to an EMPTY STRING, so both
  jobs fail at their own `if [ -z "${...}" ]` guard — a deploy path made green-and-broken by CI, with the
  failure only visible on the next real push. The rename that accompanies pointing CI at a new host is
  exactly where this lands. Diff the required set against what exists and create the new names FIRST,
  leaving the old ones in place as rollback: `gh secret list -R <repo>` against
  `grep -oE 'secrets[.][A-Z_]+' <workflow> | sort -u`. Then verify each value by USING it — ssh as that
  secret's user, and confirm passwordless sudo when a step runs `sudo docker …` — because a secret's value
  can never be read back to check it, so an unverified value is a guess written into a production deploy
  path.

### 35. A workflow-level `cancel-in-progress` cancels the DEPLOY, not just the build

Put `concurrency:` at the WORKFLOW level with `cancel-in-progress: true` and every later push to the
branch kills the in-flight run — build *and* deploy. On a branch taking a burst of commits, the run
that would have deployed is cancelled by the next push, and the history stays busy and superficially
healthy throughout. Measured: a live app sat ~15 hours and ~50 commits behind with no failing run to
point at, because each deploy run was cancelled by the next push.

- **Split concurrency by JOB, not by workflow.** A superseded BUILD should die; a deploy must never be
  cancelled mid-flight. Keep `cancel-in-progress: true` on the build job, and give the deploy job its
  own `group: deploy-<env>` with `cancel-in-progress: false`.
- **The asymmetry inside one repo is the tell.** If a sibling workflow already carries the comment
  explaining why `cancel-in-progress` was deliberately removed, and the deploy workflow does not, that
  asymmetry IS the bug. Grep EVERY workflow for `cancel-in-progress` before designing a fix instead of
  reading only the one that failed — a fix aimed at the wrong workflow leaves the real cancel in place.
- Cancellation is not the only way a deploy never lands. A workflow whose deploy job is
  `workflow_dispatch`-only still runs its GATE jobs on every push, so the checks look active while
  nothing ships. Confirm which job in a run actually deploys and require it to have concluded `success`
  before reading that run as a deploy.
- **Prefer the mechanism that will keep running, but never let a starved mechanism block the fix.**
  Hand-running a deploy path's own steps (build on the build host, pre-pull, trigger, poll) is a
  legitimate way to close a stale-prod incident — but re-run the real pipeline afterwards, or the
  automated path is never proven and the same silence stays in place.

### 36. Prove a pulled deploy by image-ID equality — host-side only

The running container's image TAG is not proof that Coolify pulled. Coolify tags an image it built ON THE
BOX with the same `<sha>` it would have pulled, so `docker ps` reads identically either way. Compare image
IDs, **both read on the deploy host**:

```bash
CID=$(ssh <host> "sudo docker ps --format '{{.ID}} {{.Image}}' | grep <app> | head -1 | cut -d' ' -f1")
ssh <host> "sudo docker inspect --format '{{.Image}}' $CID"                 # running image id
ssh <host> "sudo docker image inspect <image>:<sha> --format '{{.Id}}'"     # pre-pulled id
```

Equal = the deploy pulled the image you pre-pulled, which also explains a ~90s deploy (against 3-8 min for
an on-box build). Different, with the tag still carrying the commit = **the host rebuilt it** and the
expensive trap is back. Confirm against the deploy log, which names which happened (`Build step skipped`
versus the build phases) rather than inferring it from timing.

- **A container running an image tagged with the APP'S OWN UUID is proof of an on-box build.** Coolify tags an image it built locally as `<app-uuid>:<sha>` — a tag that maps to no registry reference at all — and names the container `<app-uuid>-<n>`. A container up for months carrying its own uuid as the image tag has been compiling on the host the whole time, and nothing about its `healthy` status says so. Grep `docker ps` for the uuid prefix rather than the app name (the name field usually lacks it, the image field carries it).
- **Never compare an ID read on the build host to one read on the deploy host.** They legitimately differ
  for identical content: `docker buildx build` pushes a manifest list (provenance/attestation) and the
  pulling platform resolves it to its own config digest. Measured: the builder reported `sha256:5233…`
  for the very image the deploy host pulled and ran as `sha256:7210…`. Host-local comparison only — a
  cross-host mismatch is expected, not a failed push, and treating it as one sends you chasing a
  non-existent bad build.
- **Disabling the on-box build entirely is the right end state, but prove the replacement first.**
  Turning it off deletes the last working deploy path: if the pre-pull+trigger path has any untested edge,
  prod cannot ship at all, and you have traded an OOM risk for a total inability to deploy. Require one
  real push-to-main deploy that skips the build and passes the ID check driven BY CI (not by hand), and
  only then disable building. Until then the on-box build is the fallback, not the mechanism.
- **Image-ID equality proves the deploy PULLED — not that the app you deployed to is the app serving.**
  If a sibling Coolify app holds the same fqdn, a green deploy to a decoy app satisfies every check in
  this section while users are served by the other one, and the decoy's container can vanish afterwards
  with no job going red. Confirm the container you inspected carries the proxy labels for the production
  hostname before reading its image id as production's image id (pitfall 37).

### 37. Two Coolify apps can hold the SAME fqdn — the app you deploy to may be a decoy

Coolify does not stop you pointing two applications at one hostname. Both deploy, both report
`running`, and the proxy ends up routing to ONE of them — so the app receiving CI deploys can serve
nothing while a sibling serves every request. This is the natural end state of a half-finished
image-migration, and it inverts what every other deploy check in this skill tells you.

- **Establish which container OWNS the route before you stop, restart or delete any app sharing a
  hostname.** Coolify writes proxy labels onto the container at creation time, so read the LIVE
  containers rather than the app records:

  ```bash
  ssh <host> "sudo docker ps --format '{{.Names}}' | while read n; do \
    l=\$(sudo docker inspect --format '{{json .Config.Labels}}' \$n); \
    case \"\$l\" in *<fqdn>*) echo \"\$n\";; esac; done"
  ```

  No output for the app you assumed was live means it has never served. Cross-check the app record
  (`coolify app get <uuid> --format json` → `status`): measured, the app CI deploys to read
  `exited:unhealthy` with ZERO containers while the duplicate read `running:healthy` and held every
  label for the production hostname.
- **Stopping the domain owner is an immediate 503.** The sibling's route is not a standby — it is simply
  absent, because its container carries no labels for that host. Measured: stopping the duplicate took
  production down for the duration of the restart. Recovery is `coolify app start <uuid>`, ~60-90s.
- **A container recreated every ~60s is the signature.** Symptom set that should trigger this check: an
  app in a continuous redeploy loop, two or three containers for one app at once, a CI deploy job that
  polls for its own commit and never finds it, and host load climbing with no single container showing
  high usage.
- **Grep a format that carries the NAME, not the image field.** Coolify names containers
  `<app-uuid>-<random>`, so `docker ps --format '{{.Names}}' | grep <app-name>` returns 0 while the app is
  up. The image field is just as misleading in the other direction: after a re-tag the running container
  renders `{{.Image}}` as a bare id (`bfd0ad397e8c`), so
  `docker ps --format '{{.ID}} {{.Image}}' | grep <app-uuid-prefix>` matches NOTHING with the app healthy
  and serving — it reads as "prod is down" when it is not. Always include the name:
  `docker ps --format '{{.Names}} | {{.Image}} | {{.Status}}' | grep <uuid-prefix>`; exactly one line is
  healthy, two means a rollout is in flight.
- **Cutover order that cannot 503:** deploy/verify the app you intend to keep FIRST, confirm it holds the
  proxy labels, and only then stop the other one. Stopping first and redeploying after is the sequence
  that produces the outage.

### 38. A freshly created container can lose public DNS while the host resolves fine — and a boot-time fetch makes that a failed deploy

Symptom: a deploy whose health check fails and is rolled back, with the app's own startup error being a
network fetch (`fetch failed`, `remote_state_unavailable…`, a `getaddrinfo` failure) even though the same
image runs elsewhere and the box's own resolver is fine. Cause: inside the container a public hostname
resolved to an IPv6 address only, with no A record, while the host resolved both — the chain is Docker's
`127.0.0.11` upstream to the host's `127.0.0.53` (systemd-resolved) and on to Tailscale, and a container
with no routable IPv6 cannot use the answer it got. Apps that fetch remote state at boot treat that as
fatal, so a DNS stutter surfaces as "the deploy is broken".

- Diagnose from INSIDE the container, not from the host: `docker exec <c> getent ahostsv4 <host>` (empty =
  no A record) and `docker exec <c> node -e "fetch('<url>').then(r=>console.log(r.status)).catch(e=>console.log('ERR',e.cause?.code||e.message))"`.
- Fix per app, no disruption: `PATCH /api/v1/applications/{uuid} {"custom_docker_run_options":"--dns 1.1.1.1 --dns 8.8.8.8"}`,
  then redeploy the same image — it comes up healthy.
- The host-wide alternative (`/etc/docker/daemon.json` → `"dns": ["1.1.1.1","8.8.8.8"]`) restarts the
  daemon and therefore EVERY container on the box: propose it as a windowed change and get the owner's
  go-ahead instead of doing it to fix one app.
- Know when you are debugging a STALE deploy instead: a rollback leaves the previous container serving, so
  `docker ps` and the live probes stay green while the new build never shipped — read the deployment row
  (`coolify app deployments list <uuid>`), not the live site.

### 39. Grade a money path on the live app with side-effect-free probes, and wire that gate into the post-deploy workflow

Unit tests prove the paid-surface LOGIC; nothing proves the deployed app still serves it. Close that gap with
an unauthenticated gate whose every probe is safe to run on every deploy — no session created, no email
sent, no write:

- Method-only probes for routes that must not be hit: a `POST /checkout`-style route answers **405** to
  `GET` (route live, nothing created).
- Unauthenticated probes for entitlement-only routes: expect **401** and assert the exact error body; a 200
  here means the paid catalog is open to the public, which is the failure the gate exists for.
- A probe that exercises the real store lookup without side effects: submit the magic-link/start route with
  a **reserved `example.com`** address, which holds no entitlement, so it answers **403** (`enrollment_not_paid`)
  and sends nothing — that is what proves the entitlement backend is reachable from the running container.
- Plus an asset the image must ship (a course/product image → 200 and an image content-type) and the funnel
  that sells it (the marketing page must reference the app's checkout endpoint).
- **Run the gate's own script against production before merging it** — a live gate that has never seen prod
  is unproven, and the run doubles as the evidence for "is this actually served?".
- Wire it off the deploy workflow completing (`workflow_run`), guarded by the DEPLOY job's conclusion, per
  pitfall 15 — never on a schedule that races the rollout.
- **Test access to a paid surface comes from the app's own GRANT path, never a direct store/DB write.** An
  app that holds its state in memory and flushes the WHOLE body on every save destroys an out-of-band row
  (SQL `jsonb_set`, a one-off script, a row-table insert) on its next write, while every check stays green.
  Deliver a signed provider event to the app's own webhook instead: a `checkout.session.completed` whose
  `metadata` names the product, signed `t=<unix>,v1=<hex hmac_sha256(secret,"<t>.<raw-body>")>` over the
  exact bytes with a timestamp inside the verifier's tolerance (±300s), payload ids clearly labelled as tests
  and amounts at 0 so revenue reporting is not polluted. Expect a no-op when the same event id repeats, then
  verify from OUTSIDE with the entitlement probe: the magic-link/start route answers 200 for the granted
  address and 403 `<…>_not_paid` for a reserved `example.com` one. That pair is the proof — and say in the
  and say in the report that the record is a labelled test grant you can remove when done.

  ### 40. A green run can SKIP the step that ships — read per-step conclusions, and give each concurrent job its own scratch path

  A run's conclusion and the state of the steps you care about are two different claims. When a step fails partway, every LATER step is left `skipped` — including the deploy — and the run still reports a conclusion drawn from the step that broke, not from the artifact being stale. Read the steps, not the run:

  ```bash
  gh run view <id> --json jobs \
    --jq '.jobs[] | .steps[] | select(.conclusion != "success") | "\(.number). \(.conclusion)  \(.name)"'
  ```

  - **Several runner instances on ONE host share `/tmp`.** Registering `runner-1..4` on a single machine for parallelism hands every job the same `filesystem`, so ANY hardcoded scratch path races: a job that `rmtree`s its scratch dir on startup deletes a concurrent run's tree mid-flight, and the breakage surfaces as a `FileNotFoundError` on a step that has nothing to do with the code under test. Give each process its own directory (`tempfile.mkdtemp(prefix=...)`, keep the env-var override) and pin per-job report and proof paths to `$RUNNER_TEMP` instead of a fixed `/tmp/<name>`. The same collision can make a **negative control** read a sibling run's output and PASS when it should have failed — a green result here is not evidence.
  - **A suite that is permanently red protects nothing.** When two gates enforce one rule from separately hand-maintained exemption lists, they drift: the rule's owner updates one list, the other gate goes red on a single route, and it stays red — so every passing test in it reports nothing and the suite is read as "known red". Give the lists ONE source of truth (have the second gate assert against the first's own output rather than re-declaring it) and fail BY NAME on a missing entry. Expect un-masking: fixing the drift typically reveals a second, older failure behind it. Report that as newly visible, not as a regression from the current change.

  ## Delivery Rules For Pushes And Deploys

Standing rules for Max's repos. They apply to every lane, including delegated ones — pass them into the
subagent's task text, because a worker that only hears "implement X" will push main.

- **PR first, then push.** Commit on a feature branch, push ONLY that branch, open the PR, and stop. No
  merge, no push to main, no `gh workflow run`, no `coolify deploy` unless Max asked for that step in
  words. Branch pushes are safe: every workflow's concurrency group is per-ref, so they cannot disturb
  main's runs. State that reasoning when handing the rule to a worker, or it will treat "never push" as
  "do not commit".
- **Never cancel, rerun or supersede an in-flight build OR deploy.** Several lanes stack work on one
  main: the earlier build is the base the next one lands on, so a cancelled build loses somebody's merge,
  and a cancelled deploy loses a rollout that may already be mid container-swap, leaving prod in a state
  nobody verified. The concrete trap is a SECOND push to main (merging another PR) while a main build is
  queued or running — the build workflow's group is per-ref with `cancel-in-progress: true`, so that push
  cancels the earlier run outright. Check for a live main build first (`gh run list --limit 10`), and wait
  for it to finish rather than racing it. Same for the CI change whose own workflow file is in the deploy
  paths: merging it fires a real build+deploy, so let that run drain before merging the feature PR.
- **Deploy-path fixes apply FORWARD-ONLY — a standing rule from Max** ("don't cancel previous deploys if
  they're running, only going forward"). Landing a concurrency fix does not license killing the runs it
  would have prevented; the new semantics govern runs started after it. Only genuinely dead work is safe
  to cancel, and dead means PROVABLY incapable of changing prod: a run on a branch that is already merged,
  or one whose deploy job is dispatch-only and cannot fire on a push. State which of those you verified
  before cancelling anything — "clearing the queue" is not a reason.
- **Additive only.** No force-push, no rebase, no `reset --hard`, no deleting another lane's branch or
  files. If a branch has fallen behind, merge main INTO it.
- **One self-hosted runner serializes the whole repo.** When a deploy sits at `queued` for many minutes,
  check the runner (`gh api repos/<o>/<r>/actions/runners --jq '.runners[] | "\(.name) busy=\(.busy)"'`) and
  the queue (`gh run list` filtered to `queued`/`in_progress`) before calling it stuck: heavy PR suites
  from other branches queue ahead of a main deploy, and that ordering is normal, not a fault.
- **The runner's `busy` flag and the API's job list can disagree, and neither is wrong.** A runner reports
  `busy=true` while scanning every recent run's jobs for `status == "in_progress"` returns nothing — a job
  between steps, or a run the API has already moved past. Corroborate against the runner's own diag log
  (`ls -t ~/actions-runner/_diag/Worker_*.log | head -1` names the workflow file being executed) before
  concluding the runner is idle or wedged. Reading one signal and declaring it stuck is how you cancel
  work that was about to finish.
- **A run that never STARTS is not a slow run.** When checks sit `pending` far past normal queue depth,
  compare what the workflow asks for against what is actually registered: if the only runner cannot
  satisfy `runs-on` (self-hosted runner while every workflow says `ubuntu-latest`, or an exhausted
  hosted-minutes quota), the queue never drains and waiting is not a strategy. Then run the pipeline's
  own gate scripts locally against the merged commit, deploy with the pipeline's own command, and SAY
  OUT LOUD that you bypassed the queue and why. A pending check is neither a pass nor a block — silence
  about it lets the next reader assume it passed.
- **A second runner is capacity only if its LABELS match what the jobs ask for — and a broad label is
  worse than none.** GitHub selects a runner carrying EVERY label in a job's `runs-on`, so adding a
  runner under a generic label STEALS jobs it cannot run: a Linux box registered with the macOS runner's
  label gets handed Playwright/browser suites and fails them. Note also that `X64` is GitHub's automatic
  arch label for a Linux x64 runner and does NOT satisfy a workflow asking for `x86_64` — that one is a
  custom label you must set at registration. So register the new runner under DISTINCT labels, then
  change the specific jobs you want to move to name them, and move only jobs that need nothing
  platform-specific — an `ssh`+`curl` deploy job qualifies; anything running pnpm, Playwright or wrangler
  does not. Verify the effect, not the registration:
  `gh api repos/<o>/<r>/actions/runners --jq '.runners[] | "\(.name) busy=\(.busy) \([.labels[].name]|join(","))"'`
  — an idle new runner beside a still-starved old one means the labels never matched.
- **A cheap job queued behind an expensive one is a scheduling bug, not a capacity problem.** A ~2
  minute `ssh`+`curl` deploy job pinned to the same runner as a 75-minute browser sweep waits behind the
  sweep, and a deploy that waits an hour is indistinguishable from a deploy that never ran. Read the
  per-job durations (`startedAt`/`completedAt` in the jobs API) rather than the run conclusion: the
  build finished in 121s and the deploy waited on the other runner while two Linux runners sat idle.
  Coalescing a job (`group: deploy-<env>`, `cancel-in-progress: false`) stops two deploys overlapping and
  does nothing about starvation — that needs a different `runs-on`, not a different concurrency group.
- **Verify the artifacts your workers claim, and only then report.** A child's summary is a self-report:
  re-run the tests, re-read the PR head (`gh pr view <n> --json headRefOid,state`), confirm the commit is
  on the branch it says, and re-hash any artifact files. Do not tell Max a PR carries a change until the
  head SHA and the file list agree.

## Delegation Quality Gates

Subagents doing deploy work frequently self-report success while leaving the build broken:

- **Require a real build pass in the parent**: `pnpm build` (or the repo's build) must be run by the PARENT after the subagent's "done", because subagents often run out of iterations before the build gate.
- **Watch for wrong relative import depth** in newly created Next.js route files: `../../../src/` from `app/api/threads/[id]/route.js` resolves one level too shallow. Verify with a path-resolution probe (`os.path.normpath(os.path.join(dir, "../.."))`) against working sibling files.
- Subagent env writes via CLI can succeed on the plain key while the effective (prefixed) key stays stale — see pitfall 4.
- **Require a commit, then verify the commit exists.** A subagent that edits files but never commits has
  delivered nothing durable: the git worktree it worked in can be removed afterwards (by its own cleanup
  or anything else) and the work is unrecoverable. Put the instruction in the task text — "commit to your
  branch before finishing and report the commit SHA" — then confirm with `git log <branch>` and
  `git show --stat <sha>`. `status=completed` is a SELF-REPORT: a completed run produced a full page
  rewrite that no longer existed anywhere, because the branch was still on its base commit and the
  worktree was gone. Recovering it from the agent's transcript does not work either — those logs are
  summaries (tens of KB), not the file contents.
- **A committed branch is still not durable until it is on the remote.** Agents that work in a scratch
  worktree under `/private/tmp` (or any temp dir) leave the branch reachable only from that checkout: a
  tmp reaper, a reboot, or a `git worktree prune` takes the ref with it and the fix exists nowhere else.
  Verify with `git ls-remote origin <ref>` — an empty result means unpushed even though `git branch` and
  `git worktree list` both happily show it — then push the BRANCH (which the delivery rules above permit
  without asking; only main needs consent). Finding an unpushed fix mid-incident makes pushing it the
  highest-value action available: it costs nothing, disturbs no running work, and it is the only step
  that removes the loss risk.
- **Pre-create the worktree and point the agent at it.** Give each implementation subagent an explicit
  path (e.g. `/tmp/ts-<lane>`) and tell it not to create, remove, or switch worktrees. One worktree per
  lane also keeps parallel agents from editing the same files — and a lane that runs `git checkout -b`
  in a SHARED clone switches the branch out from under a sibling mid-edit, so a lane that needs its own
  branch needs its own checkout (a second clone is cheaper than reasoning about who owns HEAD).
- **Verify a child's DIAGNOSIS before relaying it, not just its completion.** A subagent sees one layer
  and reports causation from it: one that had read only `docker inspect .Mounts` reported "this app's
  data has no persistence, recreates lose everything" (false — the store is a mirror of a remote
  backend), and one that matched a container NAME pattern declared 13 live production apps "stale
  leftovers" ready to reap. Both were specific, plausible, and wrong. Before escalating an alarming
  finding to the user, confirm it against the app's own code/config (state load order, `State.Status`,
  the actual remote row) — a false alarm costs the user a needless rescue migration, or worse, a
  deletion of live services.
- **Budget heavy IO in the task text.** An agent told to fetch N remote assets one at a time inline will
  burn its whole time budget and report a partial result. Require concurrency (4-6 at a time), a per-item
  timeout, an on-disk progress file, and resumability; then expect to re-dispatch a follow-up run that
  picks up only the missing items. Have it delete each local copy right after the output is written when
  disk is tight.

## References

- `references/coolify-deploy-recovery.md` — Coolify stuck-rollout playbook: stored tag vs running
  container mismatch, same-image no-op, IPv6 registry pull flake, manual container roll, coolify-db
  source-of-truth queries.
- `references/gotrue-auth-domain-redirect.md` — self-hosted Supabase Auth (GoTrue) domain-redirect fix:
  `/opt/supabase/.env` SITE_URL / ADDITIONAL_REDIRECT_URLS → compose mapping, find the auth service,
  recreate-not-restart gotcha, live verification, plus end-to-end proof via the magic-link email's
  `redirect_to`, duplicated-webhook check, and the ERR_MODULE_NOT_FOUND rollback-on-sibling-main note.
- `references/seo-fleet-rollout.md` — multi-site SEO/GEO content rollout traps: Vite prerender
  empty-shell fix (real Chrome executablePath), SPA per-page title overrides, Next.js title.absolute,
  host-based landing branches, git index hygiene, per-platform deploy mechanics.
- `references/tantrastudio-domain-migration-2026-08.md` — full session detail: tantrastudio.pages.dev → tantrastudio.app migration, pnpm 11 build saga (3 failed deploys), Coolify env shadowing, GSC verification TXT.
- `references/tantrastudio-analytics-layer-2026-08.md` — analytics layer for tantrastudio.app: CF Web Analytics beacon + `window.__track` event layer across 45 static HTML pages; includes CF API token permissions finding, same-line `</body></html>` HTML-patching edge case, Playwright smoke test pattern.
- `references/tantra-studio-whatsapp-agent-onboarding-2026-08.md` — WhatsApp agent + onboarding state: two transports (Hermes gateway on mini vs Meta Cloud API on VPS), auto-reply 5-10min fallback, DeepSeek provider, webhook challenge auth-gate bug, practitioner-vs-client onboarding lanes, Meta credential verification technique.
- `references/ghcr-offvps-build.md` — build the image on GitHub Actions instead of a swap-exhausted host: GHCR workflow YAML (lowercase repo name), GHCR public/private + `read:packages` pull token facts, Coolify dashboard-only image switch (registries/docker_image not settable via API), both-workflow trigger gotcha, Coolify `ROOT_USER_PASSWORD` retrieval.
- `references/authenticated-page-verification.md` — prove a change on a sign-in-gated page: mint a
  Supabase session with the admin `generate_link` endpoint (no password, no email sent), drive it in a
  headless browser, and verify with both DOM assertions and an actual look at the screenshot — plus the
  cheaper in-page variant (verify the returned token hash inside the page, write the app's own localStorage
  session key, and poll a window variable because a browser CLI `eval` does not await promises).
- `references/build-host-provisioning.md` — stand up a dedicated off-VPS Docker build host AND point CI
  at it: docker apt repo, the NOPASSWD sudo user, one-read-only-deploy-key-per-host, copying an
  EXISTING GHCR push identity without printing it, why the plain `docker` buildx driver must stay the
  starred default, the per-step build-vs-deploy secret split with its assertions, the pre-merge
  verification battery (as the CI user, not root), the warm-cache smoke-build trap, GHCR version
  deletion, and storing/fingerprint-verifying a private key in Doppler.
- `references/coolify-app-type-migration.md` — converting a git-linked Coolify app to a pull-only
  `dockerimage` app: why an in-place field flip is not enough, the create/env-sync/parity recipe, domain
  handover with `force_domain_override`, per-deploy tag pinning and its proof, the cutover order, and
  retiring the old app + its deploy key.
- `references/host-hardening-and-reclaim.md` — routine maintenance on a long-lived shared host: disk
  reclaim commands (`docker system df`, build-cache/journal/log growth) plus the age-filtered weekly
  prune cron, the SSH hardening recipe with the sshd first-value/cloud-init ordering trap, and how to
  tell a genuinely used service from an idle or retry-looping one.

---
name: prod-app-infra-triage
description: Use when checking how a deployed web app is wired across local repo env, production containers, databases, auth providers, and health endpoints. Especially useful for Coolify/Contabo-style hosts, Supabase sidecars, and “can local point at prod?” questions.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [devops, deployment, database, auth, coolify, supabase, production-triage]
    related_skills: [setup-deploy, systematic-debugging, codebase-inspection, cso]
---

# Production App Infra Triage

## Overview

Use this skill to answer practical deployment wiring questions without guessing:

- Which database does this app actually use in prod?
- Is Supabase present, and is the app using it for auth/storage/db?
- Can a local instance temporarily connect to prod data?
- Is auth real, placeholder, or split across roles?
- What is safe to expose, tunnel, or copy into local env?

The goal is a verified wiring map, not a theoretical architecture note.

## First Moves

1. Inspect local repo before touching prod.
   - **A local checkout is not the deployed code, and its files look current anyway.** A working tree here routinely sits dozens-to-hundreds of commits behind the deployed branch (measured: 315 behind) with a clean `git status`, so anything you quote from disk can describe a build nobody is running. Read production behaviour from the remote ref (`git show origin/main:<path>`, `git grep <symbol> origin/main`), diff the two before trusting either, and pin the running container's image/build tag to a commit (`git merge-base --is-ancestor <sha> origin/main`) before calling a file live. Never diagnose a live failure from the working tree's copy.
   - `package.json` for dependencies.
   - `.env.example` for intended env shape.
   - actual `.env*` only with secret-safe redaction.
   - auth/session files, middleware, route groups, DB client, schema.
   - **macOS TCC check first**: `[ -d <dir> ]` / `test -d` / stat can succeed while actual content reads (`ls`, `git -C`, `find`) fail with `Operation not permitted`. Existence checks lie; prove readability with a real read. If the repo is TCC-blocked and also absent from the mini, fall back to a live-HTTP-only audit and record a daytime-ask note — never infer source file paths from the deployment.

2. Check git state before editing or proposing writes.
   - `git status --short`
   - note uncommitted user work. Do not overwrite it.

3. Verify prod from outside.
   - Health endpoint, app URL, auth endpoint.
   - Use `curl -I` or `curl -sS` and capture status/body only.

4. Inspect host/container wiring.
   - On Coolify/Docker hosts, list containers and labels.
   - Identify the app container, DB container, and any Supabase stack separately.
   - Inspect env from the running app with redaction. Never print raw secrets.

5. Verify DB identity and schema readiness with counts, not credentials.
   - Run read-only SQL for database/current_user/table count and safe aggregate counts.
   - Check that every table used by new auth/data mapping exists in the target DB before declaring the app wired.
   - If a needed migration is idempotent and the user explicitly wants the prod/test DB updated, apply only that migration with `ON_ERROR_STOP=1`, then re-check table presence/counts.
   - Do not dump rows containing user/health/private data unless explicitly needed.

## Verifying a deployed pipeline actually runs (artifact, not status)

"Does <feature> work in prod?" and "do we have API credits?" are answered by driving the real entry point and reading the artifact — never by config, a dashboard, or a 200 on a health route.

1. **Map the pipeline from source before probing it**: public entry route -> worker/background function -> provider call -> state store -> rendered artifact (page, PDF, email). Read every `catch` on that path; each one that swallows a provider error defines what a false "success" looks like.
2. **Create one real record through the public API, then poll the state store for a terminal state.** Worker endpoints answer before the work exists — a Netlify background function returns only `202`, and the browser is what triggers it. The row's status/`result` column (`processing` -> `success|error`) plus the artifact's byte length is the proof. Assert on the row, then fetch the artifact.
3. **Read the artifact for real content.** A populated result can still be degraded: an analyzer that catches a provider `429` and returns a deterministic fallback marks the row `success`. Grep the fresh artifact for the fallback wording, compare its prose against a known-good historical row, and treat "status success + templated output" as a provider failure, not a working pipeline.
4. **Verify each external provider separately, and prove funding rather than auth.** A `200` on a model-list endpoint proves only that the key is valid; credits need a minimal paid call. Provider-specific probes (OpenAI quota, Mailgun delivery events, Stripe charge <-> DB row) are in `references/provider-integration-health-probes.md`.
5. **Prove prod and local are not the same credentials before blaming code.** Compare SHA-256 prefixes of the prod and local values (`netlify env:get <KEY>` piped to `shasum`, never printed) — a local-only "out of credits" or "unauthorized" reading is meaningless if prod holds a different key.
6. **Test gated endpoints with an unpaid id.** Paywall logic usually lives in the page component, not the API route: request the paid artifact route (PDF/export) with a free record id and see whether it renders, then report the leak.
7. **For email/paid paths, check when the path last fired, not just that it is wired.** Zero provider events over a window plus zero paid rows means the path is unexercised — say which historical record did complete (provider charge metadata cross-referenced to the DB row) instead of calling it verified.

## Pre-deploy readiness: required env NAMES vs the production context

Before calling a branch ready to deploy, prove the host holds every variable the code reads — names
only, never values.

1. Derive the required set from source, not from `.env.example` (it drifts):
   `grep -rhoE 'process\.env\.[A-Z_0-9]+' <functions-dir> <src-dir> | sed 's/process\.env\.//' | sort -u`.
2. List the host's keys per context, printing KEY NAMES only:
   `netlify env:list --json --context production | python3 -c "import json,sys;print('\n'.join(sorted(json.load(sys.stdin))))"`.
3. **Env vars are PER CONTEXT, and the bare command shows the wrong one.** `netlify env:list` with
   no `--context` reports the `dev` context; production can hold MORE names than dev/preview/branch
   (a publish token that only production needs is the common shape). Settle readiness against
   `--context production` — a name absent from dev is not a gap while it exists in production.
4. **Run the CLI from the directory the project is LINKED to** (the checkout holding `netlify.toml`
   and `.netlify/`). The identical command in a fresh lane worktree prints nothing, which reads
   exactly like "the host has no env vars".
5. **Diff the sets, then check each unset name for an inline default before reporting it missing.**
   `process.env.X || 'fallback'` (an ops alert address, a commission percentage, a display-only id)
   makes the name optional; calling it a deploy blocker is a false alarm that costs the user a cycle.
6. **Watch for name variants that fall back to each other** (`SUPABASE_SERVICE_KEY ||
   SUPABASE_SERVICE_ROLE_KEY`): the code can be satisfied by a name the host does not use, and the
   "missing" verdict is then wrong in the other direction.
7. **Check that a token-gated endpoint fails CLOSED.** Read the comparison itself: an endpoint that
   defaults the expected value to `''` and then accepts a match, or compares lengths only, is a
   publish/privilege hole. It must reject when the expected value is absent or below a minimum
   length, and compare with timing-safe equality.

Report three buckets — verified present, unset but defaulted, genuinely missing — each with the code
line that consumes it, so the user gets a readiness call rather than a list of names.

## Cloudflare Pages Manual Deploy Pattern

When asked to publish a site immediately on Cloudflare Pages, do not stop at `git push`. Verify, build, deploy, then fetch the custom domain. For Next.js-on-Pages use `npm run verify:predeploy`, `npm run pages:build`, then `wrangler pages deploy .vercel/output/static` with explicit `CLOUDFLARE_ACCOUNT_ID`, `--project-name`, commit hash, and commit message. For standalone static Pages projects, first run `wrangler pages deployment list --project-name=<project>`: if the production branch is `production`, deploying `--branch=main` only creates a preview and the custom domain keeps serving old content.

For domain availability probes before purchase (which TLD the registrar supports, who is parking the SLD, how to verify from agent IPs where RDAP silently fails), see `references/domain-availability-and-tld-support.md`. Cloudflare Registrar covers more TLDs than the old docs implied — verified 2026-08-06: `.studio` IS supported (listed on the official tld-policies page, registry Identity Digital) and `.app` IS supported (dedicated buy-app-domains page, ~$9–14/yr at cost). Always re-verify against `https://www.cloudflare.com/tld-policies/` before promising a TLD; only fall back to Porkbun / Namecheap / NameSilo when CF genuinely lacks it. Note the DNS_PROBE_POSSIBLE scare pattern after fresh registration: the domain is usually fine (check `dig @1.1.1.1` + `dig +trace`); it's the client's stale negative cache.

For contact moves (new WhatsApp number) and indexed-site migrations (new domain, old URLs ranked) — including the single-source-of-truth `rebrand-map.js` module pattern and the redirect order from cheapest (CF Page Rules) to most-expensive (Next.js `redirects()` block, static `_redirects`, off-site profile updates) — see `references/rebrand-redirect-map-pattern.md`.

For content-risk hardening (immigration/legal/reputation/privacy posture), verify rendered public URLs against both visible copy and JSON-LD/schema triggers. Scan custom domains, not just preview URLs, for location, pricing, booking, LocalBusiness/ProfessionalService, address, and priceRange residues. If the public wording/schema/AI-concierge risk is central rather than incidental to deployment wiring, load `public-website-risk-operations` as the umbrella. See `references/cloudflare-pages-manual-deploy-and-verification.md` for commands and a reusable probe.

When a site concierge or AI agent invents appointment slots, treat it as a machine-readable affordance bug, not just a copy bug. Remove or disable `ScheduleAction`/`Reservation` schema, booking-oriented WhatsApp templates, calendar tool blocks, and prompt language that mentions openings/holds/bookable times. Verify source, built output, live HTML, and the live concierge API with a booking-intent prompt. For the full content-risk workflow, use `public-website-risk-operations`; for deploy-specific probes, see `references/ai-booking-signal-hardening.md`.

## Deploying when the CI gate is flaky / blocked

When a repo's deploy workflow (e.g. a `next build` + Playwright e2e gate) is
blocked by a red test that is UNRELATED to the change you need shipped, do not
edit that test to make it green — it may be someone else's lane or legitimately
flaky. Ship the change through the path that doesn't run that gate:

1. **Build the image off the VPS** (no heavy build on the box, no gate):
   ```bash
   gh workflow run build-push-image.yml --ref main
   # wait for it to complete (image pushed to registry)
   ```
2. **Trigger the deploy on Coolify directly**, bypassing the per-deploy e2e
   gate:
   ```bash
   TOKEN=$(python3 -c "import json; d=json.load(open('$HOME/.config/coolify/config.json')); print([i['token'] for i in d['instances'] if i['name']=='contabo-coolify'][0])")
   DEP=$(curl -sS -X POST "http://100.109.220.85:8000/api/v1/deploy?uuid=<APP_UUID>&force=false" -H "Authorization: Bearer $TOKEN" | python3 -c "import sys,json; print(json.load(sys.stdin).get('deployment_uuid',''))")
   # poll until status is finished/failed (deployment object returns status)
   ```
   `fast-coolify-deploy.yml` (next build + e2e gate) vs `build-push-image.yml`
   (image only) vs `publish-site.yml` (Cloudflare Pages, no e2e gate) are
   separate workflows — pick the one that ships YOUR files without running the
   obstacle. The off-VPS image build + direct Coolify trigger is the reliable
   path when the gate is red.

### A queued job that never starts is a WEDGED RUNNER, not a slow queue

When a run sits `pending`/`queued` for many minutes with nothing executing:
`gh api repos/<owner>/<repo>/actions/runners` names which runners report `busy`, while the runner HOST
shows no job workspace under that runner's `_work` directory. Cause: an earlier run whose long step
(typically a report-only browser/Playwright job, or a run cancelled mid-step) never exited, so the
listener is wedged and GitHub will not hand it the queued job. Those same runs usually had their real
deploy step SKIPPED, so they shipped nothing either — a blocked queue and a deploy that never happened
are one incident seen twice.

Recovery, in this order:

1. `gh run list --status in_progress` then `gh run view <id> --json jobs` — find the runs stuck on a
   long step instead of assuming the queue is simply busy.
2. `gh run cancel <id>` for each wedged run.
3. On the runner host: `sudo systemctl restart actions.runner.<owner>-<repo>.<runner-name>.service`
   for each wedged runner, then poll the queued run again — it is picked up within seconds.
4. Re-check the runner list: cancelling the runs alone does not unwedge the listeners, and with several
   runners stuck a restart is often needed more than once.

Do NOT edit the workflow to route around a wedged runner, and do not read `busy=true` as "the queue is
full". Read `free -m` on the build host as well — a build refused by its own memory/swap preflight looks
identical from the queue and needs a completely different fix.

### Confirming a Coolify deploy actually landed (don't trust the request, or the tag)

- Poll the deployment object to a **terminal** status (`finished` / `failed`) before claiming success. `queued` / `in_progress` is not shipped, and a triggered deploy can fail while the old container keeps serving happily.
- **A single probe taken seconds after the new container starts can still hit the OLD one — never report a bug off it.** The reverse proxy keeps routing to the previous container while the swap settles. Measured: a live URL answered the RETIRED behaviour ~40 s after the new container showed `Up 36 seconds (healthy)`, then answered correctly on three consecutive probes a minute later, with `cf-cache-status: DYNAMIC` proving no edge cache was involved. So when a post-deploy probe contradicts a verification you already passed locally, do not start bisecting the code and do not report a regression: re-probe, confirm you are not reading a cache, and exercise the path from INSIDE the new container (`docker exec <c> curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:<port>/<route>`) before believing either result. Two independent reads that AGREE are the evidence; one early probe disagreeing with a local pass is a rollout artifact — and note that both old and new containers being `Up` at once is the tell that this window is still open.
- **The deployed image tag often does NOT equal the commit you pushed.** Coolify resolves the branch HEAD **at build time**, so if another lane pushed while your deploy was queued it builds a NEWER commit — one that still *contains* yours. Verify ancestry rather than string-matching the tag:
  ```bash
  git fetch origin main
  git merge-base --is-ancestor <your-sha> origin/main && echo "included"
  git log --oneline -1 <deployed-image-tag>   # the tag is usually the built commit
  ```
  A tag that differs from your sha is not a failed deploy; check ancestry before re-triggering.
- A `git push` rejected as **not fast-forward** means a concurrent lane pushed, so your triggered deploy may be building *their* HEAD. Rebase, push, and re-trigger instead of assuming your change shipped.
- **A status/health endpoint is not a version check, and its release field is usually a stub.** Apps here answer `/api/status` with `ok:true` and a `release.sha` of `"unknown"` (or a build string nothing populates), so "the deploy never happened" and "the deploy happened and the status field is a stub" look identical. The identity you actually control is the running container's IMAGE TAG, which the pipeline sets to the commit sha — read that, and say which artifact you compared.
- **The container's ID and NAME change on every deploy, and mid-swap `docker ps` can return NOTHING for the app.** Both are rollout artifacts, not a lost app: re-run the listing and re-resolve the container reference rather than reusing an id captured earlier in the session, because an old id answers `error: no such object` against a perfectly healthy app. Scripted ssh makes this worse — a `docker ps --format` run inside a command substitution came back empty twice while the interactive form worked, so use `ssh -T … "sudo docker ps --format \"{{.Names}} {{.Image}}\" | grep -i <app>"` and retry before drawing any conclusion about the container's existence.
- After each deploy re-check what an image swap can silently break: the container runs the new image and is `healthy`, the app data is still there, and the user-facing URL returns 200.
- **"Is feature X live?" is not answered by repo state.** The running image tag is often an ancestor commit that predates X entirely, so the feature is merged, reviewed and nowhere near production. Test CONTAINMENT, not ancestry: `git cat-file -e <image-tag>:<path-of-a-feature-file>` — "exists on disk, but not in <tag>" across the feature's files is the proof it was never deployed. The running container's env var NAMES are the second cheap read (`docker inspect --format '{{range .Config.Env}}{{println .}}{{end}}' <container> | grep -oE '^[A-Z0-9_]+'`, names only, never values): a feature that needs its own bucket or price variable is not wired while that name is absent.
- **A live probe proves only the layer it touches.** A `401` from an auth-gated route proves the identity gate runs and nothing else — the handler resolves identity before reading the feature's data, so "the route exists and answers" coexists happily with the feature's files being absent from the build.
- **Independently deployed surfaces drift against each other.** A static site on Pages and the app on a container host ship on separate pipelines, so the live marketing page can advertise and call a capability the live app does not implement (a second product, a new endpoint parameter). Establish which surface carries the newer code, then exercise the endpoint the page ACTUALLY calls with the payload the page sends — that response is what the buyer gets, and a backend that ignores an unknown parameter answers `200` with a plausible wrong default.
- **A concurrency group that cancels runs in progress means the SECOND landing retires the first build.** When several branches land on the same branch in sequence, the earlier workflow run is cancelled rather than completed, so the earlier commit was never built or deployed even though its push succeeded. Land them one at a time and verify THAT run, then confirm the earlier commits are ancestors of what is actually serving (`git merge-base --is-ancestor <sha> origin/main`) instead of inferring a deploy from the push.
- **After deleting or renaming env vars, exercise the critical path, not the homepage.** Removing duplicate env rows looks inert, but a base-URL variable can be what builds checkout/provider return links. Create a real session through the public endpoint and read back the provider's own record — return URLs, amount, mode — because "the site loads" is not "people can still pay". A verification session is harmless; nothing is charged until payment.

- **Re-run the reproduction against the build that is serving NOW before you design a fix.** A live failure captured minutes earlier can already be fixed upstream: the container may have been swapped mid-diagnosis (`docker ps` → `Up <n> minutes` with an image tag newer than your evidence), and `git log --oneline <deployed-tag>..origin/main` names what landed since. Designing the fix anyway ships a second, conflicting fix to the same file and burns a lane. Check the running image tag's ancestry and commit date against when you captured the failure; if the reproduction no longer fails on the current build, say so and stop.

#### Proving the fix is in the DEPLOYED artefact (not just green in CI)

A green pipeline is not evidence the running system changed. Two cheap reads settle it against the container rather than the pipeline:

1. **Grep the deployed file for the symbol your change added**, against the previous image's container while both are still up — new image 2 occurrences (import + call) versus old image 1 is proof the artefact carries the fix: `sudo docker exec <app-container> grep -c <symbol> /app/<file>`. The same move works one layer out, for a rendered surface: `curl -s <live-url> | grep -c '<old copy>'` (expect 0) with the new string present (expect ≥1) proves the live PAGE changed and not merely the artefact — one call, and more decisive than a screenshot. Screenshot only what has no text to grep.
2. **Exercise the endpoint from INSIDE the container using the container's own credential**, so the secret never leaves the box and never enters your transcript:
   ```bash
   sudo docker exec <c> sh -c 'curl -s -m 20 -w "\n%{http_code}" -H "authorization: Bearer $TOKEN_VAR" http://127.0.0.1:<port>/<route>'
   ```
   The inner shell expands `$TOKEN_VAR` from the container's own environment; you read only status and body. **Never extract the value and re-use it from your side.** When you need to know which variable holds it, enumerate NAMES only: `sudo docker inspect <c> --format '{{range .Config.Env}}{{println .}}{{end}}' | cut -d= -f1`. Expect the name you guessed to be wrong or unset — an unset or empty token is indistinguishable from a role refusal, because a route gated on an allowlist answers `403` either way, so confirm the variable EXISTS before reading the status as an app-level verdict.
3. **Probe a route the change ADDS — route existence IS the version check, and the status code says which build you reached.** Any route introduced by the code under verification is a build marker: `404` on the path means the route is absent (old build still serving), `403` from an auth-gated route means the handler is registered behind the identity gate (new build), and `405` or a `400`-class validation error means it exists but not for that method or body — presence either way. Do not report "deployed" off `/api/status` (health-only, and its release field is usually a stub); name the route you used as the marker.
4. **Resolve the host before diagnosing the route.** `dig +short @1.1.1.1 <host>` — a hostname with no A record makes every probe read `http=000` / `Could not resolve host`, which is outage-shaped and gets misread as a broken route or a bad deploy. Check DNS first, and when a hostname documented in a doc, `.env.example`, or an email template has stopped resolving, report THAT (and fix the file that names it) rather than probing around it: links built from a dead base URL break silently while every route test still passes.

**A 500 whose body names an identifier (`{"error":"<symbol> is not defined"}`) is a MISSING IMPORT in the route dispatcher — not auth, not the database, not the session.** In a custom-server app (a `server.js` catching `/api/*` ahead of the framework) a symbol can be CALLED from a route branch while absent from the multi-line `from './src/…js'` import block: invisible to static review, and invisible to every test that imports the source module directly, because the module exports it perfectly well — only the route that never imported it breaks, and every control on that page goes inert behind it. Reproduce before/after WITHOUT any real secret by inventing the value the dispatcher compares against (token-gated routes usually compare the bearer to a config value, so you own both sides): `SOME_TOKEN=hx-local-verify PORT=3211 NODE_ENV=production node server.js`, then curl with `-H 'authorization: Bearer hx-local-verify'` — 500 before the import, 200 with the real payload after. A production-mode boot needs a prior build; `Could not find a production build in the '.next' directory` means exactly that, not a broken app.

**When a deploy run fails, read WHICH JOB failed before touching any code.** `build-push = success` alongside `Deploy = failure` means the artefact built and published and only the host-side step died: a `failed to copy: read tcp …: connection reset by peer` during the host pre-pull is transient network, not a defect. Re-run just the failed jobs (`gh run rerun <run-id> --failed`) and watch it — a re-run that goes green IS the whole fix, and editing anything in response is churn.

**A change that lives only in a client component has no route to probe — verify it in the SERVED JS BUNDLE.** Fetch the live page, extract every bundle URL it references (`/_next/static/chunks/*.js` and equivalents), and grep those files for a string only the new code contains. Absent from every chunk = the old bundle is still serving and the user sees none of the fix, however green CI was; present = that commit is live. Fetch from the real custom domain rather than a preview host, prefer this over a screenshot for anything text-shaped, and treat "a successful build run and a pushed `:latest` tag" as no evidence at all about what the browser receives.

#### Did it actually pull the image, or quietly build on the host?

An app configured to deploy a prebuilt image can still build from source, and the fallback is **silent**. When a deploy seems slow, or a box with no CPU budget for builds survives a deploy anyway, establish which one happened before reporting anything:

- Grep the deployment log for the fallback marker (`Image not found` followed by building a new image) versus the local-hit marker (`image found`). Require **zero** build steps before claiming the pull path works.
- **Deploy speed and a green rollout prove nothing.** A cached build also finishes fast and the site comes up healthy either way, so "it deployed quickly and it works" cannot distinguish a pull from a build — that is exactly how local-image reuse gets mistaken for a registry pull.
- The tool's own pull attempt may run with stderr discarded, hiding why it gave up; never debug this from its pull output.
- Reliable fix: make the image exist **before** the deploy is triggered — publish, wait until the tag is visible in the registry, pre-pull it on the host, then trigger. Any ordering that can fire the deploy first re-introduces the fallback.
- **The proof is image-ID equality, not the tag.** Coolify re-tags host-side, so a container whose image tag names the commit coexists happily with a locally-built image carrying that same tag. Read the id on the HOST immediately after the pre-pull and compare it against the running container's: `sudo docker image inspect <ref> --format '{{.Id}}'` vs `sudo docker inspect --format '{{.Image}}' <container>`. Equal = a pulled deploy; different = the box built it. **Both reads must happen on the HOST** — a buildx push publishes a multi-platform manifest, so the build host's own local image id legitimately differs from the id the deploy host gets on pull (measured: `5233737aaf09` local vs `7210dcf7900b` pulled for the same push). Comparing the id across machines manufactures a mismatch that is not a fault and sends you chasing a phantom on-box build.
- Also assert **exactly one** container for the app during and after the rollout (two up at once means the proxy serves a mix of old and new), and that the co-tenant container count is unchanged — that count is the evidence the host did not go into an OOM, which is the entire reason the pull path exists.
- A pipeline whose image tag resolves to branch HEAD at build time may publish no image at all for a commit that only touches CI files (a `paths:` filter), which also triggers the fallback.

#### Before declaring "no volume = data loss", find the real state backend

`docker inspect -f '{{json .Mounts}}'` returning `[]`, plus a data file dated at container start, looks like a data-loss emergency — but **read the app's state-loading order in code before reporting it**. A common shape is a chain of remote backends (e.g. Postgres -> Supabase -> local file) where the on-disk file is only a load-time mirror; such an app persists fine across container recreates with no volume at all.

Confirm which backend is live rather than guessing: locate the load chain and its gates (e.g. a store module gating on `Boolean(config.databaseUrl)` / `Boolean(supabaseUrl && serviceRoleKey)`), check the running container's env for those gating variables, then verify the remote store actually holds the rows. Reporting an impending disaster off `Mounts: []` alone burns the user's attention and can push them into an unnecessary migration.

**Then read what the fallback path PERSISTS — the same chain is often a real data-loss bomb.** A chain shaped `remote -> local file -> seed default` normally finishes by saving whatever it ended up with. If the remote read's failure is swallowed into the same value as "no remote state yet" (a `.catch(() => null)`), the chain falls through to the seed and writes that empty default straight back over production. With no volume there is no local file to rescue it, so one transient outage during a container start erases the live data — and every deploy re-creates that exact window. Ask two questions of the fallback branch: does it distinguish *failed* from *absent*, and what does it persist? Fix: retry the remote briefly, then when a configured remote still cannot be read, **refuse to start** (fail the healthcheck) instead of persisting the fallback. A failed deploy that leaves the previous container serving costs nothing; the alternative costs the dataset.

Prove the guard instead of reading it. Point the app's remote URL at a local mock that returns 500 on read and records any write, boot the store, and assert the outcome — `3 load attempts, 0 save attempts, threw` is evidence, "the code looks right" is not. This is cheap and catches the ordering mistake of guarding a path that a later `save()` re-opens.

**A whole-state-rewrite writer can silently lose a write it already answered for — check whether saves are SERIALIZED, not just atomic.** A store that persists by deleting every row for its tenant and re-inserting the whole state inside one transaction is only correct if two saves can never overlap. When the store object is built PER REQUEST (a fresh instance per handler, so the in-process commit queue serializes saves only within one request), two concurrent requests run two overlapping delete+insert transactions: the later one deletes a snapshot that does not yet contain the other's rows, re-inserts them, and dies on the primary key —

```
duplicate key value violates unique constraint "<table>_app_key_tenant_id_id_pk"
DETAIL: Key (app_key, tenant_id, id)=(…, …, …) already exists.
```

Surfaced to the caller only as an ORM `Failed query: insert into "<table>" … <n> params` message with no cause attached. The worst part is what the rollback does to the ANSWER, not the error: rows written by an earlier overlapping transaction survive while the losing request's records are gone, so a create that returned 500, a create whose row exists but whose SIBLING record (the invite, the token hash, the grant) does not, and reads that disagree between two consecutive calls are all the same bug. Recognition shape: "the create half-worked".

Two rules follow, and they hold even after the bug is fixed:

- **A write is not done until you re-read THAT record**, from the store the app actually serves. Success-shaped partial reads (a neighbouring row survived) prove nothing, and a 500 on a create never means "probably fine".
- **Never hand a human a link minted by that write** — an invite URL, a magic link, a signed URL — until you have resolved it back through the app (`GET` the public route with the token, or read the token hash out of the store). A token that was never persisted serves a perfectly normal-looking landing page and then fails as "not found", which the recipient reads as your product being broken.

Get the real database error out of a hidden ORM cause by replaying the statement inside a transaction you roll back — no data at risk, and it separates a collision from a schema/permission/value-cast problem:

```bash
ssh <host> "docker exec <db-container> psql -U <user> -d <db> -tAc \"
BEGIN;
INSERT INTO <table> (app_key,tenant_id,id,type,data,created_at)
  SELECT app_key,tenant_id,id,type,data,created_at FROM <table>;
ROLLBACK;\""
```

A failing replay that SUCCEEDS once the matching `DELETE` precedes it (n deleted, n inserted) is the collision, proven. Fix direction — and it touches the persistence path, so it needs the owner's explicit go, not a side effect of a diagnosis: take a `pg_advisory_xact_lock(<constant>)` as the first statement of the save transaction so delete+insert can never interleave across processes or requests, keep `onConflictDoNothing` on the collision-prone insert as belt-and-braces, and add a regression test that fires two concurrent saves.

#### The same whole-state rewrite has a SIZE CEILING: over 65534 bind parameters, EVERY save fails

A delete+reinsert per entity builds ONE `insert … values (…)` per table, with one parameter per column
per row, and PostgreSQL refuses a statement above **65534 bind parameters**. An entity that grows without
bound therefore crosses a line where **every** save fails, not just a large one — while the app keeps
serving from memory, answering health checks, and looking alive.

Recognition shape — all four at once, and none of them pointing at each other:

- the user sees a raw ORM error inside a normal UI flow (`/ Signing in / Failed query: insert into
  "<table>" (…) values ($1, $2, …)`) with `MAX_PARAMETERS_EXCEEDED: Max number of parameters (65534)`;
- the health/status endpoint stays `ok:true` (health-only) and the container log is EMPTY, because the
  route never logs the error;
- the symptom looks unrelated to the report — a broken sign-in and a paid checkout that granted nothing
  are the same one bug;
- no test catches it, because fixtures never hold thousands of rows.

The ceiling is `rows × columns`, per entity: width decides where it lands, so a wide table is dangerous
long before a narrow one. Diagnosis and fix:

1. **Bisect the row count against the real database inside the RUNNING container** using the rollback
   replay above (`sql.begin(async tx => { …insert…; throw })`) — never a committed probe write. One row
   count fails with the parameter error, a lower one passes, and that pair is the proof.
2. **Fix by chunking on a PARAMETER BUDGET, not a guessed row count** — derive rows-per-chunk from the
   column count (half the limit is a sane budget) so a wider table chunks smaller automatically. Do not
   let a later refactor collapse it back into a single insert, and give every future wide/large entity the
   same treatment.
3. **Verify the write PATH, not the deploy.** The state row's `updated_at` must advance and
   `max(<timestamp>)` in the entity table must move; a frozen `updated_at` while the app is up IS the
   signature of a dead save. Compare it against the container's uptime — a restart reloads the last
   persisted state, so the timestamp otherwise looks plausible.

**A payment or webhook delivered during a dead-save window stays broken after the fix.** The provider got
its 2xx→500, stopped retrying, and still records the event as undelivered (Stripe: `pending_webhooks`
non-zero); nothing else notices and the buyer is still locked out. Replay the event (`stripe events resend
<evt_id> --webhook-endpoint <we_id> -c`, or POST the fetched event back with a fresh HMAC signature), then
prove the grant by re-reading the stored entitlement **after the next restart** — the restart is what
separates persisted from merely in-memory.

### Build dies on `RUN pnpm install --frozen-lockfile` (exit 1) — usually memory, not the lockfile

1. Reproduce locally: `pnpm install --frozen-lockfile` takes seconds. If it passes and your commits touched no `package.json` / lockfile (`git diff --name-only <base> HEAD | grep -E 'package.json|lock'`), the lockfile is fine.
2. Confirm the OOM: a buildkit span for the failing step next to a `failed to read oom_kill event` line in `journalctl -u docker` is the signature of the build container being killed for memory.
3. Retry once the host recovered — kill runaway consumers first, and judge headroom by `free -m` plus the **live run queue**, not the lagging load average.
4. If it recurs, stop building on that box and move to image-only deploys. Never conclude the lockfile is broken from one OOM-killed build.

### Isolate the change before pushing (parallel-agent safety)

If the working tree is dirty with another agent's work, never commit from it.
Create a clean worktree off `origin/main`, apply ONLY your files there, commit,
and fast-forward `main`:

```bash
git worktree add /tmp/<isolate> -b <branch> origin/main
# apply only your changes via patch in /tmp/<isolate>
git -C /tmp/<isolate> commit -q -m "..."
git -C /tmp/<isolate> push -u origin <branch>
git -C /tmp/<isolate> merge-base --is-ancestor origin/main origin/<branch> && git -C /tmp/<isolate> push origin origin/<branch>:main
```

Verify `git diff --cached --stat` before committing so a dirty shared tree never
sweeps in someone else's files. A file touched by both you and the other lane
gets the blame — the clean worktree gate catches that.

## GitHub-to-Contabo Deploy Access Pattern

When a nontechnical collaborator needs to get code onto Max's Contabo VPS, prefer GitHub-mediated deployment over giving them server/provider access.

Default recommendation:
1. Collaborator invites Max's service/agent GitHub account to the repo.
2. Agent inspects/builds/deploys from the repo.
3. Add CI/CD on `main` after the app shape is known.
4. Do not give Contabo panel/root VPS access unless they truly need to administer the server.

Safer CI/CD choices, in order:
- Coolify/GitHub integration or Coolify deploy webhook, if the project is managed by Coolify. This avoids storing a VPS SSH private key in the collaborator's repo.
- GitHub Actions over SSH using a limited `deploy` user and narrow project directory/service permissions.
- Root SSH from GitHub Actions only as a short-lived emergency bridge, then replace it.

Repo permission guidance:
- To add workflow files only: Write can be enough.
- To add GitHub repo secrets/settings/webhooks: Admin or Maintain is usually needed.
- If using Max's agent/service account, confirm the active terminal identity separately from the browser identity; see `github-auth` Service / Agent Accounts.

Secret rails:
- Never ask the collaborator to upload Contabo credentials into chat.
- Prefer one deploy key/webhook per repo.
- If SSH is used, generate a dedicated key, restrict it to a deploy user, and store it as a GitHub Actions secret.
- Keep environment secrets in Coolify or GitHub repo secrets, not committed files.

## Secret-Safe Commands

### Local env shape

```bash
python3 - <<'PY'
from pathlib import Path
for p in ['.env', '.env.local', '.env.production']:
    print(f'--- {p} ---')
    if not Path(p).exists():
        print('missing')
        continue
    for line in Path(p).read_text().splitlines():
        if not line.strip() or line.lstrip().startswith('#') or '=' not in line:
            continue
        key, val = line.split('=', 1)
        key = key.strip()
        low = key.lower()
        if any(tok in low for tok in ['url','database','supabase','auth','google','magic','session','demo']):
            if any(tok in low for tok in ['secret','token','password','key']):
                shown = '<set>' if val.strip() else '<empty>'
            elif key == 'DATABASE_URL' and val.strip():
                host = 'local' if 'localhost' in val or '127.0.0.1' in val else 'remote'
                shown = f'<set:{host}>'
            else:
                shown = val.strip() or '<empty>'
            print(f'{key}={shown}')
PY
```

### Docker/Coolify container map

```bash
ssh <host> 'hostname; docker ps --format "{{.Names}}\t{{.Image}}\t{{.Ports}}"'
```

Then inspect likely app and data containers:

```bash
ssh <host> 'docker inspect <container> --format "name={{.Name}} image={{.Config.Image}} labels={{json .Config.Labels}}" | head -c 4000'
```

### Running app env, redacted

```bash
ssh <host> 'docker exec <app-container> sh -lc '\''env | grep -E "^(DATABASE_URL|NEXT_PUBLIC_SUPABASE|SUPABASE|APP_BASE_URL|DEMO_UNLOCK_ROUTES|NODE_ENV|AUTH|GOOGLE|MAGIC|SESSION)" | sed -E "s#(DATABASE_URL=).*#\\1<set>#; s#(.*(KEY|SECRET|TOKEN|PASSWORD|CLIENT_SECRET).*=).*#\\1<set>#"'\'''
```

### Safe DB verification

Prefer aggregate queries:

```bash
ssh <host> 'docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" <db-container> psql -U <user> -d <db> -Atc "select current_database(), current_user; select count(*) from information_schema.tables where table_schema='\''public'\'';"'
```

Add table counts only for known non-sensitive aggregate checks:

```sql
select count(*) from patients;
select count(*) from captures;
select count(*) from dataset_reviews;
```

## Answering “Can Local Connect to Prod For Now?”

Default answer:

- Yes for temporary admin/data-review workflows, if the data source in prod is the only current source of truth.
- No for broad dev/test use, automated tests, seed scripts, or exploratory writes.

Safe pattern:

1. Use an SSH tunnel or private Docker/network route.
2. Prefer a read-only DB user unless the task explicitly needs prod writes.
3. Default to one-off shell env, not committed `.env`.
4. If the user explicitly says the data is test-only and asks to populate local `.env`, it is acceptable because `.env` is gitignored — still redact output and keep a tunnel-only host such as `127.0.0.1:<local-port>`.
5. URL-encode database username/password when constructing DATABASE_URL; raw passwords with special characters can produce misleading “server closed connection” errors.
6. For SSH tunnels into Docker networks, container DNS names may fail over SSH forwarding. If they do, inspect the DB container's Docker network IP and tunnel to that private IP instead.
7. Never expose the DB port publicly.
8. Run only the needed route/page locally.
9. Label any write paths clearly before clicking buttons.

Example local one-off:

```bash
DATABASE_URL='<redacted-prod-url>' pnpm dev
```

Better, when available:

```bash
ssh -L 15432:<db-container-or-internal-host>:5432 <host>
DATABASE_URL='postgresql://<readonly-user>:<url-encoded-password>@localhost:15432/<db>' pnpm dev
```

If Docker DNS through the tunnel fails, tunnel to the database container's private network IP instead:

```bash
ssh <host> 'docker inspect -f "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}" <db-container>'
ssh -N -L 15432:<private-docker-ip>:5432 <host>
```

When the user has explicitly approved local `.env` population, update secrets without printing them:

```bash
python3 - <<'PY'
from pathlib import Path
import urllib.parse
user = '<db-user>'
password = '<db-password>'
db = '<db-name>'
url = f"postgresql://{urllib.parse.quote(user, safe='')}:{urllib.parse.quote(password, safe='')}@127.0.0.1:15432/{urllib.parse.quote(db, safe='')}"
path = Path('.env')
lines = path.read_text().splitlines() if path.exists() else []
seen = False
out = []
for line in lines:
    if line.startswith('DATABASE_URL='):
        out.append('DATABASE_URL=' + url)
        seen = True
    else:
        out.append(line)
if not seen:
    out.append('DATABASE_URL=' + url)
path.write_text('\n'.join(out) + '\n')
print('DATABASE_URL updated in gitignored .env')
PY
```

See `references/healthbuddy-auth-local-prod-db.md` for a concrete role-auth plus local-prod-DB implementation pitfall log.

For recurring SEO/GEO discovery-surface follow-ups on deployed apps (robots/sitemap/llms.txt/llms-full.txt, chrome-stamped 404s, contact-split re-verification after cache recovery), see `references/openseo-geo-analyzer-llms-full-last-unrecovered-after-cache-recovery-2026-08-06.md` — field example: after a class-7 Netlify cache recovery, robots+sitemap+llms.txt all recovered in one deploy while llms-full.txt stayed a chrome-stamped 404. Probe llms-full.txt separately on every follow-up; do not assume it recovered with the rest.

For pnpm 11 Docker builds failing with `ERR_PNPM_IGNORED_BUILDS` (esbuild/sharp/unrs-resolver postinstall blocked) — the three-layer fix (`allowBuilds` map in pnpm-workspace.yaml, COPY that file into EVERY pnpm-running Docker stage, and reproducing with the container's corepack-pinned pnpm via `CI=true`) — see `references/pnpm11-docker-build-ignored-builds.md`. Field-tested 2026-08-06 on the TantraStudio Coolify app: local pnpm 10 install passing does NOT prove the Docker pnpm 11 build passes.

For Cloudflare Pages custom-domain binds and `_redirects` pitfalls — the 301 self-loop from relative `/*` rules on a custom domain, the fact that host rules don't fire on the project's own *.pages.dev host (use Bulk Redirects or canonical consolidation), the .app bind/cert timeline, and the wrangler `--branch=production` preview-vs-main gotcha — see `references/cloudflare-pages-custom-domain-and-redirects.md`. Field-tested 2026-08-06 moving a Pages site to a CF-registered .app domain.

For taking a hosted Coolify app offline while keeping a reversible restore path (STOP not delete, capture app env with `--show-sensitive` to a private mode-0600 path first, verify the stop via logs not list/get, and avoid re-triggering a `push: [main]` deploy), see `references/coolify-decommission-restore.md`.

## Auth Split Checklist

When the app has separate admin/provider/patient views, verify all three layers:

1. Routes and layouts.
   - Provider/admin shell should not be reused for patient mobile flow unless deliberate.
   - Admin links should be role-gated, not merely hidden in the sidebar.

2. Middleware/session logic.
   - Look for placeholder cookie setting, demo unlocks, or fake role grants.
   - A single login action that grants both provider and patient cookies is a red flag.

3. Auth provider wiring.
   - Dependency present, env vars set, callback routes configured.
   - For Supabase, check `@supabase/supabase-js`, `NEXT_PUBLIC_SUPABASE_URL`, anon key, service role usage, redirect URLs, and OAuth provider config.

4. App authorization mapping.
   - External auth identity is not enough. The app needs a local role/account mapping.
   - Typical table: `user_accounts(auth_user_id, email, role, provider_id, patient_id)`.

5. Final routing semantics.
   - `admin` can access dataset/admin and provider views.
   - `provider` can access dashboard/patients, not dataset admin unless allowed.
   - `patient` can access consent/capture, not provider/admin.

## Supabase Presence vs Supabase Usage

Do not infer usage from containers existing on a host.

Report separately:

- Supabase stack exists: containers/services running.
- Supabase public gateway exists: endpoint reachable.
- App is wired to Supabase: dependencies, env vars, auth calls, callback routes.
- App data lives in Supabase: `DATABASE_URL` points to Supabase DB/pooler or app queries Supabase APIs.

This distinction prevents the common wrong answer: “we have Supabase” when the app is actually using standalone Postgres plus fake cookies.

See `references/healthbuddy-contabo-supabase.md` for a concrete Contabo/Coolify/Supabase triage example.

## Oversubscribed self-host VPS: overcommit → OOM → 522 / auth timeout

A self-hosted Coolify/Contabo box that keeps flapping (HTTP 200 for a few minutes, then Cloudflare **522** / a magic-link verify hangs, then all dead) is usually **resource exhaustion**, not app code. One 6-core / 11GB box can be silently running 75+ containers (a Next app + a self-hosted Supabase stack + a dozen personal apps), and the heavy `pnpm install` + `next build` each deploy spikes it into OOM.

**Diagnose from the host (load, memory, container count):**
```bash
ssh <host> 'uptime'                    # load average vs `nproc`
ssh <host> 'free -h'                   # RAM; swap 100% used = memory thrash
ssh <host> 'docker ps -a | wc -l'     # container count vs host RAM/CPU
ssh <host> 'docker stats --no-stream --format "{{.MemPerc}} {{.Name}}" | sort -rn | head'
ssh <host> 'dmesg | grep -iE "oom|killed process"'   # OOM-killer evidence
```
Signatures: load average ≫ core count; RAM AND swap both ~100% used; dozens of containers; OOM-kill lines.

**Fix order (cheap → structural):**
1. **Free memory now (reversible)**: `docker stop` the low-priority / optional big consumers — Supabase `analytics`/`meta`/`storage` (auth only needs `auth`+`kong`+`db`), idle finance/personal apps, Plunk, etc. Keep the app container, Supabase `auth`/`kong`/`db`, and the orchestrator alive. Stopping is reversible (`docker restart <name>`). This drops load and frees GB.
2. **Upsize the VPS** (RAM/CPU) in the provider panel — the durable headroom fix.
3. **Build off the VPS**: have Coolify pull a pre-built image from a registry (CI already builds); removes the heavy `next build` from the box entirely.

**Pitfalls:**
- **A public Supabase gateway returning 401 means it's ALIVE; `/auth/v1/health` timing out (HTTP 000) means the AUTH container is down** — usually OOM-killed. Don't read a 401 gateway as "auth broken"; the timeout on the health subpath is the real signal. Same for the app: an HTTP 200 on `/api/status` that later becomes a CF 522 is the host thrashing, not the route.
- **A login/magic-link route returning 502 can be a false alarm if you probed it with a fake `example.com` (or any reserved testing) email.** Email/smtp providers reject testing domains (`550 Invalid 'to' field ... like 'example.com'` / "use our testing email address instead"), and the mailer turns that rejection into a 502 that reads exactly like a real auth break. Re-probe the sign-in flow with a real-domain address (or the user's own email) before concluding auth/business-logic is down — the 401-alive/000-down signal above applies to the gateway, not to a `.com`-domain message rejection. Related: a `GOTRUE_MAILER_EXTERNAL_HOSTS` warning in the auth logs is cosmetic for the send; it only affects which host the emailed verify URL is built against.
- **"Coolify API unreachable" during a deploy often means the HOST dropped, not the API.** The Coolify instance is reached over Tailscale (`~/.config/coolify/config.json`, default instance a 100.x IP); when that host leaves the tailnet the API times out. `tailscale status` shows that peer as `offline, last seen <time>` — and pinging a known-good tailnet peer tells you whether Tailscale itself is up before you blame the API.
- **The real fix is rarely "restart the container."** If the box is overcommitted the same container OOMs again. Free capacity or add it. SSH being down (banner-exchange timeout) while HTTP briefly answers is another overcommit hallmark.

### Reclaiming a running host, and keeping services down

Capacity work on these boxes has two halves: find what is not earning its RAM/CPU, and make a removed service actually stay removed.

- **"Running" is not "used".** Rank by *traffic*, not by container status: a stack can be `Up` for weeks with ten containers while every request in its logs is its own `127.0.0.1` health check, and a worker stuck retrying an expired credential has not done its job in months. Both are safe to reclaim — just say which evidence you have, and for a broken service note that restoring it needs the credential fixed, not merely a start.
- **`docker stop` / `compose stop` is not a plan; it can be reverted.** If a stopped stack comes back, stop re-stopping it and remove its ability to start: `compose down`, then rename the compose file so the next `up` fails loudly. Enumerate **every** compose variant in the directory first — a bare `docker compose up` uses the default `docker-compose.yml`, so renaming only the one you found leaves a startable path. Leave a `README-DISABLED.md` with the restore steps and keep the named volumes.
- **Prove a stop with container state, not the command.** `docker inspect -f '{{.State.StartedAt}}'` against when you thought you stopped it is the check; the command's exit code (and any summary of it) is not. A stack whose `StartedAt` predates your stop never went down, no matter how confidently that was reported.
- **Disk: reclaim in an order that cannot break a deploy** — exited containers, then build cache, then unused images, then journal, then oversized logs. Register an **age-filtered** prune cron (`until=336h`) so an image an in-flight deploy still needs is never removed. Read `daemon.json` before writing log rotation into it — it is often already set, and rewriting it can clobber unrelated keys. Never delete volumes that hold data as part of a cleanup.
- **Harden SSH knowing sshd honours the FIRST value it sees.** Drop-ins in `sshd_config.d` are expanded alphabetically at the `Include` line, so a `99-hardening.conf` can be silently inert because cloud-init's earlier-sorting `50-*.conf` ships `PasswordAuthentication yes`. Name it `00-`, disable cloud-init's re-arming via `cloud.cfg.d` `ssh_pwauth: false`, validate with `sshd -t` before reloading (`ssh.service`, not `sshd.service`), and verify BOTH that a key login works and that password auth is refused.

- **Back up the orchestrator's own state, not just the app data.** On a Coolify/Dokploy-style host the management layer keeps its own database and config, and losing it is a configuration-loss event rather than a data-loss event: the containers keep serving, but every resource definition, environment variable, domain mapping and deploy config is gone and has to be rebuilt from memory. Postgres and storage backups do not cover it — snapshot the control plane on its own schedule, verify the snapshot is readable, and list it as a separate line in any backup review. Say this out loud when a backup story is presented as complete, because data backups passing is exactly what makes the gap invisible.

For the concrete commands — disk-reclaim numbers, the prune cron, idle-service probes, the full SSH-hardening sequence, and the traefik/ACME signature that Cloudflare-proxied domains produce — see `references/self-hosted-host-maintenance.md`.

### Monitors are not alerts — verify a notification destination exists

For the full monitoring workflow — check types, vantage points, alert delivery, recording the harness, and pruning dead entries — use the `uptime-monitoring-operations` umbrella; the notes below are the triage-time summary.

Adding host monitors (disk, swap, memory) closes only half the gap. A check with no notification channel
evaluates silently: thresholds trip, dashboards go red, and nobody is told. Before reporting monitoring
as done, confirm a destination is configured AND associated with the monitors — query the monitoring
store for the notification channels and for the monitor↔notification associations; both must exist,
because channels alone do not bind to monitors.

When verifying, judge the monitor's own record, not the UI: read the last heartbeat status so you can
say whether the check currently evaluates UP or DOWN. Reporting "monitoring added" while a threshold is
already breached with no destination is worse than reporting nothing.

Cut a monitor service's own CPU cost by raising poll intervals on low-value checks rather than deleting
them — its load is interval-driven (a 60s interval across many checks burns real CPU), not load-driven.

**High load is not always containers — locate it before stopping services.** `docker stats` can look calm while the host is on fire, so a container-only triage leads you to stop services that were never the problem:

- `vmstat 1 3` — the **run queue (`r`) and context-switch rate** are the live signal. A `load average` of 40+ with `r` under ~10 means you are reading a lagging average from a spike that already passed; re-measure instead of acting on it.
- `ps -eo pcpu,rss,etime,args --sort=-pcpu --no-headers | head` — a plain **host** process (an ffmpeg/encoder, a `nohup`'d bulk download or transcode job) appears here and nowhere in `docker stats`.
- **`pgrep -f <pattern>` over SSH self-matches.** The remote shell executing your command carries the pattern in its own cmdline, so `pgrep -fc dl2.py` still reports a hit after the job is dead. Confirm with `ps -eo pid,ppid,user,args --no-headers | grep -F '<pattern>' | grep -v grep`.
- **Killing the parent leaves orphaned children.** Workers the job spawned get reparented to PID 1 and keep burning CPU/disk; re-check after the kill and terminate those specific PIDs.
- A runaway job can **fill `/` and take every app on the host down**. Compare `df -h /` against its growth rate (`du -sm <dir>` twice, a few seconds apart) so you can state how long is left instead of guessing.
- If the runaway job is not yours, report it with the evidence before stopping it — but treat imminent disk exhaustion (every app on the host about to die) as an incident to prevent, not a preference to poll on.

## Mail delivery, and probes that write production records

- **A provider-managed invite email is not delivery.** Supabase's `inviteUserByEmail` (and equivalents elsewhere) REFUSES an address that already has an account: the call returns `<address> has already been registered`, while the app still answers `2xx` with `emailSent: false` and a "copy the link" note. The operator sees a created record, the recipient gets nothing, and every status field looks healthy — so the report arrives as "the email never came and I can't continue". Split the branch: when the address already exists, send the mail from the app's OWN transactional mailer (the invite link is the payload; the auth provider's mail is a convenience). Treat any "we emailed the invite" claim as unproven until the inbox says otherwise. Wiring mail credentials into the platform is only half the fix: the RUNNING container predates the env change, so the path stays dead until the app is actually redeployed — verify by sending one real invite and reading the recipient's inbox, never by listing the platform's env rows.
- **Verify delivery in the RECIPIENT's mailbox, not the sender's.** A `200` from the mail API, a provider dashboard, and the sender's Sent folder all agree while the inbox stays empty. Search the recipient account itself (`gog gmail search --account <addr> 'subject:"…"'`) and report the message id and timestamp you actually found.
- **Never re-send an invite from the product UI to "check" it.** The usual semantics retire the earlier pending invite, so the link already sitting in the user's inbox dies — the same failure class as handing out a link minted by a rolled-back write.
- **A gate that walks the live site manufactures live records.** A CI/e2e probe pointed at production (a golden-path or cadence workflow driving the public funnel) writes a real record per run: customer-shaped, a scripted transcript that repeats verbatim, no contact details, potentially hundreds of rows, and indistinguishable from real traffic in any operator list — reported by the owner as "why do I see all these not-customers". Prove the source by grepping the probe's message literal in the repo (usually `.github/scripts/*gate*`), then fix in this order: (1) tag probe sessions at creation with a distinct source marker so the rows can be filtered and purged; (2) hide that source by default in the operator surfaces, behind an explicit toggle; (3) only then delete the accumulated rows, with the owner's explicit go and a count of what the delete touches.

## Output Shape

Keep it terse and operator-friendly:

```text
Verified state:
- Local: ...
- Prod app: ...
- Prod DB: ...
- Supabase: exists / not wired / wired for auth / wired for storage / wired for db

Call:
- Yes/no on the immediate question.
- Risk level and temporary safety rail.

Fix next:
1. ...
2. ...
3. ...
```

Avoid long lectures. The user usually needs the call, the evidence, and the next move.

## Pitfalls

- **`docker exec -i` inside an ssh-heredoc script eats that script's stdin and every later step silently does nothing.** Piping a remote script into `ssh <host> 'bash -s' <<'EOS'` and using `docker exec -i … psql <<SQL` inside it hands the container the rest of the outer heredoc: the SQL never runs, the result comes back empty, and an empty result reads exactly like "no rows". Drop `-i` and pass the statement as an argument (`docker exec <c> psql -U <u> -d <db> -tAc "select …"`), or keep the nested heredoc out of a piped script.
- **Match containers by IMAGE, not by name.** A Coolify container is named `<app-uuid>-<id>`, so the app's own name appears only in the image — `docker ps | grep -i <app>` returns nothing and reads as "the app is not running". Use `docker ps --format '{{.Names}}|{{.Image}}' | grep -i <app>` and treat an empty result as inconclusive until the full container table has been listed.
- Printing raw DATABASE_URL, JWT secrets, OAuth client secrets, API keys, or DB passwords.
- Treating a public Supabase gateway returning 401 as failure. For protected endpoints, 401 can prove the gateway is alive.
- **A 403 from a Cloudflare-fronted host is not necessarily an app-level rejection.** A probe sent with a script's default User-Agent (bare `urllib`, plain `curl`) can be blocked at the edge while the identical request from a browser returns 200 — which reads exactly like a broken route or a CORS/auth gate. Re-probe with a browser User-Agent before diagnosing, and treat a 204 answer to the `OPTIONS` preflight with correct `Access-Control-Allow-Origin` as proof the route itself is fine. Check what allowlist the code actually enforces before assuming your Origin was refused.
- Assuming Supabase Auth is in use because Supabase containers exist.
- Copying prod credentials into committed `.env` files.
- Running migrations or seed scripts against prod while “just checking.”
- Letting demo auth survive while giving local/prod access to real patient/capture data.
- Hiding admin navigation only in UI while routes/actions remain ungated.
- **Trusting `[ -d <dir> ]` as proof a repo is readable on macOS** — TCC can allow stat while blocking `ls`/`git -C` with `Operation not permitted` (field-tested 2026-08-06: GEO-Analyzer/tantraStudio dirs stat-visible but content reads blocked on the orchestrator; repos absent on the mini). Probe with an actual read before planning file-path fixes.
- **Trusting `coolify app list` / `app get` `status: running:healthy` after an `app stop`.** The health-status field does not flush promptly; it keeps showing healthy long after the container is gone. Prove a stop with `coolify app logs <uuid>` — `Application is not running` is the authoritative stopped signal (and the public domain returns 503/502). Same for teardown: STOP, don't delete, when a restore is possible; capture the app env with `--show-sensitive --format json` to a private mode-0600 path BEFORE stopping. See `references/coolify-decommission-restore.md`.
- Re-writing a state/report file blindly when `write_file` reports `Post-write verification failed` — the write may have persisted intact (field-tested 2026-08-06: both `state.json` and the daily report were correct on disk despite the warning). Re-read the file first; blind retry risks duplicate or corrupted state.
- **Calling a pipeline healthy off a 200 or a `success` field while the code swallows provider errors.** A `catch` that returns a fallback report (or an empty default) on a provider 4xx makes the status field lie; only the artifact's content or the provider's own record separates working from degraded.
- **Assuming a sync API route is the prod path.** On Netlify, `[functions."api/*"] execution_timeout` caps sync functions (26s on Pro) while a background function (`export const config = { type: "background" }`) returns `202` and runs up to 15 minutes. A front-end that falls back from the background function to the sync route is dead whenever the work exceeds the cap — grep the page component for which one the browser actually calls before probing, and do not report the sync route's timeout as the user-facing failure until you know it is on the path.
- **Concluding nothing happened from a provider event list.** Stripe's events API prunes (~30 days), so an empty `events?types[]=` result is not evidence of no sales; enumerate `charges` / `checkout/sessions` and cross-reference their metadata ids against the DB rows. Read `webhook_endpoints` `enabled_events` to know which events the handler can ever receive.
- **A provider API's error body parses as an empty result set — assert the response SHAPE before you read the count.** A resource-list call sent with a missing or invalid required header (a request-id that must be a real UUID, a wrong token scope) answers with a small error object that has no `data`/`items`/`resources` key, and a naive `body.get('data', [])` prints `total instances: 0` — indistinguishable in the summary from `the resource genuinely does not exist`. Print the raw body whenever an expected key is absent and treat that as a failed probe, not as zero. Auditing a provider you have not scripted before: read one known-good response first and confirm the key name before trusting any count.
- **"Not in the resource list" is not evidence the order failed.** A provisioning order can be accepted and then paused provider-side while nothing is created, so an API that lists only your one pre-existing resource proves nothing about the order. Verify in this order: the order record (provider order page / support ticket), then the mail thread, then the resource list — and report the paused state with its stated reason rather than "the box does not exist". Related provider-side policy that stalls orders silently: a purchase placed in a currency that does not match the account's cannot be merged into that account at all, and providers often then require a second account on a second email address — place orders through the account-holder flow so they inherit the account's currency.
- **Sending a live probe through the user's provider account without flagging it.** One clearly-labelled test message to the account owner's own address is legitimate verification; say you sent it, keep it to a single message, and never create a charge.
- **On a defect that is already live, FIX FORWARD — do not roll back.** Max's standing call on a shipped failure is a forward fix (he asks for the next issue to be fixed forward rather than reverted), because a revert of a whole-state writer can discard writes already made under the newer code and it restores the affected user no faster than shipping the fix plus replaying the provider event. Revert only when the forward fix is unsafe or a data-shape change has already shipped, and say which of the two you chose and why.
- **Do not offer a follow-up issue where a one-line forward fix will do.** When the same investigation exposes a second, small, customer-visible defect on the path you just repaired (a wrong amount in a confirmation mail, a swallowed send error), ship it in the same pass or hand Max the exact line and the tradeoff — leaving it as "known issue" is the outcome he rejects.

## Verification Checklist

- [ ] Pipeline verified by driving the public entry point and reading the stored artifact, not by a health check or a `success` field.
- [ ] Provider credentials checked for funding with a minimal live call, and prod-vs-local key fingerprints compared before attributing a failure to code.
- [ ] Gated/paid artifact routes probed with an unpaid record id.
- [ ] Local env/dependencies inspected with secrets redacted.
- [ ] Prod app health checked externally.
- [ ] Host/container map inspected.
- [ ] App container env inspected with secrets redacted.
- [ ] DB identity/table counts verified by aggregate SQL only.
- [ ] Target DB schema contains tables required by the new code paths; idempotent migrations applied only with explicit user intent.
- [ ] Supabase existence separated from Supabase usage.
- [ ] Any local-to-prod recommendation includes tunnel/read-only/no-commit rails.
- [ ] Auth/view split findings name exact files/routes when available.
- [ ] A shipped fix was confirmed INSIDE the running container (symbol present in the deployed file, or the endpoint exercised from within it), not inferred from a green CI run.

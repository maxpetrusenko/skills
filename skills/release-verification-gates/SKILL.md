---
name: release-verification-gates
description: "Use when proving a release is really live before shipping."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [devops, deploy, release, verification, git, staging, preview]
    related_skills: [website-build-and-edit, public-web-property-ops, parallel-lane-tracking, seo-geo-discovery-audit]
---

# Release verification gates

## Trigger

Use when the user asks whether something is shipped, deployed, live, or complete; when you are about
to push a release to a production branch; or when a release must be made verifiable without touching
production. Also use when a repo carries several lanes at once and you are about to commit.

## Always-on rules

1. **Never answer "is it live / deployed / shipped" from branch state, memory, or a green tool call.**
   Read the live surface AND the release output, then quote both numbers. "Complete and verified" and
   "live" are different claims and must never be blurred into one sentence.
2. **An ambiguous question is not a deploy instruction.** "Is it deployed?" / "if so continue" is a
   request for status, not authorisation for a production write. Ship the release to a preview,
   quote the preview URL, and hand back the merge as one gate.
3. **Verify on the surface that will actually be live.** A local export, dev server, or preview URL
   is evidence about the artifact, not about the custom domain. Only a fetch of the production
   hostname proves production.
4. **Every claim carries its command.** If you cannot name the command whose output proves it, the
   claim is a guess — say so instead.
5. **Name the residuals.** Things outside the repo (store-listing contact details, DNS, third-party
   profiles, cached snippets, old crawls) cannot be fixed by a commit. List them instead of implying
   the whole surface is clean.
6. **Match the proof's SCOPE to the units the release serves, and read a rollback as the gate working.**
   A release that serves several hosts, brands or tenants is not verified by probing one of them —
   enumerate the serving units (every custom domain, every brand route, every tenant id the build
   serves) and assert the changed property on EACH. A canary scoped to the one good unit is precisely
   how a cross-unit defect ships while the pipeline reports green. When a fix lands and the post-deploy
   check still fails and rolls the deploy back, the first fix was INCOMPLETE, not the check wrong:
   budget more than one cycle for a defect class that spans units, re-read the rollback's own finding
   to locate the remaining instance, fix that, and redeploy. Never widen the canary's tolerance, skip
   the step, or disable the rollback to get a release through — and never report the subsequent green
   run without naming which units it actually covered.

## Procedure: make a release verifiable, then ship it once

### 1. Establish the two states

```bash
# is the branch even pushed, and how far ahead of production is it?
git ls-remote origin refs/heads/<branch>
git rev-list --left-right --count origin/main...<branch>
# what does production serve TODAY, for the exact thing you changed?
curl -s https://<custom-domain>/sitemap.xml | grep -c '<loc>'
```

Quote the delta. "127 URLs in the export, 12 on the live domain" ends the argument.

### 2. Publish the branch, not production

Push the feature branch. On a git-linked host (Netlify, Vercel) a plain branch push usually builds
nothing: **the preview deploys per pull request**, so open the PR
(`gh pr create --base main --head <branch> --title … --body …`) and watch for `deploy-preview-N`.

### 3. Verify the preview with production-grade assertions

Poll the preview URL itself for the changed marker — do not parse host CLI JSON (it emits embedded
newlines that break a plain `json.loads`, and the run state was never the question):

```bash
P=https://deploy-preview-N--<site>.netlify.app
for i in $(seq 14); do
  curl -s -m 20 "$P/" | grep -c '<old-string>'   # wait for this to hit 0
  sleep 20
done
```

Then run the real battery on the preview: route status codes, output counts, structured-data
presence, and a public write endpoint probed with an **invalid** payload (a 400 plus a JSON error
body proves the functions layer is live without sending mail or writing rows). See
`references/deploy-proof-probes.md`.

### 4. Present one gate

The merge is the only production step. State it as one decision with the preview URL attached, then
stop — do not push production to keep momentum.

### 5. After the merge, re-probe the custom domain

Same probe, production hostname, and report the marker and the timestamp. A deploy record is not
proof.

## Staging hygiene when lanes are dirty

- **Stage named paths; never `git add -A <dir>`.** With lanes mid-flight a directory-wide add takes
  their uncommitted edits with it — a two-line fix can go in carrying another lane's 202-line
  refactor — and sweeps build artifacts (`test-results/.last-run.json`) too. Read
  `git diff --cached --stat` and confirm every staged path is one you touched before committing.
- **A root `.gitignore` entry does not cover nested app dirs.** `/test-results/` leaves
  `<app>/test-results/` tracked; add the nested path when an artifact keeps reappearing.
- **An untracked guard test protects nothing.** A regression guard for the bug under repair that
  sits untracked passes locally and ships zero protection. Commit the guard with the fix.
- **Rebuild the shipped artefact from the fixed commit.** A zip/bundle built before the fix, or a
  fix that exists only in the working tree, means users still get the bug — check the published
  artefact's version, not the source. A fix that is committed, CI-green and sitting in an UNMERGED pull
  request is the same class: production still serves the pre-fix bytes, so an afternoon can pass with
  the tree correct and the site wrong while every ticket reads green. The fix's status is "merged, and
  the deploy carrying it is run <sha>" or "unmerged, nothing published" — read the merge state and the
  newest `main` SHA's release run, never the PR's green tick.
- **Run the suite from the repo root** (where the runner config lives); from an app subdirectory the
  runner reports "no tests found". The type-checker is the mirror image: `npx tsc --noEmit` belongs
  INSIDE the app directory that owns the tsconfig and the installed typescript — run one level up it
  checks nothing and prints a silent clean, which is how an unchecked file passes review. And when an
  otherwise-green suite suddenly reports a handful of e2e failures, check the local server is
  listening (curl the port for 200) before touching an assertion — the harness looks like the product.

## Read-only proof of live data

Answer "do we have N of X" with an aggregate probe, never from memory.

```bash
# hosted env holds the credential when local .env files (gitignored) do not
U=$(netlify env:get SUPABASE_URL --context production | tr -d '\n' | tail -c 200)
K=$(netlify env:get SUPABASE_SERVICE_KEY --context production | tr -d '\n' | tail -c 400)
echo "url_len=${#U} key_len=${#K} prefix=$(printf '%s' "$K" | cut -c1-3)"   # shape only, never values
curl -s -D - -o /dev/null "$U/rest/v1/<table>?select=id&limit=1" \
  -H "apikey: $K" -H "Authorization: Bearer $K" -H 'Prefer: count=exact' | grep -i content-range
```

- **Verify WHICH variable name holds the real credential.** One project kept the working key under
  `SUPABASE_SERVICE_KEY` while `SUPABASE_SERVICE_ROLE_KEY` returned a not-found string; a 401
  `Invalid API key` is the signal to compare length and prefix per candidate name, never to print
  the value. `netlify env:list --json` is not reliably JSON — use `env:get <NAME>` per known key.
- **Quote the schema without selecting rows.** `curl -s "$U/rest/v1/"` returns the OpenAPI
  definition, i.e. table column names, with no personal data in the transcript.
- Secret values are handled as lengths and prefixes only; never echo a key, token, or connection
  string into a report.

## Proving the RUNNING build is your commit

A deploy record, a green pipeline and a `/api/status` 200 all describe the artifact, not the container serving
traffic right now. The cheapest proof is an artifact the new commit ALONE carries — a newly added asset path,
a route that did not exist before:

```bash
curl -s -o /dev/null -w '%{http_code} %{content_type}\n' https://<host>/<path-only-in-this-commit>
```

`200 image/webp` (or the new route's body) is proof the running build is that commit, because the path does not
exist in any earlier one. Pick it from `git show --stat <sha>` so it is genuinely new, and quote the status and
the content-type. A stale asset serving 404 while the old one still 200s is the same measurement read the other
way: it is how you know a deploy has NOT landed yet.

- **Upgrade that proof to BYTE-IDENTITY whenever the artifact is a file you committed.** Hash both sides
  (`shasum -a 256 <path>` against `curl -sS <url> | shasum -a 256`) and quote the match. A 200 can come
  from a stale object, a cache or a fallback, so it proves the path exists and not much else; a hash match
  proves the deployed build serves exactly the committed bytes. Expect identical hashes across files that
  legitimately share one source — a set inherited per programme/group is one image served under many names,
  so same-hash siblings are the design, not a caching fault, and reporting them as duplication is a false
  finding.
- **The live release sha will usually NOT equal your merge sha.** Once you merge, main moves on; read
  `release.sha` to learn what is deployed and use the artifact proof to learn whether YOUR change is in it.
  A sha mismatch is not a failed deploy, and it is not a reason to re-run anything.
- **Never force-dispatch a gate onto a commit that deploys nothing — its sha assertion is unsatisfiable and the red is YOURS.** A push-triggered workflow carrying a `paths:` filter does not run for a commit that touches no matching path, and no build or deploy job is created for it either, so the deployed sha legitimately stays on the last deployable commit. Dispatch that gate by hand (`gh workflow run`) on such a commit and you get a confident red reading "the deploy did not roll" for a commit that was never deployable in the first place. Count the commit's own runs first (`gh run list --limit 60 --json name,headSha,conclusion`, filtered on its short sha, then check whether ANY of them is the build/deploy): no build/deploy run in that list means the gate is invalid on this commit, not that production is stale. Contrast it against a commit that DOES touch a deploy path before reporting anything, and when you have already relayed the red, retract it yourself and name the path filter as the cause.
- **Let the PROBE decide liveness; never gate the verdict on matching a RUN by sha.** A watcher that
  waited for a run in main's list filtered by the merge sha printed "no runs yet" for 45 minutes while
  production had already updated — the run list was simply the wrong instrument, and it made a finished
  deploy look stalled. Structure the chain as gate -> merge -> wait -> probe, and let the artifact fetch be
  the verdict; the run list is a progress hint at most. Exclude the deliberately non-gating report-only
  jobs from a green-merge decision too, or the watcher waits on suites that are tolerated-red by design.
- **Re-check a live-state claim before you repeat it, including one a subagent made twenty minutes ago.**
  A delegated report asserted main was red and production frozen on an old sha; a single re-probe returned a
  NEWER sha and the supposedly failing test passed on the spot. Live state has a short half-life: one curl
  ends the argument, and relaying the stale version misleads the user about their own production.

- **Grep the CONTAINER's built output for the new copy — a page's HTML lists only its PRELOADED chunks.**
  A dynamically imported client component (a list, a settings panel) is fetched after hydration, so
  `curl <page> | grep '<new copy>'` prints 0 on a build that genuinely contains it and reads as
  "not deployed" when the opposite is true. Ask the artifact:
  `ssh <host> "docker exec <container> grep -ro '<new copy>' /app/.next | head -5"` — hits inside
  `.next/static/chunks` prove the deployed build carries your commit. Quote the hit count, and keep the
  page probe as the separate rendering claim it is. Promote that grep to the SERVED bytes once you have
  the chunk name: map the container path to its public URL (`/app/.next/static/chunks/X.js` ->
  `https://<host>/_next/static/chunks/X.js`) and curl it, because the file the browser actually
  downloads is the strongest evidence available. Grep it BOTH ways — presence of the new value is not
  absence of the old, so assert the superseded value's count is 0 in the same file: a build can ship a
  rule and its replacement together, and only one wins at render time.
- **With no ssh, the chunk URLs in the page's own HTML give the same measurement — and a changed chunk
  FILENAME is the deploy fingerprint.** Fetch the served page, harvest every `src="/_next/static/…js"`
  it already lists, download them all with `curl`, and grep the set for the new copy: the page HTML is a
  chunk index even when it is not the render, so this needs no container access. Because the bundler
  content-hashes those names, an unchanged filename AND sha256 minutes after the build went green means
  the deploy has NOT reached the served build yet (re-probe; do not report a failure), while a new name
  with a byte-count delta is proof it has (measured: same file and hash ~4 min after `build` succeeded,
  then a new name and +227 bytes). The strongest form is a TOKEN CENSUS inside the chunk that carries
  the component, since minification keeps rare identifiers and drops comments: count a symbol the change
  alone introduces, BEFORE from the archived pre-deploy chunk and AFTER from the served one
  (`grep -o requestAnimationFrame <chunk> | wc -l` → 0 then 2, alongside `getBoundingClientRect` 3→4).
  That proves the CODE shipped, not just the copy — a copy grep cannot tell a new renderer from an old
  one that happens to contain the same string. Expect the copy and the component to live in DIFFERENT
  chunks, so run the copy grep across the whole harvested set rather than the one chunk you fingered.
- **Prefer a release-revision surface to any inference when the app exposes one.**
  `curl -s https://<host>/api/status` returning `release.sha`/`release.image` equal to
  `git rev-parse origin/main` settles "what is deployed vs what is in main" in one call, and the
  container's own image tag corroborates it (`docker ps --format '{{.Names}}|{{.Image}}|{{.Status}}'`).
  A green pipeline, a pushed image tag and the serving container are three different facts: with the
  deploy job behind a `needs:` chain the image can be built and pushed while nothing shipped, so "the
  build succeeded" and "nothing deployed" are both true at once.

- **A correct image tag still does not prove a RUNTIME FLAG is on.** The container is the only
  authority on its own env: `docker inspect <c> --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -E '^<FLAG>=|^<OTHER_FLAG>='`.
  A flag written to the platform's config after the container was swapped is absent from the process
  actually serving traffic, so the feature is off while every dashboard says it is set. When the env
  write and the deploy are separate API calls, order them (env first, deploy second) and read the
  container back; if the flag is missing, redeploy rather than re-saving it.
- **A build killed inside a third-party asset fetch is transient — rerun the job before touching
  code.** The signature is a stack frame inside `node_modules` (e.g. `@next/font/dist/google/loader.js`
  throwing `Cannot read properties of null`) with no file of yours in the trace, and it does not
  reproduce on the next attempt: `gh run rerun <id> --failed`. Chase it in code only if it fails twice
  at the same frame, or you spend a session "fixing" an upstream outage.
- **When the page itself is unreachable, say so — do not let artifacts stand in silently for a page check.**
  A WAF can return an empty body to your IP (Cloudflare does, on the app's own HTML) while static assets still
  fetch fine. The honest report is three separate clauses: the artifact proof, the local render proof, and the
  explicit statement that the page-level check from this machine did not happen. Implying the whole surface was
  verified when only its assets were is exactly the failure this rule prevents.

- **Prove the deploy TRIGGER can carry code before telling anyone a fix is queued — a 200 from the
  deploy API is not a rebuild.** Delivery mechanisms differ per app and only some of them read git:
  a self-hosted Coolify app pinned to `build_pack: "dockerimage"` replays its pinned image —
  `POST /api/v1/deploy` returns 200, re-serves the same bytes, and the pushed fix reads as
  permanently "awaiting deploy" until the image is rebuilt and re-tagged (`build_pack: "dockerfile"`
  or `nixpacks` does build from git); a Cloudflare Pages project with no git integration is the same
  shape — no push reaches it, and `POST /accounts/{acc}/pages/projects/{project}/deployments` answers
  `400 A "manifest" field was expected` because that endpoint is the direct-upload flow, so shipping
  means build + `wrangler pages deploy <out-dir> --project-name <p> --branch main` (see
  `cloudflare-pages-static-launch` pitfall 25). Read the mechanism per app — `build_pack`, the
  project's `source: null`, and the newest deployment's `deployment_trigger.metadata.commit_hash` /
  `created_on` — and name which path ships the change, instead of repeating a platform's word for
  "deployed" back to the user.

## Proof of a GATED surface you cannot log into

"Is it there? Proof?" about a page behind a login has a real answer that is a CHAIN of artifacts, not a
screenshot. Do not answer with a component walkthrough alone, and do not call the surface verified.

1. **Name the route and the component chain that puts the copy on the page** (`app/<route>/page.tsx` ->
   the client component -> the panel -> the card), and say which state lands the user on it (a first-run
   or freshly invited user is usually routed straight to that tab, which is the part that makes it "in the
   onboarding flow" rather than merely present in the app).
2. **PRINT the copy by EXECUTING the module that renders it — never retype it from the source file.** The
   visible line is often DERIVED (computed from a fee/price/plan record) even when the surrounding prose is
   a literal, so a quote lifted from the file is not the rendered claim. A scratch `.mjs` that imports the
   content module and calls its describe/derive helper prints the exact sentence; run it with the repo's own
   node, not a system one. Treat that output as the evidence and paste it as output.
3. **Run the test that PINS that string on that view and quote its own count** ("3 tests, 3 pass") with the
   `file:line` of the assertion. A named test that fails if the sentence changes is what makes the claim
   durable; a summary adjective is not evidence.
4. **Check the retired copy is not served anywhere** — legacy template paths, the pre-migration URL, the
   no-extension vs `.html` pair. `curl -o /dev/null -w '%{http_code}' <legacy-url>` returning a redirect or
   404 closes the "the old version is still public" worry with one command, and a TEMPLATE FILE in the repo
   is not the served page: generated output is, so grep the page you ship.
5. **State the limit in the same breath.** If the app has no saved login, say the pixel proof needs the user
   (name the account and the exact page to open) or a saved credential, and say it as a separate clause —
   steps 1-4 prove the shipped artifact, they do NOT prove the rendered live page.

When two sources disagree on a number the user is worried about, do not go hunting for a stale file before
measuring: grep every deployable (the app repo, plus the reply/bot service on the host that serves the
conversation) and if the number appears in NO file, the divergence is conversational — it is a copy fix in
the message, not an edit to any artifact, and saying that is the honest answer. Worked example of the whole
chain (referral-fee sentence, onboarding tab, acknowledgement gate, invite template): the TantraStudio
practitioner surfaces in `tantrastudio-app`.

## Pitfalls

- **A live gate graded during a container swap is not a regression.** A CI-only push that triggers a
  full production deploy churns the exact surface the gate grades, so a latency or availability red in
  that window is noise. Check the container's own uptime/restarts before theorising about the app
  (`ssh <host> "sudo docker ps --format '{{.Image}} {{.Status}}'"` — a few seconds of uptime, or a
  restarted counter, means you graded a swap), then re-run against the settled container. Report the
  two runs, not the first one.
- **A gate whose red omits its own measurements cannot be judged.** When a check computes turns,
  medians and worst-case numbers, those numbers belong in the failure text and the artifact — a red that
  says only "budget exceeded" is undebuggable and trains everyone to re-run until green. Persist them,
  and make a single over-budget sample re-probe once: a stall that does not reproduce is a swap, one
  that reproduces is a finding.
- Reporting a preview URL as if the custom domain changed, or the reverse: reporting "deployed" when
  only a preview was built.
- Grepping the source tree for a string you just removed and calling the surface clean; render the
  page and grep the HTML. **Make the matcher case- and variant-complete before believing a zero:** a
  case-sensitive grep for a person's display name returned clean while the lowercase `@handle` was still
  in the served page body, and the claim had to be retracted. Grep every form the thing takes —
  capitalised name, lowercase handle, personal email, bare domain, camel-case slug — and state the
  remnants kept on purpose (own-brand property links in a footer) so "removed" is a precise claim
  instead of a rounded one.
- **A run that failed BEFORE the deploy is not evidence about the new build.** Scheduled jobs, cron
  lanes and webhooks keep firing on the old image while the new one builds (~10 min for an image
  build), so the newest failure in the logs can predate the fix by seconds and look like "the fix did
  not work". Compare the run's start timestamp to the deploy's completion (and the container's
  `StartedAt`) before reading anything into it; a failure stamped earlier than the swap is a sample of
  the old code. Say which build each quoted failure came from.
- **Cache-bust every live probe, and read a structured payload with a PARSER, not a marker grep.** Two
  false "the deploy did not land" verdicts in one session came from the instrument, not production: an
  edge-cached response served the pre-fix bytes after the deploy had already succeeded, and a grep for
  `"validFrom":"` cannot match a served `"validFrom": "…"` because the live markup carries a space
  after the colon while the source formatter does not. A marker grep is a claim about FORMATTING; the
  content claim needs the payload parsed. So on any live probe: append a unique cache-buster
  (`?cb=$(date +%s%N)`), and for JSON-LD or any JSON body extract the block and `json.loads` it, then
  read the property (`price`, `availability`, `validFrom` per `Offer` node) instead of grepping a
  token. Re-measure with BOTH fixes before reporting a deploy failure or a missing field — and when the
  re-measurement disagrees with the first probe, the first probe is the suspect, not the pipeline.
- **In a tool-call shell a python `urllib` fetch can 407 on the injected proxy or fail cert
  verification where `curl` succeeds** — prefix `env -u HTTPS_PROXY -u HTTP_PROXY -u ALL_PROXY` and add
  `SSL_CERT_FILE=/etc/ssl/cert.pem` if the handshake is what failed. The probe's evidence is the point,
  not which client produced it; keep parsing in python and fetching with whichever one connects.
- Treating a third-party listing (store page, directory profile) as part of the repo. Its contact
  fields live in an account dashboard, not in code.
- Editing a shared layout once and assuming every template inherits the change; render the templates
  and count.
- Believing a green test run that never started a server, or a gate whose measured count is zero.
- **A release that "hangs" is usually a saturated self-hosted pool, not a broken pipeline.** A verify
  job is minutes of work; one sitting `pending` for half an hour is a CAPACITY fact. Read
  `gh api repos/<r>/actions/runners` (online/busy per runner) and
  `gh run list --status in_progress` with their ages before touching a line of the diff. The unblock
  that works immediately: cancel YOUR OWN run whose contribution is already complete — the one whose
  deploy and index jobs passed, still holding a builder only for a leftover report-only browser job —
  and the queued job starts within seconds. Never restart the runner service on the box (it kills a
  co-located deploy, the exact failure being diagnosed) and never cancel another lane's run: a two-hour
  in-progress run from another branch is a zombie to REPORT. Then name the structural fix — more lanes
  than builder slots, plus per-push report-only suites holding a slot for up to 20 minutes — instead of
  re-running into the same wall. Quantify the zombie from the run's own job timings
  (`gh run view <id> --json createdAt,jobs` — a job `startedAt` far after the run's `createdAt` is the
  queue time, and that figure is the capacity cost to quote), then CLOSE the item on the next pass: if
  the run has finished and every runner reports idle with nothing queued or in progress, the open item
  is STALE — report it as resolved rather than forwarding it to the user as a live blocker.

- **A CANCELLED job prints as `fail` in `gh pr checks`, and a report-only suite can cancel all day.**
  `gh pr checks <n>` reports `fail` for jobs whose conclusion is `cancelled` (runner-pool restart, a
  superseding run, a pool re-deploy), so that red line is not evidence of a failed assertion. Decide
  with the jobs API: `gh api repos/<r>/actions/jobs/<job-id> --jq '{conclusion, steps: [.steps[] |
  select(.conclusion != "success") | {name, conclusion}]}'` — every step reading `cancelled` with no
  `failure` means nothing was graded. Corroborate across branches before blaming the diff
  (`gh run list --workflow "<name>" --limit 8 --json branch,conclusion`): a suite cancelled on every
  branch is infrastructure. Get the real verdict by running the workflow's own command locally, and
  say plainly that CI never graded it rather than implying green.
- **Probe with a browser-like User-Agent or the edge 403s you.** A default `curl`/`python-urllib` UA
  gets an HTML 403 from Cloudflare, which reads as a routing or WAF block on the very page being
  verified; resend with `-H 'User-Agent: Mozilla/5.0'`. A 403 that disappears with the UA is the edge,
  never the deploy — and the same applies to a poller script, which must set the header itself.
- **Arm the live probe as a background poller that writes its verdict to a file.** Once the gate is
  merged the job queues behind whatever else holds the runner (another lane's image build, a stale
  browser suite), so waiting in the foreground burns the session for no information. Start the
  poller detached with a report path, have it exit only on a terminal verdict, and report from the
  file — the queue is a capacity fact, not a status.
- **Read a failed job's log for the FAILURE SIGNATURE, not for its tail.** `--log-failed` ends in post-job cleanup — artifact upload reporting `No files were found with the provided path`, `git config --unset` chatter, Node deprecation warnings — which fills the last thirty lines with noise and hides the assertion you are about to quote. Grep the WHOLE log for the evidence instead (`✘`, `Error:`, `Test timeout`, `N failed`, `N passed`, `expect(`) and quote the counter plus the failing spec id. The same read usually shows a PASSING sub-suite inside the same job (`4 passed` for the door specs) that the job's name does not mention: separate the red the workflow is NAMED for from the red it merely bundles, and check which of them the required-check context actually waits on before reporting either as a blocker.

## References

- `references/deploy-trigger-gates.md` — event-triggered deploy gates (webhook -> systemd): the
  skip-path rule (a 200 AND a recorded baseline), the `unverified` status vs a fake `ok`, the
  trigger-record queue and deferred redelivery, mid-run trigger merging, checkout-scoped locks,
  worst-rc propagation, the `WRAPPER-FAILED` state, dedupe keys that actually dedupe, delivered-only
  alert markers, per-connection deadlines, installer unit checksums and drop-in checks, and how to
  prove the fix on the host.
- `scripts/measure-responsive-layout.mjs` — measure a responsive requirement as RENDERED geometry
  (computed column count, items per row, horizontal overflow) across a width sweep, local or live.
## Fast Delivery: merge queue, exact-tree proof, deploy

- Keep the queue moving when the branch is held elsewhere: `git fetch origin main`, rebase onto it,
  then push by refspec (`git push origin HEAD:main`) rather than fighting a worktree that owns the branch.
- Prove a merge by reading the REMOTE tree (`git show origin/main:<path>`), never the local checkout. A
  merge is not a deploy, and a local file that exists proves nothing about what shipped.
- Name the honest blocker. When a pre-existing failing lane is what blocks the image build, say that,
  and do not describe a route as live because its code reached main.
- The four playbooks this lane belongs to: Fast Delivery (this skill), Route & Access Safety
  (`route-and-auth-change-safety`), SEO/GSC Safety (`seo-geo-discovery-audit`), and Agent Review
  Discipline (`verifying-delegated-work`).

- `references/deploy-proof-probes.md` — copy-paste probe battery: live-vs-branch counts, preview
  polling, route battery, invalid-payload function probe, aggregate data probes, removal proof.

## The standard playbook package: applying it to a repo

`~/Desktop/Projects/ci-cd-safety-playbook` holds the reusable, framework-free version of every rule in
this skill plus the route, SEO/GSC and contract-test lanes. It is documentation, templates and config
only — editing it must never touch a production repo. When the user says "apply our standard CI/CD
safety playbook to this repo", work in this order:

1. `README.md` — what to read and in what order, and the package's own self-check.
2. `playbook.config.yml` (rules in `CONFIG_REFERENCE.md`) — fill every key: package manager, verify
   commands, runner labels, registry, deploy provider/app id, status endpoint, required check name,
   authorized deploy actor, protected/important routes, SEO expectations, GSC property.
3. `NEW_REPO_CHECKLIST.md` — the 11 onboarding phases, each ending in a proof rather than a feeling.
4. `ROUTE_SAFETY.md` + `SEO_GSC_SAFETY.md` + `CI_CONTRACT_SAFETY.md` — the per-surface contracts.
5. `templates/` — verify, build-image-reuse, deploy, audit, affected-route-smoke, gsc-monitor,
   route-impact-report. They are job graphs with commands as placeholders; nothing guesses
   `{{VERIFY_COMMAND}}` or `{{DEPLOY_COMMAND}}` for a repo, and the first onboarding fills them in.
6. `ACCEPTANCE_TESTS.md` — run the suite that proves the pipeline refuses bad work, then enable
   enforcement.

The one piece worth porting first is the route contract: a declared JSON contract, a script that
re-derives it from the app's real access sources, a test that asserts the two agree, and a
path-scoped CI lane. `WORKED_EXAMPLE.md` names the concrete implementation to copy from.

### Keeping the package honest

- **`{{braces}}` means one thing only: a config key.** Human fill-in fields use `<angle brackets>`, so
  a placeholder can be traced to `playbook.config.yml` mechanically; mixing the two makes the
  self-check a lie.
- **Run the package's own checker after editing it** (`node scripts/check-package.mjs`): every template
  placeholder documented, every YAML parseable, no app-specific value outside the worked example. When
  it fails, fix the PACKAGE, not the checker — it caught an app name in the file index, a vendor name
  in a config example and 39 undocumented placeholders on its first run.
- **Measure the opportunity before building reuse or cache infrastructure.** Candidate-path cross-job
  caching was rejected because the measured identical-tree overlap was only ~26%; Phase-2 proof reuse
  was the preferred optimization instead. A cache that saves a quarter of the work costs more than it
  saves once its correctness surface is included, so size the win first and stop optimizing when the
  measurement does not argue for it.

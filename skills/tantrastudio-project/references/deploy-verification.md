# Verifying a TantraStudio deploy — what actually discriminates

Hard-won on 2026-09-16, after three separate probes that *looked* decisive and proved
nothing. External HTTP status codes on this app collapse different states into the same
number, so they are NOT evidence.

## Probes that do NOT discriminate — do not use these as proof

| Probe | Why it proves nothing |
|---|---|
| `curl /api/admin/<anything>` anonymous | The auth gate runs **before routing**, so a real route and a nonexistent one both return `403 forbidden`. |
| `curl /api/admin/<route>-nope` as a "404 control" | Also `403`. There is no control to contrast against. |
| `curl /certificate` (or any path with no route) | Next returns `404` whether or not the path is allowlisted. Before/after look identical. |
| `curl /members` == 200 | True for the claim page; says nothing about which build is deployed. |

Reported success from any of these is a **false positive**, and stating one as proof is a
mis-report even when the underlying work is fine.

### …but the collapse is PREFIX-SPECIFIC — find the control before giving up on status codes

`/api/admin/*` collapses because a global guard runs before routing. That is a property of
that ONE prefix, not of the app, and "status codes prove nothing here" is too strong as a
general rule. Measured on the credential routes:

    POST /api/auth/session          anon -> 401 {"error":"auth_required"}   <- registered
    POST /api/auth/session/refresh  anon -> 401 {"error":"auth_required"}   <- registered
    POST /api/auth/session-nope     anon -> 403 {"error":"forbidden"}       <- the control

The pair discriminates: a registered route answers 401, an unknown one 403. So for any prefix
you need to probe, send TWO requests — a real route and an equivalent non-existent one — and
read the pair rather than the single number. One control per prefix is the difference between
reporting a real defect and reporting a false one.

### A probe that returned NOTHING has not been run

A `grep`/`find`/`curl` whose output came back empty or truncated is indistinguishable in a
transcript from one that proved absence — and a truncated read was reported here as "these
routes are not registered in production", a production defect that did not exist; the same
routes answered 401 against their 403 control once the box was quiet. Before reporting an
absence: bound the command so truncation is impossible (`grep -c`, a count, an explicit
`| head -n`), re-run it on a box that is not loaded by a stopped lane's leftovers, and prefer
a probe that prints a POSITIVE value to one whose silence you have to interpret.

## Probes that DO discriminate

1. **Container image tag == the commit sha.**
   `sudo docker ps --format '{{.Image}}' | grep -i tantrastudio` → tag is the full sha.
   **Re-list the containers every time — the container NAME changes on every deploy**
   (`<app-uuid>-<counter>`), so an id cached from an earlier probe answers
   `Error: no such object: <id>`. That message means a deploy replaced the container, not that the
   host or the id is wrong — and it is itself evidence that something deployed. `/api/status` is not
   a substitute: on this app it reports `release.sha: "unknown"`, so the running image tag is the
   release proof.
2. **Check a platform env var's PRESENCE without printing it** (the only place that answers "is R2 /
   the classifier key configured in production" is the running container's own environment):
   `sudo docker inspect <cid> --format '{{range .Config.Env}}{{println .}}{{end}}' | sed -E 's/=.*/=<set>/' | grep -iE '<NAME>|<NAME>'`
   — masked names are safe to paste into a report, values never are. Note the app may carry BOTH a
   plain and a `TANTRA_STUDIO_`-prefixed copy of a key; the env helper reads the prefixed one first.
2. **Byte parity of the deployed artifact** — the strongest and cheapest proof:
   `shasum -a 256 server.js` locally vs
   `sudo docker exec <cid> sh -c 'sha256sum /app/server.js'`.
   Identical hashes mean the deployed bytes ARE that commit. (Do not hash a file the build
   rewrites, or the hashes legitimately differ.)
3. **Presence of the built route inside the container:**
   `sudo docker exec <cid> sh -c 'find / -maxdepth 6 -type d -path "*admin/course*"'`
4. **Registration text in the deployed `server.js`:**
   `sudo docker exec <cid> sh -c 'grep -c "api/admin/course/video" /app/server.js'`
   A Next route file alone is NOT enough — a route that exists but was never registered in
   `server.js` answers 404 in production (this happened on `feat/admin-search`).
5. **Browser assertions against the real DOM** (Playwright), and for a removal, prove
   **non-vacuity** by restoring the thing and watching the assertion flip.
6. **Redirect targets** (`redirect_url`), when the before/after genuinely differ —
   e.g. `/members` went `307` → `200` with no Location when it stopped being a redirect.

## Deploy mechanics that surprise people

- A push to `main` deploys via **`build-push-image.yml`** (build on the self-hosted Contabo
  builder pool → GHCR → host pre-pull → Coolify pull). Its path filter **does** watch
  `components/`, `lib/`, `app/`, `src/`, `public/`, `next.config.ts`. The build job carries the
  builder labels, so it queues behind whatever holds a seat — capacity, not triggering, is the
  constraint.
- `fast-coolify-deploy.yml`'s `deploy` job is **manual-dispatch only** by design — seeing it
  "skipped" on a push is correct, not a failure.
- **A manual dispatch is NOT an escape hatch for a saturated pool.** `publish-site.yml`
  ('Validate, Deploy, IndexNow' AND the mobile-nav browser job) and `fast-coolify-deploy.yml`'s
  gates job both run on `[self-hosted, linux, x86_64, contabo-builder]`, so dispatching either
  while all three builders are busy only adds one more queued run (measured: both dispatches sat
  queued 35+ minutes with no state change). Read the seats first
  (`gh api repos/<o>/<r>/actions/runners`, then per-job `runner_name`/`labels` via
  `.../actions/runs/<id>/jobs`); when every seat is busy the honest status is "queued behind N long
  jobs", and the only levers are freeing a seat or waiting. Do NOT cancel a browser suite to jump
  that queue: `browser-tests.yml` pins `cancel-in-progress: false` on its `browser-suites` group
  deliberately, and a run whose commit is already superseded by later merges still grades nothing
  again by being killed mid-way — say what you would cancel and let Max choose.
- **The static site and the app ship from SEPARATE workflows off the SAME push, so they land at
  different times.** When a `site/` page calls a NEW app endpoint, either half alone is worse than
  neither: site first and the visitor gets a control that fails, app first and nothing references
  it. Verify each half with its own probe — served-HTML grep for the new markup on the marketing
  host AND an anonymous call to the new endpoint returning its real payload — and hold the
  client-facing link until both answer. Report which half is live instead of "it's deployed". For
  client-facing work Max's order is live-first: get the artifact up, then show drafts and copy.
- **`concurrency: cancel-in-progress`** on that workflow means a newer push cancels an
  in-flight run; its jobs then show as skipped/cancelled.
- The Contabo builder is overcommitted: a `Build & Push` job can fail 2–3 times and succeed
  on a rerun. **A red build there is not reliable evidence of broken code** — rerun before
  diagnosing.
- Wait ~90s after build success before probing: Coolify needs to pull and switch, and
  probing too early returns the PREVIOUS container's answers (this produced a false "the fix
  didn't deploy" reading on `/members`).

## Repo hygiene

- `scripts/reply-checker/__pycache__/*.pyc` was tracked and rewritten by `pnpm test`, so every
  run dirtied the tree and every worktree rebase aborted on it. Now untracked + ignored.
- `pnpm` hardlinks `node_modules` into a global store, so clearing worktree `node_modules`
  frees far less than it looks. `pnpm store prune` is the actual reclaim.

## NEVER work in the main repo tree — it is persistently dirty

`/Users/maxpetrusenko/Desktop/Projects/tantraStudio` routinely carries **hundreds of
uncommitted files** (observed 2026-09-16: 801 files / 169,160 deletions, including a rewritten
`.github/workflows/fast-coolify-deploy.yml`). `git status` there does not represent `main`, and
a `grep`/`read` in it reports a state that does not exist in production — this sent a whole
diagnosis down the wrong path before it was caught.

- **Merging there aborts** ("local changes would be overwritten") — integrate in a worktree.
- **Never trust a search in that tree.** Use `git grep <pat> origin/main -- <paths>` or
  `git show origin/main:<file>` for committed truth, or a fresh worktree.
- Standard move: `git worktree add -b <branch> <path> origin/main`, work there, then
  `git push origin HEAD:main`. `git worktree remove` never deletes branch refs, so pruning
  worktrees is safe even when a directory name doesn't match its branch name.
- That dirty `fast-coolify-deploy.yml` reverts the workflow's own header documenting the real
  push path and carries a literal `Authorization: Bearer ***` in its manual-dispatch line —
  do not commit it.

## Verify every CONSUMER, not just the artifact you changed

How a live bug shipped: the exclusions were verified against the one file they changed.

- `lib/shibari-exclusions.json` (142 per-collection intro bumpers, each with a reason) is
  applied **only by `scripts/build-shibari-catalog.mjs`** → `lib/shibari-catalog.json`
  (1016 → 874 lessons).
- `lib/shibari-lesson-metadata.json` is **not** filtered by it, and the admin course console
  builds its lesson table from that metadata (`app/dashboard/course/course-client.tsx:170`).
- So the console offers a lesson, the player validates membership against the filtered
  catalogue (`src/course.js:275` — `loaded.catalog.find(item => item.videoId === needle)`),
  finds nothing, returns `video_not_found`, and the UI renders "That lesson is not in its
  course's catalog." The user sees two parts of their own app disagreeing about what exists.

**Rule: an item cannot be OFFERED unless it can be PLAYED.** When you filter, exclude, or
rename a data source, grep for *every* consumer — lists, counts, stats lines, search, filters,
and stored references (a member's saved resume point can point at a now-excluded lesson and
hit the same dead end). Assert the invariant in a test against the real data, not a fixture.

Related trap: a spec that stubs a value **opposite to production** hides the bug it should
catch. One stub answered a no-`course` request with `shibari` while production answers `tantra`
(from `preferredCourseKey(entitled, '')` → `entitled[0]`). Keep stubs production-faithful.

## Schema changes do not deploy themselves

A deploy switches the CONTAINER; it never touches the database. Measured on this repo: no
`db:migrate` and no `drizzle-kit` in the Dockerfile, in either workflow, or in compose — the
container's command is `node server.js` — and the migration `.sql` is **not even in the runtime
image** (only `src/` is), so the migration cannot be run from inside the container either.

Consequence: **a table-dependent feature ships INERT.** Endpoints on a missing relation error on
every call; a counter insert merely logs, because it is try/caught. So before calling a deploy
safe, read the write path and decide which kind of failure it is — a non-fatal side effect and an
unguarded endpoint have completely different blast radii.

- **Gate the UI merge on the migration, not the reverse.** Shipping UI first leaves a
  user-visible control that errors on every click. Flagging the migration as a prerequisite and
  then merging anyway is the same mistake as not flagging it.
- **Report a schema change's SHAPE before asking for a go/no-go.**
  `grep -oiE "^(CREATE TABLE|CREATE INDEX|ALTER TABLE|DROP|DELETE|UPDATE|INSERT)" <migration> |
  awk '{print $1" "$2}' | sort | uniq -c` — then say plainly whether it is additive. Four
  `CREATE TABLE` + six `CREATE INDEX` and zero `DROP`/`DELETE`/`ALTER` is a one-word decision; an
  unmeasured "should be fine" is not.
- Run it with the connection string pulled into the command's environment (Doppler → env), never
  printed and never passed in argv.

## Rect-measuring assertions, and mutation-testing the detector

- A UI claim needs a **rect-measuring** browser assertion. Existence-only selectors let a missing
  play affordance ship: the selector list contained no `.ts-lcard`, so nothing failed when cards
  lost their control.
- **Values specced in a plan but never applied** are a recurring failure mode here — a specced
  `padding-bottom` fix was never applied, so the glyph overlapped every typographic card's subject
  label until a rect comparison caught it. Read a plan's numbers against the live DOM.
- Prove a detector works by restoring the regression in a scratch copy, watching the test FAIL,
  then reverting. A test existing is not evidence that it detects anything.

## A dead lane is often a dead DISK

A subagent dying with "session storage could not be written" is the HOST DISK being full (the
state-DB write fails), not an agent failure. Check `df -h` first, then `~/.Trash`; `pnpm store
prune` — not deleting a worktree's `node_modules` — is the real reclaim, because pnpm hardlinks
into a global store.

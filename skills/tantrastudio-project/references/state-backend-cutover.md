# Switching the app's state backend to Postgres (production cutover)

Production ran on the Supabase `tantra_state` blob row until 2026-09-17; the app now runs on the
relational tables. `src/store.js` picks the layer by env, in this order:

    Postgres (`DATABASE_URL` set) -> Supabase blob (SUPABASE_URL + service key) -> local `DATA_FILE` -> `seedData()`

Load tries `loadPostgresState()` first and a non-empty row set wins; save calls `savePostgresState()`
instead of the blob write, and skips the local file unless `STORE_LOCAL_BACKUP` is set. `savePostgresState()`
is one transaction that DELETEs the tenant's rows and re-inserts, scoped to `(app_key, tenant_id)` — it
takes a `pg_advisory_xact_lock` on `(app_key, tenant_id)` first, and `src/store.js` chains every
relational write through `writeRemote()` (FIFO) with `queueRemoteSave()` coalescing the fire-and-forget
`save()` calls. Do not remove either: see the write-race trap below.

## The trap that makes the order mandatory

The relational tables already held an April fixture set (25 clients / 250 messages, app_key `tantra`,
tenant `production`). Setting `DATABASE_URL` on its own boots the app on those 25 clients and then
writes them back over the tenant's real rows. Import the authoritative state FIRST, then flip the var,
or the live book of business is replaced by fixtures.

## What worked

1. Import inside the app container, from the blob, so nothing is copied and the repo's own modules run
   (`/app/src/...`, deps resolve from `/app/node_modules`). Feed the connection string on **stdin** and set
   `process.env.DATABASE_URL` before the dynamic imports, so config picks it up and the secret never
   reaches argv: `loadSupabaseState()` -> `normalizeStoreData()` -> `savePostgresState()`. Print before/after
   counts and require them to equal `/api/status`. The container is replaced by the next deploy, so pull
   any dump out of it if you want it kept.
2. Put the value on the Coolify app as `DATABASE_URL`, sourced from the Doppler key
   `TANTRA_STUDIO_DATABASE_URL` (never typed into argv) — see the stdin variant of
   `scripts/coolify-set-env.py`.
3. Restart (a Coolify restart does re-read env) or deploy.
4. Verify four different things, because each answers a different question: `/api/status` counts
   unchanged; the container's env really carries `DATABASE_URL`; `pg_stat_activity` shows the app's
   connections coming through the pooler; and the decisive one — `tantra_clients` for tenant
   `production` tracks the live counts while `jsonb_array_length(body->'clients')` in `tantra_state`
   stays frozen. That divergence is the cutover; equal counts prove nothing.

## The write race the cutover exposed (fixed 2026-09-17, do not regress)

The blob was a single JSON row, so two writers overwrote it idempotently. A relational whole-state
rewrite is not: `savePostgresState()` was called un-awaited from 60+ places, and under READ COMMITTED
the second transaction's DELETE cannot see rows the first has not committed, so its INSERT re-inserts
ids that already exist. Production evidence: 12 parallel chat turns -> **5x HTTP 500**
`duplicate key value violates unique constraint tantra_audit_app_key_tenant_id_id_pk`, two 60s stalls on
a 4-connection pool, and the live golden-path gate's handoff-consent click failing — a real visitor's
WhatsApp handoff went unrecorded. Two independent fixes are needed, one per writer: the advisory lock
covers another process (the agent, a second container), the write chain covers this one. Coalescing is
safe because each pass writes the live object, so the last pass is a complete snapshot.

Diagnostic that found it: the live gate's failure was NOT latency (median 4.7s, worst 7.3s over 10
turns) — the failing check was the handoff consent click returning 500. Re-run the gate by hand before
theorising: `APP_URL=https://app.tantrastudio.app WAIT_FOR_DEPLOY=1 node .github/scripts/live-golden-path-gate.mjs`,
and reproduce concurrency directly with parallel `POST /api/public/chat` turns.

## Traps

- The app container is only on the `coolify` network and `supabase-db` only on `supabase_default`.
  `supabase-pooler` bridges both, so the reachable form is `...@supabase-pooler:5432/postgres` with the
  **tenant-qualified** user `postgres.<tenant>`; the plain `postgres` user through the pooler answers
  "Tenant or user not found". `prepare: false` is already set for transaction pooling.
- A Coolify container name is `<app uuid>-<number>`; the API wants the bare uuid. Passing the container
  name returns `404 Application not found`, which looks like a permissions problem and is not one.
- The CI user on the Contabo host is not root: `docker exec` over ssh fails with "permission denied
  while trying to connect to the docker API at unix:///var/run/docker.sock". Use `sudo docker`, which is
  what the deploy workflows do.
- GitHub-hosted runners are billed and this account's Actions spending is blocked, so a new workflow on
  `ubuntu-latest` never starts (the job fails in seconds with a billing message). Every workflow in this
  repo runs on the self-hosted `contabo-builder` label — including `reusable-release.yml` and
  `rollback.yml`, which used to ask for `ubuntu-latest` and therefore never ran at all.
- The builder is SHARED by concurrent jobs and by concurrent runs of different branches. Two things bite:
  a port two suites both want (playwright's 3311 — both server-backed suites read `PLAYWRIGHT_PORT`, so
  pick it with a `net.createServer().listen(0)` step written to `$GITHUB_ENV`, not a fixed number), and
  `docker exec` needing `sudo`. A workflow file GitHub cannot parse shows up as a run named after the
  file path with **zero jobs** — that is a syntax/expression error, not a queued run.
- Several branches deploy to the same Coolify app, so the running image is whoever finished last: always
  read the container's image tag (it is the built commit) before claiming a change is live.
- Rollback is: unset `DATABASE_URL` and restart. The app falls back to the blob, which is frozen at the
  cutover and untouched afterwards — anything written since lives only in the relational tables.
- Don't let a shell's `DATABASE_URL` leak into a test run: both live halves accept only
  `TANTRA_STUDIO_TEST_DATABASE_URL`, so a dev shell with production exported cannot silently point the
  suite at production.

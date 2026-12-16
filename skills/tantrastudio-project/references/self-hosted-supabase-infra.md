# Self-hosted Supabase infra on the TantraStudio VPS (measured 2026-09-15)

The Postgres behind `app.tantrastudio.app` is a fully self-hosted Supabase stack on `max-vps`
(Contabo). Knowing where its config actually lives prevents the two classic mistakes:
treating it as Coolify-managed (it is not) and rebuilding a container by hand (which loses env).

## Topology — the facts that took a session to establish

| Fact | Value |
|---|---|
| Host | `max-vps` (ssh alias), user `root` |
| Stack location | `/opt/supabase` — plain Docker Compose project named `supabase` |
| Compose files | `docker-compose.yml` + `docker-compose.override.yml` |
| PostgREST service | `rest` → container `supabase-rest`, image `postgrest/postgrest:v14.6` |
| DB service | `db` → container `supabase-db` |
| Postgres exposure | `127.0.0.1:15432` (db) and `127.0.0.1:16543` (pooler) — loopback only, not public |
| API surface | `https://supabase.maxpetrusenko.com` (traefik → kong → postgrest) |
| DB data | single database `postgres` |

**Coolify is NOT managing this stack.** Coolify runs on the same host (`coolify`, `coolify-proxy`,
`coolify-db`, …) and its traefik network is referenced by the override file, but **zero** supabase
containers carry a `coolify.*` label. Confirm before concluding otherwise:
`docker inspect <container> --format '{{range $k,$v := .Config.Labels}}{{$k}}{{println}}{{end}}' | grep -i coolify`.
So the correct control surface is `docker compose` in `/opt/supabase`, not the Coolify API.
`rest` sits only on `supabase_default`, so recreating it never touches traefik routing.

**PostgREST settings are interpolated from `/opt/supabase/.env`, not from the compose file.**
`docker-compose.yml` uses `PGRST_DB_SCHEMAS: ${PGRST_DB_SCHEMAS}`, and that variable is defined in
`.env` (line ~279). Editing the compose file is the wrong move; edit `.env`.
Note `.env` is consumed by **two** services — `rest` and `studio` both interpolate
`PGRST_DB_SCHEMAS`, so a schema change shows up in Studio too once Studio is next recreated.

## Changing a PostgREST env setting (proven sequence)

1. **Prove a recreate is safe before doing it.** A running container's env is the source of truth;
   diff it against what compose would produce, so you know the recreate changes *only* your setting:
   `docker inspect supabase-rest --format '{{json .Config.Env}}'` vs
   `docker compose config --format json | python3 -c "import json,sys; print(json.load(sys.stdin)['services']['rest']['environment'])"`.
   A key-set and value diff over the two JSON blobs should come back empty. Do this comparison
   **in a script on the host and print only the differing key names** — `docker compose config`
   emits `PGRST_DB_URI`/JWT values in full.
2. Back up first: `cp -p /opt/supabase/.env .env.bak-<date>-<reason>`, then `sha256sum` both to prove the copy.
3. Edit the single line, asserting exactly one match, and preserve mode (`.env` is `600 root`):
   read the file in Python, `assert src.count(old + '\n') == 1`, replace, write, `os.chmod(p, stat.S_IMODE(st.st_mode))`.
   Then `diff` the backup against the result — you want exactly one changed line.
4. Recreate only the affected service, no deps, no pull:
   `docker compose up -d --no-deps --pull never rest`.
5. Verify: new container id, `RestartCount=0`, `ExitCode=0`, and the new value in
   `docker inspect supabase-rest --format '{{range .Config.Env}}{{println .}}{{end}}' | grep '^PGRST_'`.
   `db`, `kong`, `studio` must still read `Up <long>` in `docker compose ps`.

`postgrest/postgrest` images have **no `printenv`** — `docker exec supabase-rest printenv …` fails with
"executable file not found in $PATH". Read env with `docker inspect` instead.

## Serving a second schema over REST

Exposing schema `staging` to PostgREST means `PGRST_DB_SCHEMAS=public,storage,graphql_public,staging`
plus a `rest` recreate. The schema merely existing is not enough — PostgREST only serves schemas it
was configured with, and a request naming an unexposed schema returns **406**, not 404.

- Reads: `Accept-Profile: <schema>`. Writes: `Content-Profile: <schema>`. No profile header = `public`.
- Assert the change is scoped, not global, with a **control schema**: if `staging` now answers, an
  unexposed schema (`social_poster` exists on this instance) must still return 406.
- A schema whose table has RLS enabled with zero policies returns `[]` (not an error) to a
  bypassing role, and nothing at all to `anon`/`authenticated`.

## Reading credentials without printing them

The service-role key is already in the environment of `supabase-studio`; pull it into a shell
variable on the host and never echo it:
`KEY=$(docker inspect supabase-studio --format '{{range .Config.Env}}{{println .}}{{end}}' | sed -n 's/^SUPABASE_SERVICE_KEY=//p' | head -1)`
then use `-H "apikey: $KEY" -H "Authorization: Bearer $KEY"`. Print `${#KEY}` if you need a sanity
check that it loaded.

## Read-only introspection / DDL path

`ssh max-vps` then pipe SQL over stdin so nothing is written to disk and no password is handled:

```
ssh max-vps "docker exec -i -u postgres supabase-db psql -U postgres -d postgres -A -F'|' -v ON_ERROR_STOP=1" <<'SQL'
SELECT …;
SQL
```

The same path with `-f /tmp/<file>.sql` applies a migration. Sanity-check a file's integrity across
the hop (local → VPS → container) with `sha256sum` before running it.

**`-f /tmp/<file>.sql` inside `docker exec` reads the CONTAINER's `/tmp`, not the host's.** An `scp`
to the VPS then `-f` fails with `No such file or directory` while the file is plainly there. Correct
shape — stream the host file into the container's stdin, atomic, with no file on disk at either end:

```
ssh max-vps "docker exec -i -u postgres supabase-db psql -U postgres -d postgres -v ON_ERROR_STOP=1 --single-transaction" < drizzle/0003_silky_the_enforcers.sql
```

`--single-transaction` is the safety property: Postgres has transactional DDL, so a mid-file failure
leaves no half-applied schema. Proof that production data was not written to, for any migration:
`SELECT id, pg_column_size(body), updated_at FROM public.tantra_state` **before and after** — equal
sizes AND equal timestamps, not just "row count 2".

## The tunnel goes to the CONTAINER, not to the published port

`127.0.0.1:15432` on the host is **`supabase-pooler` (Supavisor)**, not Postgres: `supabase-db`
publishes **nothing** (`docker ps` shows `supabase-db  5432/tcp` and `supabase-pooler
127.0.0.1:15432->5432/tcp, 127.0.0.1:16543->6543/tcp`). Connecting to 15432 as `postgres` returns
`FATAL XX000 Tenant or user not found` — a *pooler* error that reads like a bad password and sends you
hunting for credentials you already have. Tunnel to the container address instead:

```
DBIP=$(ssh max-vps "docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' supabase-db")
ssh -f -N -L 15433:$DBIP:5432 max-vps      # 15433 is free; 15432 is the pooler
```

Password without printing it: `docker inspect supabase-db --format '{{range .Config.Env}}{{println .}}{{end}}`
`| sed -n 's/^POSTGRES_PASSWORD=//p'`. URL-encode it before it reaches a URL (`python3` +
`urllib.parse.quote`) — a raw character in the password makes a connection error that looks like a
auth failure — and stage the URL in a scratch file read by `$(cat …)` so the value never reaches stdout.
Build the tunnel from a connectable address for the same reason.

## There is no drizzle ledger on this instance — ask the catalog instead

`drizzle.__drizzle_migrations` **does not exist** in this database (verified 2026-09-17):
`0000`–`0002` were applied by hand, not by `drizzle-kit migrate`, so the ledger cannot answer "is
0003 applied?". Never infer applied-state from the repo's `drizzle/meta/_journal.json` either — it
lists what was GENERATED. The only truth is introspection:

```sql
SELECT table_name FROM information_schema.tables WHERE table_schema='public' AND table_name LIKE 'tantra_lesson%';
SELECT count(*) FROM information_schema.tables WHERE table_schema='public';   -- 18 before, 22 after 0003
```

A hand-applied migration also means `pnpm db:migrate` is not a usable check (no `DATABASE_URL` locally,
and the DB is loopback-only). Applied 2026-09-17: the four `tantra_lesson_*` tables are live in
`public` with the grants the public default ACL supplies (`anon`/`authenticated`/`postgres`/
`service_role`). Pin that state with the parity test below rather than re-deriving it.

## A table-dependent feature ships INERT — pin the applied schema with a test

A Coolify deploy ships code, never schema, so the four lesson-social tables could be absent in
production while every gate is green: `lesson-social.test.mjs` and `lesson-social-write-path.test.mjs`
delete `DATABASE_URL` by design and exercise the memory backend, so the sql path is never verified
against a real schema. `tests/lesson-social-schema-parity.test.mjs` closes that: a hermetic half
(drizzle `getTableConfig` vs the generated SQL, both directions — columns, nullability, defaults, PK,
checks, index column order — plus an additive-only assertion) and an opt-in live half that SKIPs loudly
without `TANTRA_STUDIO_TEST_DATABASE_URL` and fails with "missing lesson-social table(s)" when the
migration was never run. Run the live half through the tunnel; prove it bites with a negative control
(empty database; or `DROP INDEX tantra_lesson_likes_member_unique` in a scratch copy).
Catalog traps met while writing it: drizzle names the primary-key index `<cols>_pk`, so `indexname NOT
LIKE '%_pkey'` does NOT filter it out — ask `pg_index.indisprimary`; and `getTableConfig` is exported
from `drizzle-orm/pg-core`, not the `drizzle-orm` barrel; `column.hasDefault` is a boolean property,
not a method.

## The migrated tables are INERT in production until DATABASE_URL exists

Running 0003 does **not** turn the feature on. Verified 2026-09-17 by reading the deployed app's env
key names only (`docker inspect <container> --format '{{range .Config.Env}}{{println .}}{{end}}' |
sed 's/=.*//'`): the `app.tantrastudio.app` container has `TANTRA_STUDIO_SUPABASE_URL`,
`..._SERVICE_ROLE_KEY`, `..._STATE_ID`, `..._STATE_TABLE`, `..._ANON_KEY` and **no `DATABASE_URL`**.
So `lesson-social.js` resolves to the memory backend in production, and likes/comments/views do not
persist across a restart even after the code ships. The migration is necessary and not sufficient —
name this explicitly when reporting, or the work reads as "done" while the feature is dead.

Find the app container without Coolify credentials: the containers are UUID-named, so map the FQDN
through traefik labels — `docker ps -q | xargs docker inspect --format '{{.Id}}|{{.Name}}|{{.Config.Labels}}'
| grep -i app.tantrastudio.app`. DNS does not help: the FQDN is Cloudflare-proxied, so it resolves to
172.67.x/104.21.x, not to the origin.

App-reachable database path (the loopback ports are NOT it — a container's `127.0.0.1` is itself): the
app container and `supabase-pooler` both sit on the `coolify` network, so from inside the app the
pooler is `supabase-pooler:5432`. Supavisor wants a tenant-qualified username,
`postgres.<tenant>` (`POOLER_TENANT_ID=maxpetrusenko` in `/opt/supabase/.env`), giving:

```
postgres://postgres.maxpetrusenko:<POSTGRES_PASSWORD>@supabase-pooler:5432/postgres
```

Prove any such URL before recommending it, with a throwaway client on the same network (read-only):

```
PW=$(docker inspect supabase-db --format '{{range .Config.Env}}{{println .}}{{end}}' | sed -n 's/^POSTGRES_PASSWORD=//p')
docker run --rm --network coolify -e PGPASSWORD="$PW" postgres:16-alpine \
  psql "postgres://postgres.maxpetrusenko@supabase-pooler:5432/postgres" -c 'SELECT current_user'
```

Expect `postgres|postgres`. Note the ssh quoting rule that costs a round-trip every time: a heredoc
run as `ssh max-vps 'bash -s' <<'SCRIPT'` lets the remote script use double quotes AND inner single
quotes; escaping single quotes inside an `ssh '...'` argument produces syntax errors at the remote
psql, not at your shell.

## Every new table in `public` is ANONYMOUSLY WRITABLE until you revoke

The public schema's DEFAULT ACL grants ALL to `anon` and `authenticated` for every table `postgres`
creates, and PostgREST serves `public`. So a fresh `CREATE TABLE` — exactly what a drizzle migration
does — is readable and writable by anyone holding the anon key the moment it lands. Verified
2026-09-17: an anonymous POST to a brand-new `tantra_lesson_likes` returned **`23502` (not-null
violation), not `42501`** — authorization had already passed and only the row shape stopped it. `200`
on a read plus a constraint error on a write is the proof pair; a `42501` means it is closed.

Probe it (key stays in the remote shell, never in your context):

```
APP=$(docker ps -q | xargs docker inspect --format '{{.Id}}|{{.Name}}|{{.Config.Labels}}' | grep -i app.tantrastudio.app | cut -d'|' -f2)
eval "$(docker inspect $APP --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -E '^TANTRA_STUDIO_SUPABASE_(URL|ANON_KEY)' | sed -E 's/^([A-Z_]+)=/export \1=/')"
curl -s -D - -o /dev/null "$TANTRA_STUDIO_SUPABASE_URL/rest/v1/<table>?select=id&limit=1" \
  -H "apikey: $TANTRA_STUDIO_SUPABASE_ANON_KEY" -H 'Prefer: count=exact'
```

`Prefer: count=exact` + `select=id` gives the exposed ROW COUNT without pulling PII — that is how to
size the blast radius honestly.

Fix, matching the precedent `staging.tantra_state` already set: `REVOKE ALL ON TABLE <t> FROM anon,
authenticated, PUBLIC;` then `ALTER TABLE <t> ENABLE ROW LEVEL SECURITY;` **without FORCE**. Safe
because `postgres` (the DATABASE_URL role) and `service_role` both have `rolbypassrls = true`, while
`anon`/`authenticated` inherit nothing. Verified after applying: anon gets `401 42501` on read and
write, `service_role` still reads `200`, app stayed `200`. New tables therefore need their own
lockdown migration in the same branch as the CREATE — a table is not done when it is created.

## The pre-existing exposure is PLATFORM-WIDE (unfixed, Max's call)

All 22 tables in `public` except `tantra_state` have RLS off and anon/authenticated holding ALL. Not
introduced by any one migration — it is the default ACL. Measured 2026-09-17 with the probe above:
`tantra_clients` 50 rows and `tantra_messages` 500 rows are anon-readable AND anon-writable (client
names, phones, wa_ids, message bodies). The only code in the repo that touches `/rest/v1` is
`src/supabase-state.js`, which is server-side and uses the SERVICE ROLE key; nothing client-side does
(`grep -rl 'rest/v1'` + checking for `'use client'` in the same file). So the anon grants appear
entirely unused — but revoking them platform-wide affects clients beyond this repo (WhatsApp agent,
social poster, other apps on this Supabase), so propose it with the evidence instead of doing it as a
drive-by.

## Test-authoring trap: assert on SQL, not on the comment prose

A migration that explains WHY in its header comments legitimately contains the words INSERT, DROP and
DELETE, and a `\bINSERT\b`-style "must stay additive" assertion then fails on the explanation. In
`tests/lesson-social-schema-parity.test.mjs` that surfaced as `lockdown contains /\bINSERT\b/i`
failing against a file whose only INSERT is in a sentence. Strip whole-line comments
(`line.trim().startsWith('--')`) before every keyword or identifier scan, and keep reading the raw text
only where comments are the point.

**`information_schema.schema_privileges` does not exist in PostgreSQL.** For a schema's ACL read
`SELECT nspname, nspacl FROM pg_namespace WHERE nspname = '…'`. Other catalog traps hit here:
`pg_class.reltuples` is **-1** for a never-analyzed table (it does not mean "unknown row count" in any
useful sense — `count(*)` is the only truth for a fresh table), and `pg_stat_user_tables.n_live_tup`
is stale-but-good-enough only for a populated table.

## Guardrails that apply here

- One instance serves **both** TantraStudio and `social_poster` (50 tables). Check whether a schema
  you are about to change is shared before acting.
- `auth.users` is shared by every environment pointing at this instance — schema separation does not
  separate identities.
- Production state is one row: `public.tantra_state`, id `production`. `pg_dump --table=public.tantra_state
  --data-only --column-inserts` is the whole backup; it is small enough to keep on the Mac (3.3 MB at
  authoring time, 2 rows). Capture `id, pg_column_size(body), updated_at` **before and after** any change —
  equal timestamps are the proof production was not written to.
- A `docker compose` recreate costs a few seconds of PostgREST unavailability behind kong. That is the
  one production-visible effect of a schema/PostgREST change; say so rather than claiming "zero downtime".

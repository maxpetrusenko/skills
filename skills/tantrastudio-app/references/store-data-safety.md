# Store data safety (tantra-studio)

## The data-loss bug (found + fixed 2026-09-10)

`Store.ensureLoaded()` swallowed a failed Supabase load into `null`, then fell through to
`normalizeData(seedData())` — an EMPTY store — and called `this.save()`.

Why that was catastrophic rather than merely wrong:

1. `loadSupabaseState()` THROWS on any non-ok HTTP/network error, and the caller wrapped it in
   `.catch(... => null)` — so "Supabase is down" became indistinguishable from "no state yet".
2. A freshly created container has NO local `data/tantra-store.json` (the Coolify app mounts no
   volume), so the `existsSync(this.file)` fallback also had nothing to fall back to.
3. `save()` persists to Supabase — so boot seeded an empty store and immediately wrote that empty
   state over production.

Net effect: **every deploy was one Supabase blip away from wiping all clients, messages, threads
and enrolments.** It only survived because no outage happened to coincide with a deploy.

### The fix

- The remote load retries 3x with backoff (a short blip should not be fatal).
- If a configured remote STILL cannot be read, it throws
  `remote_state_unavailable_refusing_to_overwrite`.
- The healthcheck therefore fails, Coolify keeps the previous container serving, and the deploy
  fails instead of the data dying.

A transient outage must cost a failed deploy, never live data. Preserve this guard when touching
store boot logic.

## How to test it (mock backend)

Instantiate `Store` with a temp `DATA_FILE`, point `TANTRA_STUDIO_SUPABASE_URL` at a local
`node:http` server that returns 500 on GET and counts POSTs, then assert:

- `ensureLoaded()` throws
- save/overwrite attempts == 0
- load attempts == 3 (the retries)

Run the script from INSIDE the repo so relative ESM imports (`./src/store.js`) resolve.

```js
import http from 'node:http';
let saves = 0, loads = 0;
const server = http.createServer((req, res) => {
  if (req.method === 'POST') { saves += 1; res.writeHead(201); return res.end('{}'); }
  loads += 1; res.writeHead(500); res.end('simulated outage');
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
process.env.TANTRA_STUDIO_SUPABASE_URL = `http://127.0.0.1:${server.address().port}`;
process.env.TANTRA_STUDIO_SUPABASE_SERVICE_ROLE_KEY = 'dummy';
process.env.TANTRA_STUDIO_DATA_FILE = '/tmp/x/nonexistent.json';
delete process.env.TANTRA_STUDIO_DATABASE_URL;
const { Store } = await import('./src/store.js');
try { await new Store(process.env.TANTRA_STUDIO_DATA_FILE).ensureLoaded(); } catch (e) { /* expected */ }
```

## Env name resolution

`src/config.js` resolves every var as `TANTRA_STUDIO_<KEY>` first, then bare `<KEY>`. The live
container uses the prefixed form (e.g. `TANTRA_STUDIO_SUPABASE_URL`), so grepping for the bare name
will find nothing — check `env()` before concluding a var is unset.

## Source of truth

`tantra_state` (id `production`) in Supabase is authoritative; the container's local
`data/tantra-store.json` is a mirror, written on each save because `postgresStateEnabled()` is
false. There is no volume, so the mirror dies with the container — which is fine only because
Supabase is the real store. It is NOT a backup: see the scheduled R2 backup job.

## The Postgres entity tables are a PROJECTION — never write them with SQL

When `DATABASE_URL` is configured the state lives in the Drizzle row tables
(`tantra_practitioners`, `tantra_clients`, `app_memberships`, ...), and
`savePostgresState(data)` runs, on EVERY save, inside one transaction:

1. `delete` every row for the configured `(app_key, tenant_id)` in `deleteOrder`, then
2. `insert` the rows rebuilt from the state in `insertOrder`.

Every entity table is in BOTH orders, `app_memberships` included. So the tables are a projection of
the state blob, not an independent store: a row you `INSERT` with `psql` is erased by the next save,
and a row you `DELETE` with `psql` reappears. Two consequences that cost real time if missed:

- **A one-off production fix belongs in the Store, not in psql.** Write it as a
  `scripts/*.mjs` that loads through `Store.ensureLoaded()`, mutates via the store's own methods,
  and `await store.flush()` — that persists to Postgres when `postgresStateEnabled()` and to the
  remote/local JSON otherwise. Dry-run by default, `--apply` to write, idempotent, and skip rows
  that cannot satisfy the target's key constraints.
- **A SQL-level assertion proves nothing about the served state.** Verifying "the row exists" in
  psql says nothing about the next save, and a table that looks empty may be refilled seconds later.

### Backfilling before a new row becomes load-bearing

When protected access starts requiring a ROW rather than a column (a membership, a grant, a scope
row), measure both sides in production BEFORE shipping, in this order:

```sql
select count(*) from tantra_practitioners;
select count(*) from tantra_practitioners where coalesce(user_id,'') <> '';
select count(*) from app_memberships;
```

A mismatch between "rows that can satisfy the new key" and "rows in the new table" is a lockout for
every affected user, and no unit test will catch it because the fixtures create their own rows.
Measured here: 16 practitioners, 16 with a `user_id`, 0 membership rows. Then: backfill through the
Store, confirm the count, and only then apply the Drizzle migration — whose constraints are
deliberately added `NOT VALID` so they can be validated after the backfill is reviewed. Do not reach
for the compatibility flag (`AUTH_LEGACY_EMAIL_COMPATIBILITY=true`) instead: it restores the
email-keyed path the change exists to remove.

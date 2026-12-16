# Locking down a self-hosted Supabase schema that was never locked down

When a self-hosted Supabase instance is reached by hand-applied SQL (no drizzle ledger), the `public` schema carries a DEFAULT ACL that grants ALL on every newly created table to `anon` and `authenticated`, and PostgREST serves `public`. A migration that only creates tables therefore publishes them to the internet read AND write through the anon key. This is not theoretical: measured on Tantra's `max-vps` instance, `tantra_clients` and `tantra_messages` answered an anonymous REST GET with `206` until a revoke was applied.

## Prove exposure before and after, never by reasoning

An anon write that fails on a constraint has already passed authorization — the giveaway is the error code:

```sh
# 23502 (not-null violation) = authorization passed, only the row shape stopped it
# 42501 (permission denied)  = the revoke is working
ANON=$(curl -s https://app.tantrastudio.app/api/public-config | python3 -c 'import json,sys;print(json.load(sys.stdin)["supabaseAnonKey"])')
REST=$(curl -s https://app.tantrastudio.app/api/public-config | python3 -c 'import json,sys;print(json.load(sys.stdin)["supabaseUrl"])')
curl -s -o /dev/null -w '%{http_code}\n' -H "apikey: $ANON" -H "Authorization: Bearer $ANON" \
  -H 'Prefer: count=exact' "$REST/rest/v1/tantra_clients?select=id&limit=1"
```

The app's own public config endpoint hands you both values, so no secret handling is needed to run the probe.

## The lockdown migration, and the two traps that make it silently fail

1. **Ownership.** On this instance 12 of 22 public tables are owned by `supabase_admin` and 10 by `postgres`. A `REVOKE` run by a role that does not own the table is a SILENT no-op (a warning, not an error) and `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` raises `must be owner of table`. Apply as `supabase_admin`:

```sh
# there is no supabase_admin OS account in the container — keep -u postgres
ssh max-vps "docker exec -i -u postgres supabase-db psql -U supabase_admin -d postgres \
  -v ON_ERROR_STOP=1 --single-transaction -f -" < drizzle/0005_public_schema_lockdown.sql
```

2. **Roles that only exist on Supabase.** `anon` and `authenticated` do not exist on a plain Postgres (local dev, CI container), and naming a missing role in `REVOKE` raises 42704. drizzle applies every pending migration in ONE transaction, so one unguarded `REVOKE` rolls back the entire chain. Measured on a clean cluster: the chain left the database with **0 tables**. Guard it, and keep the `PUBLIC` revoke outside the guard because `PUBLIC` always exists:

```sql
DO $$ BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname IN ('anon','authenticated')) THEN
    REVOKE ALL ON TABLE "a", "b" FROM anon, authenticated;
  END IF;
END $$;
REVOKE ALL ON TABLE "a", "b" FROM PUBLIC;
```

**Enabling RLS is riskier than revoking.** RLS with no policies is default-deny for every role that neither owns the table nor has `BYPASSRLS`, and the failure is silent — the app reads zero rows instead of erroring. `has_table_privilege('service_role', ...)` still returns true in that state, so it is not a valid precondition check. Assert `rolbypassrls` (or ownership) for the role the REST path authenticates as, and check `relforcerowsecurity` is false:

```sql
SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity, c.relacl,
       pg_get_userbyid(c.relowner) AS owner
  FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'public' AND c.relkind = 'r' ORDER BY c.relname;
```

## Verification that can actually go red

`information_schema.role_table_grants` is visibility-dependent: connected as a role with no privileges it reports **0 rows** for a wide-open table, so a check built on it passes for the wrong reason. Use `has_table_privilege` / `has_any_column_privilege`, which are role-independent, plus `aclexplode` for `PUBLIC` (grantee oid 0). A copy-paste gate covering these invariants lives in the TantraStudio repo at `.github/scripts/lesson-social-schema-assert.sql`, and the connection form that runs it where the database is:

```sh
ssh max-vps "docker exec -i -u postgres supabase-db psql -U postgres -d postgres \
  -v ON_ERROR_STOP=1 -f -" < .github/scripts/lesson-social-schema-assert.sql
```

The DB port is not reachable from CI builders (tested: connection refused), so a live schema check has to run on the host that owns the database or through an SSH tunnel, not from a generic GitHub runner.

## Connecting to the database

- Through the pooler (supavisor): the user must be tenant-qualified, e.g. `postgres.<tenant>` on the pooler's port.
- Directly to the `supabase-db` container's 5432: the user is plain `postgres`; the tenant-qualified form fails with `FATAL: password authentication failed`.
- The container publishes no host port; get its address with `docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' supabase-db` and tunnel to that, not to a port that happens to be published (15432 is the pooler, not the database).

## Before you point the app at the relational tables

Enabling `DATABASE_URL` on a self-hosted Supabase app is not a safe no-op: the relational tables may hold old fixture rows. On Tantra, the tables held an April fixture set (25 clients, 250 messages) while the live app served 876 clients from the JSON state blob, and the store prefers relational state — so flipping the variable would have booted production on the fixture data and then overwritten the scoped rows. Count real rows with `SELECT count(*)`, never `pg_stat_user_tables.n_live_tup` (a planner estimate that reads 0 on never-analyzed tables).

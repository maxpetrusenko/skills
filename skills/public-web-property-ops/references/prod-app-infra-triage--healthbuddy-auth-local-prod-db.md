# HealthBuddy local prod-data auth implementation notes

Use this as a compact reference for similar Next.js + Coolify Postgres + self-hosted Supabase Auth work.

## Situation

- Local app had empty `DATABASE_URL`, fake cookie auth, and demo unlock routes.
- Prod app on Contabo/Coolify used standalone Postgres, while a separate self-hosted Supabase stack existed on the same host.
- User explicitly wanted local `.env` populated because current prod data was test data, with intent to swap later.
- Desired UX/auth split:
  - Landing hero CTA: Login when signed out, Dashboard when signed in.
  - Admin sees all data and dataset review.
  - Patient sees only their own dashboard/data.
  - Auth via magic link + Google, similar to social-poster app.

## Durable implementation pattern

1. First distinguish Supabase presence from usage.
   - Supabase containers/gateway existing does not mean app auth or DB is wired to Supabase.
   - Check app dependencies/env/callback routes separately.

2. For temporary local-prod DB testing:
   - Use SSH tunnel to the DB container/private Docker IP.
   - Put `DATABASE_URL` in gitignored `.env` only after explicit user approval.
   - Never print the raw URL.
   - URL-encode username/password when writing a Postgres URL.
   - If `ssh -L <port>:<container-name>:5432` connects then drops, inspect the Docker network IP and tunnel to that private IP instead.

3. For Supabase Auth in a Next App Router app:
   - Add `@supabase/ssr` + `@supabase/supabase-js`.
   - Create `lib/supabase/config.ts`, `server.ts`, `browser.ts`.
   - Use `createServerClient` with cookie `getAll/setAll` in server routes/components.
   - In callbacks, exchange `code` for session, then resolve app role from local DB/account mapping before allowing redirect.
   - In login route, send Supabase OTP magic links and optionally generate a local preview link with service-role key only when a dev flag permits it.

4. Role mapping without a full new table can be staged as:
   - admin: email in `AUTH_ADMIN_EMAILS`.
   - provider: email matches `providers.email`.
   - patient: email matches `patient_identity_profiles.email`.
   - Later replace with `user_accounts(auth_user_id,email,role,provider_id,patient_id)` for durability.

5. Authorization must be layered:
   - Middleware: coarse authenticated-session presence.
   - Layout/pages: role redirects.
   - Server actions: re-check role before writes.
   - UI: hide admin nav for non-admin, but never rely on hiding alone.

6. Patient dashboard can share `/dashboard` if needed, but render a separate patient-only surface when `session.role === 'patient'` and only query `session.patientId`.

7. Before relying on a local role mapping table against prod/test data, verify the target DB has the migration applied.
   - Code and local tests can pass while prod DB lacks a new table such as `patient_identity_profiles`.
   - Use `information_schema.tables` checks before final smoke tests.
   - If the migration is idempotent (`CREATE TABLE IF NOT EXISTS`, guarded constraints/indexes) and the user has approved prod/test DB writes, apply that single migration with `psql -v ON_ERROR_STOP=1 -f ...`, then re-check table presence and aggregate counts.

## Pitfalls encountered

- A fake login action that sets both provider and patient cookies is a major red flag once real data is connected.
- Biome may fail tests through lint snapshots after functional tests/build pass; run format/check before final verification.
- Biome in this repo dislikes `forEach` in cookie setters; use `for...of` in Supabase cookie adapters.
- Full builds can leave `.next` artifacts; on nearly-full disks, delete `.next` before repeating build/test loops.

## Verification sequence

After implementation:

```bash
pnpm exec biome check --write app lib components tests middleware.ts .env.example package.json pnpm-lock.yaml
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

Manual local check:

```bash
ssh -N -L 15433:<db-private-docker-ip>:5432 contabo
pnpm dev
# open /login, request magic link, use preview link only in local/dev
```

Expected behavior:

- `/` shows Login if signed out and Dashboard if signed in.
- `/admin/dataset` requires admin at page/action level.
- `/patients` requires provider/admin; provider queries are provider-scoped.
- `/patients/[id]` allows admin/provider and only the matching patient user.
- `/dashboard` renders provider queue for admin/provider and patient-only summary for patient.

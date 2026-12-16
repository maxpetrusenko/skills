# Absorbed skill: prod-app-infra-triage

Original active skill package: `devops/prod-app-infra-triage`. Archived package will be under `.archive/umbrella-pass-20260604-163916/devops/prod-app-infra-triage`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `prod-app-infra-triage--` prefix when present.

Support files re-homed:
- `references/prod-app-infra-triage--replit-express-contabo-deploy-preflight.md`
- `references/prod-app-infra-triage--ai-booking-signal-hardening.md`
- `references/prod-app-infra-triage--cloudflare-pages-manual-deploy-and-verification.md`
- `references/prod-app-infra-triage--healthbuddy-contabo-supabase.md`
- `references/prod-app-infra-triage--healthbuddy-auth-local-prod-db.md`
- `templates/prod-app-infra-triage--replit-express-vite.Dockerfile`

---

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
   - `package.json` for dependencies.
   - `.env.example` for intended env shape.
   - actual `.env*` only with secret-safe redaction.
   - auth/session files, middleware, route groups, DB client, schema.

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

## Cloudflare Pages Manual Deploy Pattern

When asked to publish a site immediately on Cloudflare Pages, do not stop at `git push`. Verify, build, deploy, then fetch the custom domain. For Next.js-on-Pages use `npm run verify:predeploy`, `npm run pages:build`, then `wrangler pages deploy .vercel/output/static` with explicit `CLOUDFLARE_ACCOUNT_ID`, `--project-name`, commit hash, and commit message. For standalone static Pages projects, first run `wrangler pages deployment list --project-name=<project>`: if the production branch is `production`, deploying `--branch=main` only creates a preview and the custom domain keeps serving old content.

For content-risk hardening (immigration/legal/reputation/privacy posture), verify rendered public URLs against both visible copy and JSON-LD/schema triggers. Scan custom domains, not just preview URLs, for location, pricing, booking, LocalBusiness/ProfessionalService, address, and priceRange residues. If the public wording/schema/AI-concierge risk is central rather than incidental to deployment wiring, load `public-website-risk-operations` as the umbrella. See `references/prod-app-infra-triage--cloudflare-pages-manual-deploy-and-verification.md` for commands and a reusable probe.

When a site concierge or AI agent invents appointment slots, treat it as a machine-readable affordance bug, not just a copy bug. Remove or disable `ScheduleAction`/`Reservation` schema, booking-oriented WhatsApp templates, calendar tool blocks, and prompt language that mentions openings/holds/bookable times. Verify source, built output, live HTML, and the live concierge API with a booking-intent prompt. For the full content-risk workflow, use `public-website-risk-operations`; for deploy-specific probes, see `references/prod-app-infra-triage--ai-booking-signal-hardening.md`.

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

See `references/prod-app-infra-triage--healthbuddy-auth-local-prod-db.md` for a concrete role-auth plus local-prod-DB implementation pitfall log.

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

See `references/prod-app-infra-triage--healthbuddy-contabo-supabase.md` for a concrete Contabo/Coolify/Supabase triage example.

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

- Printing raw DATABASE_URL, JWT secrets, OAuth client secrets, API keys, or DB passwords.
- Treating a public Supabase gateway returning 401 as failure. For protected endpoints, 401 can prove the gateway is alive.
- Assuming Supabase Auth is in use because Supabase containers exist.
- Copying prod credentials into committed `.env` files.
- Running migrations or seed scripts against prod while “just checking.”
- Letting demo auth survive while giving local/prod access to real patient/capture data.
- Hiding admin navigation only in UI while routes/actions remain ungated.

## Verification Checklist

- [ ] Local env/dependencies inspected with secrets redacted.
- [ ] Prod app health checked externally.
- [ ] Host/container map inspected.
- [ ] App container env inspected with secrets redacted.
- [ ] DB identity/table counts verified by aggregate SQL only.
- [ ] Target DB schema contains tables required by the new code paths; idempotent migrations applied only with explicit user intent.
- [ ] Supabase existence separated from Supabase usage.
- [ ] Any local-to-prod recommendation includes tunnel/read-only/no-commit rails.
- [ ] Auth/view split findings name exact files/routes when available.

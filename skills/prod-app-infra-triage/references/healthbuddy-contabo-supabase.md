# HealthBuddy Contabo/Coolify/Supabase triage example

Date: 2026-05-12
Repo: `/Users/maxpetrusenko/Desktop/Projects/HealthBuddy`
Host: `contabo`

## User question

Can the local dataset review connect to prod for now, and do we have Supabase on Contabo for magic link + Google auth?

## Useful probes

Local repo/env, redacted:

```bash
python3 - <<'PY'
from pathlib import Path
for p in ['.env','.env.local']:
    print(f'--- {p} ---')
    if not Path(p).exists():
        print('missing')
        continue
    for line in Path(p).read_text().splitlines():
        if not line.strip() or line.strip().startswith('#') or '=' not in line:
            continue
        key, val = line.split('=', 1)
        if any(tok in key.lower() for tok in ['url','supabase','database','auth','google','magic','session','demo']):
            print(f'{key}=<set>' if val.strip() else f'{key}=<empty>')
PY
```

Host/container map:

```bash
ssh -o ConnectTimeout=8 contabo 'hostname; docker ps --format "{{.Names}}\t{{.Image}}\t{{.Ports}}"'
```

App container labels/env:

```bash
ssh contabo 'docker inspect <healthbuddy-app> --format "name={{.Name}} image={{.Config.Image}} labels={{json .Config.Labels}}" | head -c 4000'
ssh contabo 'docker exec <healthbuddy-app> sh -lc '\''env | grep -E "^(DATABASE_URL|NEXT_PUBLIC_SUPABASE|SUPABASE|APP_BASE_URL|DEMO_UNLOCK_ROUTES|NODE_ENV|AUTH|GOOGLE|MAGIC|SESSION)" | sed -E "s#(DATABASE_URL=).*#\\1<set>#; s#(.*(KEY|SECRET|TOKEN|PASSWORD|CLIENT_SECRET).*=).*#\\1<set>#"'\'''
```

Safe DB aggregate check:

```bash
ssh contabo 'docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" <healthbuddy-postgres> psql -U healthbuddy -d healthbuddy -Atc "select current_database(), current_user; select count(*) from information_schema.tables where table_schema='\''public'\''; select count(*) from patients; select count(*) from captures; select count(*) from dataset_reviews;"'
```

Endpoint check:

```bash
curl -I -sS https://supabase.maxpetrusenko.com/auth/v1/health https://healthbuddy.maxpetrusenko.com/api/health
curl -sS https://healthbuddy.maxpetrusenko.com/api/health
```

## Findings from this session

- HealthBuddy production is live at `https://healthbuddy.maxpetrusenko.com` and `/api/health` returned OK.
- HealthBuddy runs in Coolify on Contabo from image `localhost:5000/healthbuddy-web:...`.
- HealthBuddy production app had `DATABASE_URL`, `AUTH_SECRET`, `APP_BASE_URL=https://healthbuddy.maxpetrusenko.com`, `NODE_ENV=production`, `DEMO_UNLOCK_ROUTES=false`.
- HealthBuddy production database is a standalone Coolify Postgres container for project `healthbuddy`, resource `healthbuddy-postgres`.
- Aggregate prod DB counts at the time: 18 public tables, 3 patients, 27 captures, 0 dataset_reviews.
- Self-hosted Supabase exists on the same Contabo host: `supabase-db`, `supabase-auth`, `supabase-kong`, `supabase-studio`, `supabase-storage`, `supabase-rest`, `supabase-realtime`, `supabase-pooler`, etc.
- Supabase public gateway existed at `https://supabase.maxpetrusenko.com`; `/auth/v1/health` returned 401 with `www-authenticate: Key`, which still proves the gateway is alive/protected.
- HealthBuddy was not wired to Supabase yet: no `@supabase/supabase-js` dependency, no `NEXT_PUBLIC_SUPABASE_*` app env observed, and auth code used local placeholder cookies.
- `app/login/actions.ts` granted both provider and patient cookies and redirected to `/dashboard`, so auth was a demo stub, not real magic-link auth.

## Call made

Local dataset review may point at prod temporarily because prod has the capture source of truth, but only with safety rails:

- use SSH tunnel or private route, not public DB exposure
- prefer read-only DB user unless intentionally writing dataset_review labels
- do not commit prod DATABASE_URL into `.env`
- avoid migrations, seed scripts, or tests against prod
- replace fake cookie auth before expanding access

## Architecture recommendation

Use Supabase Auth for magic link + Google OAuth, but keep HealthBuddy product data in the current HealthBuddy Postgres until there is a deliberate migration.

Add local app authorization mapping, e.g. `user_accounts`:

```text
id uuid
auth_user_id uuid
email text unique
role text: admin | provider | patient
provider_id uuid nullable
patient_id uuid nullable
created_at timestamp
last_login_at timestamp
```

Route semantics:

- admin: `/admin/dataset` plus provider views
- provider: `/dashboard`, `/patients`, patient detail
- patient: `/consent`, `/capture`

Admin navigation must be route/action-gated, not only hidden in the sidebar.

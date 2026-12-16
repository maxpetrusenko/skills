---
name: public-web-property-ops
description: "Use when auditing, deploying, or risk-hardening a public website/web app across source code, production infrastructure, metadata/schema, AI assistants, auth/data wiring, and live-domain verification. Umbrella for production app infra triage and location-sensitive service website cleanup."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [devops, deployment, public-web, website-audit, production-triage, schema, compliance, auth, cloudflare, coolify]
    related_skills: [setup-deploy, systematic-debugging, codebase-inspection, cso]
---

# Public Web Property Operations

## Overview

Use this umbrella when Max asks about a live or soon-to-live public web property and the work crosses more than one layer: source code, production host, database/auth wiring, public copy, metadata, schema, redirects, AI concierge behavior, deployment cache, or search/LLM crawler surface.

The governing idea: a public site is not “fixed” when the source diff looks right. Verify the public custom domain, the generated output, machine-readable metadata, runtime services, and any assistant/API surfaces that can keep stale or risky claims alive.

This skill absorbs two recurring classes:

- **Production app infrastructure triage**: prove how a deployed app is wired across repo env, containers, databases, auth providers, health endpoints, and local-to-prod access.
- **Location-sensitive service website audit**: remove or soften public local-service signals that create immigration, licensing, safety, reputation, or regulatory exposure while preserving legitimate professional identity and search equity.

## When to Use

Use when the user asks to:

- verify what a deployed web app is actually using in production;
- check Coolify/Contabo/Docker/Cloudflare/Vercel/Pages wiring;
- answer “can local point at prod for now?” or “is Supabase actually wired?”;
- deploy a site and prove the custom domain updated;
- remove risky city/country/service/booking/pricing/schema signals from a public website;
- refactor a service site from “book local paid service” to “professional reputation / private inquiry”;
- audit AI concierge, WhatsApp templates, JSON-LD, sitemap, robots, `.ai.txt`, `llms.txt`, or hidden static files for stale claims;
- preserve SEO while retiring risky pages or redirecting legacy local-service URLs.

Do not use this for generic local-only UI edits with no live/public surface, or for package-manager malware incidents; use the dedicated security/supply-chain skills for those.

## Operating Posture

- Be evidence-driven and secret-safe. Map what exists before changing it.
- Separate source truth, generated output, production runtime, public custom domain, and search/crawler residue.
- Preserve legitimate reputation and product behavior; remove only the risky or false public signal.
- Treat AI assistants, structured data, and prefilled messaging links as first-class public surfaces.
- Never print raw secrets, full IDs, medical/personal rows, DB passwords, JWTs, OAuth client secrets, or private transcripts.
- Before account creation, submission, production writes, migrations, or credential changes, verify exact scope and get explicit user approval.

## Standard Workflow

### 1. Define the question and risk surface

Classify the request:

- **Infra/data/auth wiring**: app URL, host, DB, auth provider, env, health, local/prod split.
- **Public-claim/risk hardening**: location, availability, booking, pricing, schema, AI prompt/tool behavior, SEO legacy pages.
- **Deploy verification**: build/deploy commands, production branch, custom domain, cache/redirect status.
- **Mixed**: most real public web tasks are mixed; run both source and live checks.

Name the exact public domains, risky terms, expected production branch, and any must-not-change claims.

### 2. Inspect source and generated output first

Check repo shape before touching production:

- `package.json`, framework config, build/deploy scripts.
- `.env.example` and actual `.env*` with redaction only.
- route tree, middleware, auth/session files, DB clients, schema/migrations.
- metadata, JSON-LD/schema helpers, OpenGraph/Twitter card code.
- AI concierge/server prompts, tools, calendar/booking APIs, WhatsApp/SMS templates.
- static output or legacy root HTML siblings outside the app directory.

Run source searches for both visible and machine-readable signals:

```bash
rg -n "Bali|Ubud|Fort Lauderdale|near me|in-person|book|booking|available|same-day|price|priceRange|LocalBusiness|ProfessionalService|Service|Offer|areaServed|addressLocality|geo|ScheduleAction|Reservation" .
```

Adapt needles to the jurisdiction/service/product. Include route names, CSS class names, JS function names, static mirrors, and generated directories when relevant.

### 3. Verify production from outside

Use external checks against the live URL/custom domain, not only preview URLs:

```bash
curl -I https://example.com
curl -sS https://example.com | head -c 4000
curl -sS https://example.com/sitemap.xml | head -c 4000
```

For deployed apps, check health/auth endpoints and status bodies. For content-risk cleanup, scan live HTML and JSON-LD for risky terms.

### 4. Inspect host/runtime wiring when needed

For Coolify/Docker/Contabo-style hosts:

```bash
ssh <host> 'hostname; docker ps --format "{{.Names}}\t{{.Image}}\t{{.Ports}}"'
ssh <host> 'docker inspect <container> --format "name={{.Name}} image={{.Config.Image}} labels={{json .Config.Labels}}" | head -c 4000'
```

Inspect running app env with redaction:

```bash
ssh <host> 'docker exec <app-container> sh -lc '\''env | grep -E "^(DATABASE_URL|NEXT_PUBLIC_SUPABASE|SUPABASE|APP_BASE_URL|DEMO_UNLOCK_ROUTES|NODE_ENV|AUTH|GOOGLE|MAGIC|SESSION)" | sed -E "s#(DATABASE_URL=).*#\\1<set>#; s#(.*(KEY|SECRET|TOKEN|PASSWORD|CLIENT_SECRET).*=).*#\\1<set>#"'\'''
```

Verify DB identity and schema with aggregate/read-only SQL only:

```bash
ssh <host> 'docker exec -e PGPASSWORD="$POSTGRES_PASSWORD" <db-container> psql -U <user> -d <db> -Atc "select current_database(), current_user; select count(*) from information_schema.tables where table_schema='\''public'\'';"'
```

Report Supabase/managed-provider findings separately:

- provider stack exists;
- public gateway responds;
- app dependencies/env/callback routes are wired;
- app data actually points to that provider.

Do not infer provider usage from containers existing on the host.

### 5. Apply the appropriate fix lane

#### Production wiring lane

- Prefer read-only checks first.
- If local must temporarily connect to prod, use SSH tunnels/private routes, one-off shell env, read-only users where possible, and never public DB exposure.
- Apply migrations only when explicit user intent is present and after target table/schema checks.
- Preserve dirty local work; use temp clones for invasive changes.

#### Public-claim / location-risk lane

- Preserve professional identity; remove risky local-commercial footprint.
- Reframe availability accurately: “by request,” “text for availability,” “private practice,” “online/remote,” “start an inquiry,” or “not currently accepting local bookings” when true.
- Remove jurisdiction + service-availability combinations.
- Replace booking/reservation promises with inquiry/handoff flows.
- Prefer `WebPage`/`Person`/`Organization`-centric schema unless local business posture is intentional.
- Redirect risky legacy pages to safe canonical pages and remove them from sitemap/crawl guidance.
- Avoid defensive or suspicious disclaimers unless the user explicitly wants them; polished boundary language is usually better.

#### AI concierge / messaging lane

If a site assistant invents appointment slots or preserves booking posture, treat it as a machine-readable affordance bug. Remove or disable:

- `ScheduleAction`, `Reservation`, calendar-slot tools, booking-oriented tools;
- prompt language mentioning openings, holds, packages, studio visits, exact local availability;
- WhatsApp/SMS prefilled text like “book my [location] session.”

Use deterministic intake + human handoff: collect location/timing/intention/expectations, clarify no booking is confirmed, then hand off.

#### Deploy lane

Do not stop at `git push`. Verify build, deploy target, production branch, and custom domain.

For Cloudflare Pages:

- run project-specific predeploy checks;
- build Pages output;
- inspect the project’s production branch before deploying;
- deploy to the actual production branch;
- fetch the custom domain and scan it, not just the preview URL.

See the copied references for detailed commands and probes.

### 6. Verify across every public layer

Minimum verification checklist by class:

- source search clean for intended risk terms;
- build/test passes or failures are explicitly scoped;
- generated output/static mirrors clean;
- live custom domain returns expected content;
- JSON-LD/schema no longer emits risky local-service/booking signals;
- sitemap/robots/llms/ai crawl files do not list retired risky pages;
- legacy URLs redirect to safe canonical pages;
- AI concierge/API responds with inquiry/handoff posture, not appointment slots;
- app health/auth/data endpoints map to the intended provider/container/DB;
- DB checks are aggregate/read-only unless approved otherwise.

## Secret-Safe Local Env Shape Probe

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
        if any(tok in low for tok in ['url','database','supabase','auth','google','magic','session','demo','cloudflare','pages']):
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

## Output Shape

Keep reports short and operator-friendly:

```text
Verified state:
- Source/build: ...
- Live domain: ...
- Runtime/DB/auth: ...
- Public-risk surface: ...
- AI/schema/crawl: ...

Call:
- Immediate yes/no or safe/unsafe judgement.
- Risk level and evidence.

Fix next:
1. ...
2. ...
3. ...
```

For deployments, include the live URL fetched after deploy. For compliance/risk cleanup, state what can lag externally: search snippets, third-party directories, social profiles, WhatsApp Business profiles, cached pages, and old LLM crawls.

## Common Pitfalls

- Verifying only source while production/custom domain is stale.
- Treating a preview URL as proof the public site changed.
- Printing raw env secrets or DB URLs.
- Assuming Supabase/another provider is used because containers exist.
- Leaving `LocalBusiness`/`ProfessionalService` schema after visible copy cleanup.
- Leaving an AI concierge or WhatsApp template as a hidden booking surface.
- Overcorrecting reputation pages into defensive legal disclaimers.
- Forgetting static mirrors, generated output, sitemap, robots, `llms.txt`, `.ai.txt`, and old route redirects.
- Running migrations/seed scripts against prod while “just checking.”
- Copying prod credentials into committed env files.
- Declaring SEO fixed immediately; snippets can lag until recrawl/removal.

## References

Production wiring and deploy examples copied from the absorbed production triage skill:

- `references/healthbuddy-contabo-supabase.md`
- `references/healthbuddy-auth-local-prod-db.md`
- `references/replit-express-contabo-deploy-preflight.md`
- `references/cloudflare-pages-manual-deploy-and-verification.md`
- `references/cloudflare-pages-implicit-fallback-class5.md` — AEO failure class 5: 200 HTML returned for `/robots.txt`/`/sitemap.xml`/`/llms.txt` when no `_redirects`/`_headers` and no real discovery files exist; 3-file fix recipe + probe.
- `references/ai-booking-signal-hardening.md`

Location-sensitive public claim hardening examples copied from the absorbed website-audit skill:

- `references/bali-tantra-footprint-2026-05.md`
- `references/defensive-language-softening.md`
- `references/service-page-to-practice-inquiry-refactor.md`
- `references/intake-handoff-concierge-pattern.md`
- `references/professional-availability-postures.md`

## Verification Checklist

- [ ] Source, generated output, and live custom domain checked separately.
- [ ] Runtime/env/container/DB/auth checks redacted secrets.
- [ ] Provider existence separated from provider usage.
- [ ] Public-risk terms, schema, crawl files, redirects, and static mirrors scanned.
- [ ] AI concierge/messaging flows verified if present.
- [ ] Any production write/migration/submission had explicit approval.
- [ ] Final answer names exact evidence, live URLs, residual risks, and next actions.

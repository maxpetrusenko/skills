# Course Magic-Link Access — Slice 1 (2026-09-07) — BUILT, SHIPPED, VERIFIED LIVE

## Auth model
App runs **self-hosted Supabase Auth on Contabo** (container `supabase-auth`, image `supabase/gotrue`), NOT Supabase Cloud. `src/config.js` reads `TANTRA_STUDIO_<KEY>` or plain `<KEY>`.

**Magic-link email DELIVERS.** Inspected the running auth container:
- `GOTRUE_SMTP_HOST=smtp.resend.com`, `GOTRUE_SMTP_PORT=465`, `GOTRUE_SMTP_USER=resend`, `GOTRUE_SMTP_ADMIN_EMAIL=studio@maxpetrusenko.com`
- `GOTRUE_EXTERNAL_EMAIL_ENABLED=true`, `GOTRUE_DISABLE_SIGNUP=false`, `GOTRUE_MAILER_AUTOCONFIRM=false`
- So `/auth/v1/otp` (magic link / sign-in OTP) with `create_user:true` works. No extra email vendor needed.

**IMPORTANT — local `.env.local` is Doppler `dev`** and points at a DIFFERENT Supabase host that returns HTTP 403 code 1010 on EVERY `/auth/v1/*` endpoint (even `/auth/v1/settings`). That is a dev-config artifact, NOT prod. Send/verify against `https://app.tantrastudio.app`. Do NOT conclude "Supabase auth is broken" from the local 403 — it is the dev host, not the deployed app.

## Code (Slice 1)
- `src/auth-session.js` — added server-side `sendSupabaseMagicLink({supabaseUrl,supabaseServiceRoleKey,email,redirectTo,data,createUser})` → POSTs to `{supabaseUrl}/auth/v1/otp`. Pure (no `window`), safe from server.js.
- `src/seed.js` — added `enrollments: []`.
- `src/store.js` — new `enrollments` collection: `upsertEnrollment` (idempotent by email, preserves status), `findEnrollmentByEmail`, `listEnrollments`, `recordCourseProgress(email,moduleId,pct)` (auto-completes when every `courseModules()` id hits 100%), `courseModules()` (10-module source of truth, overridable via `meta.courseModules`). Also added `enrollments` to the `normalizeData` collection-keys array.
- `src/auth-me.js` — `resolveAuthMe` returns `role:'member'` when a non-cancelled enrollment exists for the email.
- `server.js` — import `sendSupabaseMagicLink`; added to `publicPage()`: `/members`,`/checkout`,`/certificate`. New handlers: `POST /api/public/course/start` (validates email, always 200 on success to avoid enumeration, sends magic link), `GET /api/public/course/enroll` (resolves identity via `resolveAuthMe`, returns paid enrollment + modules), `POST /api/public/course/progress` (records per-module progress). Each public POST is wrapped in a dedicated per-IP `createInboundRateLimiter` (`courseEmailLimiter`, 8/60s) so magic-link / progress can't be spammed.
- `components/dashboard/app-frame.tsx` — added `/members`,`/checkout`,`/certificate` to `publicPaths` so AppFrame doesn't wrap them in the admin gate.
- `app/auth/callback/page.tsx` — `session.role === 'member'` routes to `/members`.
- `app/members/page.tsx` (server wrapper, `robots: index:false`) + `app/members/members-client.tsx` — magic-link email entry + course dashboard (module list, progress bars, mark-watched, sign-out, certificate link at 100%).

## Why endpoints live in server.js (not Next `app/api`)
Prod runs `node server.js`, and `server.js` intercepts `path.startsWith('/api/')` itself (line ~1519). Next `app/api/*` route handlers only run in pure `next start`. So public course endpoints go in `server.js` matching `/api/public/waitlist`.

## Local verification done
- store: create/find/progress/auto-complete/idempotent-upsert/cancelled — passed.
- server boots; `/members`=200; invalid email course/start=400; unauth enroll/progress=401. `supabaseAuth:true` in /api/status.
- Rate limiter fires: 9 rapid valid-format course/start calls → HTTP 429 on the 9th (limit 8).

## Deploy trigger for app changes, not site
`app/**, src/**, server.js, data/**` changes deploy via **fast-coolify-deploy.yml** (Coolify app `dj6dgxzvwuyn7e43shdtbu4m`), NOT publish-site.yml. Only `site/**` uses publish-site.yml (Cloudflare Pages).

## Stripe live setup (2026-09-07, account acct_1UD2CUGbJmbJHA26)
- **Keys** on Desktop file `~/Desktop/Stripe tantra studio live` (Publishable_key + Secret_key, both `sk_live`/`pk_live`). Loaded programmatically (never echo).
- **Product** `prod_VDVW1f0PTP8kYk` · **Price** `price_1UD4VSGbJmbJHA26YFCUf5ZV` = $199 one-time.
- **Coupons + live promo codes** (all `--live`, `--promotion.coupon <id> --promotion.type coupon`): LAUNCH100(100%)=TFHTIKl7, LAUNCH20(20%)=JGR1933j, LAUNCH50(50%)=VGLfpe1D, LAUNCH49($150 off→$49)=kfF8L7cP.
- **Webhook** `we_1UD4YWGbJmbJHA26mxdDBSJv` → `https://app.tantrastudio.app/webhooks/stripe`, events `checkout.session.completed`; secret only returned AT CREATION (retrieve hides it).
- **Env added to prod app** (POST create, 201): `TANTRA_STUDIO_STRIPE_SECRET_KEY`, `TANTRA_STUDIO_STRIPE_PUBLISHABLE_KEY`, `TANTRA_STUDIO_STRIPE_WEBHOOK_SECRET`, `TANTRA_STUDIO_STRIPE_COURSE_PRICE_ID`. config.js reads `TANTRA_STUDIO_STRIPE_*` first.
- **Pricing strategy** (websearch 2026-09-07): launch discount + anchoring is the play. $49 sits in the high-CVR band (<$50→3-5%); anchor to $199 list. Keep $49 time-limited (perpetual discounts train buyers to wait).
- **cli gotchas**: `stripe promotion_codes create` needs `--promotion.coupon` + `--promotion.type coupon` + `--live` (AFTER subcommand). `-d`/`--data stringArray` is the reliable fallback. `createCheckoutSession` in src/stripe.js has `allow_promotion_codes=true` (default) + optional `promotionCode`.
- **BLOCKING (sibling lane)**: `tests/browser/mobile-nav.spec.ts` fails in CI (`.nav-toggle` expected 1 got 0) — the sibling's `site/assets/chat.js` + hamburger nav commits (aa85712 R2 player, 10f5a2b, 16349e8...) trip it. Pre-existing (sibling's own 2 commits failed the same Fast Coolify gate before this push). NOT caused by the Slice-2 Stripe commit (touches only stripe.js + course pricing card). App deploy is held until this browser test clears.
- Canonical app host = `https://app.tantrastudio.app`. The old studio subdomain was a second binding on the same Coolify app; it was retired 2026-09-11 (NXDOMAIN) and must not be used.
- Prod `APP_URL` + `TANTRA_STUDIO_APP_URL` (production env scope) repointed → `https://app.tantrastudio.app`. config.js reads `TANTRA_STUDIO_<KEY>` first.
- **Updating Coolify env**: values are encrypted in the DB. Use the API `PATCH /api/v1/applications/{uuid}/envs` with body `{key, value}` — NOT `/envs/{env_uuid}` (404s), NOT `coolify app env update` over the tailnet (times out). Hit it from the HOST at `127.0.0.1:8000` with `Authorization: Bearer <CLI token>` (in `~/.config/coolify/config.json`, the `contabo-coolify` instance). Two env scopes exist; the `is_preview:false` one drives production.
- **The app's source of truth is the Supabase `tantra_state` table, id=`production`** (not a local file). ~697 KB. Snapshot command: `docker exec supabase-db psql -U postgres -d postgres -t -A -c "select body from tantra_state where id='production';"`. A validated local snapshot (171 clients/169 threads/651 messages/8 practitioners, etc.) is at `backups/tantra_state_production_20260907-095040.json` (git-ignored — `backups/` added to `.gitignore`; NEVER commit client data).
- **Domain redirect: moot.** The old studio subdomain was retired 2026-09-11 (NXDOMAIN) instead of redirected; no redirect is needed.

## Two host map (this is why a route 404s)
Two SEPARATE hosts serve different things. App routes (`/members`, `/auth/callback`, `/api/*`, `/checkout`, `/certificate`) live ONLY on the app host — the static site has none of them.
- **`tantrastudio.app`** = static marketing site (`site/`), Cloudflare Pages. Unknown routes serve its custom `site/404.html` ("That page drifted away"). `/members` here is a 404.
- **`app.tantrastudio.app`** = the app (Coolify + Next.js `node server.js`). `/members` = 200. This is the members/login/course host.
If Max reports a "drifted away" 404 on an app route, he hit `tantrastudio.app`, not `app.tantrastudio.app`. Point him at the app host.

## Read runtime env from the deployed app (Coolify)
Coolify injects env at runtime; values are encrypted at rest in its DB and are NOT on the Docker image. Two ways to read what prod actually has:
- **Runtime (best):** the container ID changes on every deploy, so never hardcode it — `docker ps` first, then read the process env: `CID=$(docker ps --format '{{.Names}}' | grep dj6dgx) && docker exec $CID sh -c 'env | grep -iE "^APP_URL="'`. This confirmed `APP_URL=https://app.tantrastudio.app`, so magic-link redirects resolve (not localhost).
- **From Coolify DB (app id, not container):** `AID=$(docker exec coolify-db psql -U coolify -t -c "select id from applications where uuid='…'" | tr -d '[:space:]')` then `select key from environment_variables where resourceable_id=$AID;` (note: `resourceable_type` is only `App\Models\App\…` — polymorphic, not a column you join on). Values come back Laravel-encrypted (`eyJpdi…`) — use the container route to see plaintext, or grep for key NAMES only.

## Supabase site_url must match the app host
For the OTP magic-link to resolve to the right place, the self-hosted Supabase Auth container's `GOTRUE_SITE_URL` must equal the app host. Confirmed: `GOTRUE_SITE_URL=https://app.tantrastudio.app` on `supabase-auth` (no restrictive `URI_WHITELIST`), so the redirect works. If redirects ever bounce, check `GOTRUE_SITE_URL` first.

## Coolify deploy is GATED and QUEUED — don't trust the first minutes
1. `fast-coolify-deploy.yml` runs gates FIRST (unit, typecheck, lint, e2e, browser) and ONLY calls Coolify if every gate passes. So "CI green" ≠ "deployed" — it means the deploy POST fired.
2. The deploy POST returns immediately with `{"deployments":[{"message":"Application tantra-studio deployment queued.","deployment_uuid":"..."}]}` — Coolify queues an async build, it does NOT wait for the roll.
3. **The roll takes 9–18 min** (Docker build + swap). During that window the OLD container keeps serving: a brand-new route (`/members`) returns **404**, and an existing-but-reworded endpoint may briefly return a stale body (e.g. `course/enroll` unauth served `not_found` before settling to `auth_required`).
4. **Verify the NEW build landed with a route that did not exist before** — `curl -s -o /dev/null -w "%{http_code}" https://app.tantrastudio.app/members` should return **200** *after* the roll, NOT immediately after the CI job passes. `/api/status ok:true` is health-only, not a build-version check.
5. Full prod smoke: `/members`=200; `course/start` bad email=400; `course/enroll` + `course/progress` unauth=401; `/api/status` ok + `supabaseAuth:true`.

## Shipping when the repo working tree is DIRTY with prior-session WIP
`tantraStudio` always has a large dirty tree (untracked `site/team/*`, `app/practitioner*`, `docs/`, scratch dirs). A normal `git rebase origin/main` in that tree FAILS: "cannot rebase: You have unstaged changes" AND "could not detach HEAD" from untracked files that collide with the incoming commit (e.g. untracked `site/team/*.html` collide with the remote commit that adds them). Do NOT touch/wip-clean the tree of files you don't own — ship from a clean worktree instead:
1. `git fetch origin main`; inspect what's behind: `git log --oneline HEAD..origin/main`.
2. Confirm no file overlap with your change (`git diff --name-only HEAD..origin/main | grep -E 'src/|server.js|app/'`).
3. `git worktree add /tmp/ts-course-deploy origin/main`, then in the worktree `git cherry-pick <your-commit>` (clean apply, no conflict when file sets are disjoint).
4. Verify in the worktree (node --check, files present), then `git push origin HEAD:main` from the worktree.
5. Clean up: `git worktree remove /tmp/ts-course-deploy --force`; sync your real local tree's `main` ref without checking it out / disturbing the dirty tree: `git update-ref refs/heads/main <origin-sha>` (does not touch working-tree files). Restore anything you stashed only if needed.

## Local test failures that DON'T block CI (verify the tracked set)
The dirty tree has untracked prior-session test files (`tests/team-pages.test.mjs`, `tests/practitioner-slice1*.test.js`, `tests/whatsapp-dialog-regressions.test.mjs`) that FAIL when run via `node --test $(find tests ...)`. CI checks out a **clean** `origin/main`, so those untracked tests don't run there. To know what CI actually gates on, run the TRACKED set only:
`git ls-tree -r --name-only origin/main tests/ | grep -E 'tests/[^/]+\.(test\.js|test\.mjs)$' | grep -v e2e` → feed to `node --test`. (This session: tracked set = 167/167 pass; the 16 failures were all untracked WIP tests.)

## Still to do
- Slice 2: Stripe Checkout + `/api/stripe/webhook` → `store.upsertEnrollment` + magic-link email on `checkout.session.completed`; `/checkout/success` page. **STRIPE env vars ARE on the app now** (confirmed via Coolify env API, 2026-09-09): `STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_COURSE_PRICE_ID` (+ `STRIPE_COURSE_PROMO_ID` for the launch anchor). The live checkout is working; full price/promo mechanics in `references/course-checkout.md`.
- Wire buy CTA on `site/sessions/tantra-online-course.html` to Stripe (still wa.me).
- **Magic-link SEND verified live (2026-09-07):** `POST /api/public/course/start` on `app.tantrastudio.app` with a format-valid email returns `{ok:true,sent:true}` (Supabase accepted + queued to Resend). AUTH_ALLOWED_EMAILS does NOT gate members (it gates admin/practitioner); members just need a Supabase identity + paid enrollment.
- Certificate (Slice 4) not built.

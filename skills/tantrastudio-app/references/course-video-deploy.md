# Course video delivery + course checkout + deploy (verified 2026-09-09)

## Brand / domains
- The Coolify app `tantra-studio` (uuid `dj6dgxzvwuyn7e43shdtbu4m`) serves the single brand host `app.tantrastudio.app`.
- The old studio subdomain is RETIRED (2026-09-11, NXDOMAIN) (Zero-Trace: the Tantra brand must not resolve on a maxpetrusenko.com host). KEEP `supabase.maxpetrusenko.com` (self-hosted Supabase auth backend, not brand).
- Coolify `fqdn`/`docker_image` canNOT be changed by app PATCH; domain removal and image retarget are dashboard-only. Even after deleting the DNS record, the Coolify app's `fqdn` column still lists the retired hostname until someone removes it in the dashboard — harmless once DNS is gone, but not a clean Zero-Trace until removed.

## Cross-origin checkout (the buy-CTA CORS trap)
- The marketing site `tantrastudio.app` (static, Cloudflare Pages) calls the app API cross-origin: `POST https://app.tantrastudio.app/api/public/course/checkout` from `site/sessions/tantra-online-course.html`.
- A cross-origin route MUST (a) echo `Access-Control-Allow-Origin` for the allowlisted origin AND (b) answer the `OPTIONS` preflight. If either is missing, the browser blocks the fetch, the JS `.catch` fires, and the site redirects to `wa.me` — so "Buy the course" silently opens WhatsApp instead of Stripe.
- Pattern to copy (already in server.js): the checkout route uses `chatCorsOrigin(req)` + `jsonCors(res, …)` + `corsPreflight(res, corsOrigin)`, mirroring the existing `/api/public/chat` route. `CHAT_ALLOWED_ORIGINS` (which includes `https://tantrastudio.app`, `https://www.tantrastudio.app`, `http://localhost:8099/3000`) is the allowlist. A route returning a plain `json(res,…)` response with no CORS headers is the bug — grep for `json(res` and confirm it is not cross-origin before deciding it is safe.
- `course/start` (from `/members`) is same-origin and does NOT need CORS; only `checkout` is cross-origin from the marketing site. Don't blanket-add CORS to every course route.

## Course videos (R2)
- 57 MP4s re-encoded SAR 1:1 with `+faststart`, ~12GB, in PRIVATE R2 bucket `tantra-course-videos`.
- App validates paid enrollment then returns a 15-min signed URL via `POST /api/public/course/video` (`src/r2.js`, `lib/course-catalog.json`). Each lesson POSTs `{videoId}`; the server maps videoId→R2 key (client never sees the key).
- No `NEXT_PUBLIC_*` build-time vars — all runtime config is env-injected by Coolify, so a Docker build needs NO build args.
- Supabase env (`TANTRA_STUDIO_SUPABASE_URL`, `SERVICE_ROLE_KEY`, `ANON_KEY`, `STATE_TABLE`, `STATE_ID`, `AUTH_ALLOWED_EMAILS`) is present on the running container — Supabase magic-link delivers and `redirect_to=/members` resolves. Do not conclude "Supabase config missing" from the Dockerfile or a dev config; read the live container env.

## $0 / 100%-discount checkout DOES unlock
- The Stripe webhook (`POST /webhooks/stripe`) verifies the signed event, then for `checkout.session.completed` upserts enrollment `status:'paid'` UNCONDITIONALLY — it does not check `amount_total`, `payment_status`, or that the total is > 0. So a 100%-off $0 order becomes a paid enrollment that unlocks `/members`.
- Course API gate is `enrollment.status === 'paid'` (auth-me.js + course routes). A LAUNCH100 %-off coupon therefore works as a free-pass test path.
- Live promo codes (coupon `TFHTIKl7` = percent_off 100, valid): LAUNCH100, LAUNCH20, LAUNCH49, LAUNCH50. Stripe live mode does NOT accept test card numbers — use a $0 discount as the free-path probe, never a test card on a live account.

## Off-VPS build path (Max's chosen fix so the box stops dying)
- `.github/workflows/build-push-image.yml` builds the Dockerfile on GitHub and pushes `ghcr.io/maxpetrusenko/tantrastudio:latest`. **Its `paths` filter does NOT include `server.js`** — it only watches Dockerfile/app/components/lib/src/public/next.config/package files. So a pure `server.js` change does NOT trigger this safe workflow.
- `fast-coolify-deploy.yml` DOES include `server.js` but then triggers an on-VPS `next build` (source-build on the box). It gates tests on GitHub and only POSTs to Coolify if every gate passes. This is the VPS-killing path; cancel/skip it when the box is already under load unless the box is protected.
- To ship a `server.js` change off-VPS: add `server.js` to `build-push-image.yml` `paths`, rebuild the image on GitHub, push GHCR, and set the Coolify app to PULL the ghcr.io image (dashboard-only; Coolify PATCH rejects `docker_image`).
- GHCR image names MUST be lowercase (uppercase is rejected). GHCR package is PRIVATE by default; Coolify pull needs a `read:packages` token — use Doppler `GITHUB_TOKEN` as the registry password.
- Coolify API on this box does NOT expose registry/image editing: `/api/v1/registries` 404s, app PATCH rejects `docker_image`.

## CI gate trap (deploy silently blocked by an UNRELATED red e2e test)
- `fast-coolify-deploy.yml` runs unit→typecheck→lint→e2e→browser THEN the Coolify deploy step. If any gate fails, deploy is correctly skipped — the box is safe, but the fix does NOT ship.
- The e2e gate has been red on `tests/e2e/practitioner-flows.spec.ts:63` (`page.goto("/practitioners/max")` → `main` text "Practitioners") across MANY consecutive commits that do not touch it. This is a pre-existing / env-dependent test failure (admin page auth + seeded data), NOT caused by checkout, CORS, or Dockerfile changes. Before assuming your change broke the gate, check `gh run list --workflow fast-coolify-deploy.yml --limit 10` — if the same spec is red on prior unrelated commits, it is not you.
- To actually clear the gate you must fix that test or get explicit user authorization to bypass it. Never silently disable a gate.

## Box protection for an on-VPS build (when you must ship on-box)
- The box (Contabo 6cpu/11G) is overcommitted: load avg 15-27 on 6 cores with 5G swap at 100%. Removing RAM-hungry containers (plunk-app, supabase-storage/analytics/meta) frees RAM (~2-3GB available) but does NOT reduce the CPU/load the build adds. Load is the 522 risk, not RAM.
- Bound the build's memory in the Dockerfile so `next build` cannot blow past available RAM into swap thrash: `ENV NODE_OPTIONS="--max-old-space-size=2048"` in the `build` stage. This keeps the box up during an on-box build.
- When the box is already at load 15+ with swap full, prefer the off-VPS image build; only ship on-box with the memory bound in place.

## Doppler
- Credentials live in project `api_keys` (configs dev/stg/prd): `GITHUB_TOKEN` (ghp_…, `read:packages`) authenticates GHCR pulls. Also `tantra-studio` and `agent-stack` projects.
- The personal Cloudflare token is the legacy-named `CLOUDFARE_USER_TOKEN` (note the typo) in `api_keys/dev_personal` — a DNS-scoped token. It CAN delete/edit DNS records on the `maxpetrusenko.com` zone (zone `60ee8be619c0096bfe6f88c310993672`) but ruleset/redirect APIs 403. Use `doppler run --project api_keys --config dev_personal --only-secrets CLOUDFARE_USER_TOKEN -- <cmd>` and never print the value.
- Coolify admin login values live in Doppler `api_keys/prd` under `COOLIFY_URL`/`COOLIFY_ADMIN_EMAIL`/`COOLIFY_ADMIN_PASSWORD`.

## VPS reality check
- Contabo overcommitted: on-VPS `next build` spikes load → Cloudflare 522. Do NOT drive the Coolify dashboard via `computer_use`/desktop automation — each input needs a manual approval that times out (Max is not at keyboard).

## Retiring a brand hostname (Zero-Trace DNS procedure)
1. Snapshot authoritative state FIRST (Supabase `tantra_state` id=`production` via `docker exec supabase-db psql … select body from tantra_state where id='production';` → save to `backups/`); JSON fallback is `data/tantra-store.json`. Never delete a live binding without a verified backup.
2. Locate the DNS record: `GET /zones/{zone}/dns_records?name=<host>` with the CF token; delete via `DELETE /zones/{zone}/dns_records/{id}`.
3. Verify at the AUTHORITATIVE nameserver (`dig @<ns> <host>` returns NXDOMAIN) — a local resolver may still show cached Proxied IPs (Cloudflare anycast) and HTTP 530 for minutes after the TTL. NXDOMAIN at the authority is the source of truth.
4. Remove the hostname from the Coolify app `fqdn`/domain in the dashboard (dashboard-only) and de-archive it from brain + `docs/DEPLOYMENT.md` + skill refs so no persisted record presents it as live.

# TantraStudio Course Flow (online course) — verified 2026-09

## Buyer course player
- `/members` (Next.js). Needs a Supabase magic-link session AND a `paid` enrollment.
- `/api/public/course/enroll` gates on `me.email` (not role), so an admin with an enrollment can view the course too.

## Enrollment storage (data-loss risk)
- `/data/tantra-store.json` (`DATA_FILE`). The container has NO volume mount; enrollments are NOT in the Postgres table map (`src/db/postgres-state.js` `tables`) and `DATABASE_URL` is unset, so `postgresStateEnabled()` is false — enrollments live only in the container writable layer.
- Coolify image-recreate deploys have preserved it in practice, but ALWAYS back up first: `sudo docker cp <container>:/data/tantra-store.json /tmp/`.
- Restore with `docker cp` then `docker restart` (restart preserves the writable layer; image recreate may not).

## Videos (Cloudflare R2)
- Bucket `tantra-course-videos`, keys `m1/lesson-*.mp4` (57 lessons; catalog `lib/course-catalog.json`). Presigned GET via `src/r2.js` `presignR2Get` (15-min TTL).
- Container env (UNPREFIXED — `config.js` reads these too): `R2_BUCKET`, `CLOUDFLARE_ENDPOINT`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`.
- If R2 config is missing, `/api/public/course/video` returns `503 cdn_unavailable`.

## Checkout + promo codes
- `POST /api/public/course/checkout {email?, promotionCode?}`. Defaults to `LAUNCH49` ($49) via `TANTRA_STUDIO_STRIPE_COURSE_PROMO_ID`; pass `promotionCode:"LAUNCH100"` for $0.
- Codes: LAUNCH100 ($0), LAUNCH49 ($49), LAUNCH50, LAUNCH20. Base price $199.
- The discount input was intentionally REMOVED from `site/sessions/tantra-online-course.html` — do NOT re-add it. Codes are not surfaced in the UI or the WhatsApp agent.

## Stripe webhook
- `POST /webhooks/stripe` on `checkout.session.completed` → upsert enrollment + order-confirmation email + Supabase access magic-link.
- MUST gate on `paymentStatus === 'paid'` (Stripe emits the event for unpaid/async sessions too).
- Amount is `payload.amountCents` (cents) — NOT `amountTotal` (that key does not exist in `sessionCompletedPayload`).
- KNOWN ISSUE: two identical webhook endpoints exist in Stripe → events fire twice → duplicate access magic-link emails. The order-confirmation email is idempotent via key `course-confirmation/<purchaseId>`.

## Confirmation email (Resend)
- `src/course-confirmation.js` → Resend `POST /emails`, sender `hello@tantrastudio.app`.
- Domain `tantrastudio.app` is verified in Resend (DKIM/MX/SPF via Cloudflare DNS).
- Requires `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, `RESEND_FROM_NAME` in the Coolify container env (unprefixed names work; `config.js` env() also checks `TANTRA_STUDIO_<KEY>`).

## Admin course view
- `GET /api/admin/course` (admin API token OR role `admin`) → `{catalog, enrollments}`. UI at `/dashboard/course` + "Course" nav item in `lib/studio-data.ts`.
- Admin API token gotcha: `config.adminApiToken` resolves to the container's `TANTRA_ADMIN_TOKEN` (UNPREFIXED) — NOT Doppler `TANTRA_STUDIO_APP_ADMIN_TOKEN`.

## appUrl (zero-trace) + auth routing
- `TANTRA_STUDIO_APP_URL` MUST be `https://app.tantrastudio.app`. the old studio subdomain (retired 2026-09-11) is DEAD (docs/DEPLOYMENT.md is stale) and is a maxpetrusenko.com trace the app must never surface.
- `app/auth/callback/page.tsx` routes by role: `admin` → `/dashboard` (booking console, no course). It now honors a validated `redirect_to=/path` first, so the course access magic-link lands admins on `/members`.

## Course UI: design tokens (reuse, do not reinvent)
- Consumer-facing app UI uses the MARKETING palette from `site/assets/dark-article.css`: `--dark #141f1c`, `--dark2 #0c1210`, `--ink #f5f2ea`, `--muted #c8cfc6`, `--accent #e7ad58` (gold), `--accent-deep #b76a42` (terracotta), `--line rgba(245,242,234,.14)`; fonts **Instrument Serif** (display) + **DM Sans** (body), loaded from Google Fonts on the page. Match the marketing pages instead of inventing a new theme.
- Zero-trace: the app must never surface `maxpetrusenko.com`. Use `app.tantrastudio.app` and `hello@tantrastudio.app` only.
- `/members` layout order: hero (gold eyebrow + Instrument Serif h1 + lede + progress stats) → "About this course" panel → module accordions (per-lesson list with `mm:ss` durations, progress bar, "Mark watched") → multi-channel support section (WhatsApp / book a session / FAQ) → certificate CTA on completion.
- Set `html,body{background:<--dark2>}` from the page's `<style>` too — the app's global body background is light and only the `main` element is dark, so short viewports / overscroll can expose a light strip.
- Module accordions start collapsed, so lessons are NOT in the server-rendered HTML — expand one before asserting the lesson list renders.

## Pitfall: catalog order is not lesson order
- `lib/course-catalog.json` order is not curriculum order; a module can list "Lesson 10" before "Lesson 2". Sort each module's lessons by the number parsed from the title (`/lesson\s*(\d+)/i`), keeping catalog order for unnumbered titles.

## Verify the auth-gated player live (no email needed)
- Mint a session without sending mail: `POST {SUPABASE}/auth/v1/admin/generate_link` with `{type:"magiclink", email, redirect_to:"https://app.tantrastudio.app/auth/callback?redirect_to=/members"}` and the service-role key → returns `action_link`.
- Follow `action_link` in a headless browser (the repo ships `@playwright/test`; import `chromium` from it), then load `/members` and assert the h1/section headings. This exercises BOTH the auth-callback `redirect_to` behaviour and the rendered UI in one pass.
- Read the resulting screenshot with `vision_analyze` to judge the design; it verifies palette/layout that string-grepping the HTML cannot.

## Deploy (Tantra app)
- Coolify app `dj6dgxzvwuyn7e43shdtbu4m` builds from the git Dockerfile ON the VPS; the Dockerfile sets `NODE_OPTIONS=--max-old-space-size=2048` to keep the overcommitted box up. `build-push-image.yml` pushes a GHCR image that is PRIVATE and UNUSED — do not rely on it.
- `env-export` is BLOCKED (requires missing `TANTRA_STUDIO_WHATSAPP_*` keys). To add env directly: `POST http://<vps>:8000/api/v1/applications/{uuid}/envs` with `{key,value,is_runtime:true}`.
- Trigger deploy: `POST http://<vps>:8000/api/v1/deploy {"uuid":"<app>"}`, then poll `/api/v1/deployments/{dep}` for `finished`.
- Verify the push actually landed on `origin/main` BEFORE triggering — a rejected (non-FF) push still lets you fire a deploy that builds the previous commit.
- Building a change in an isolated `git worktree`: symlinking the main tree's `node_modules` breaks the Next/Turbopack build ("Symlink ... points out of the filesystem root"), while `npx tsc --noEmit` still passes green. Delete the symlink and run `pnpm install --frozen-lockfile --prefer-offline` (seconds from the warm store), then `npx next build`.

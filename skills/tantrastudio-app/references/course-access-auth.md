# Tantra Studio paid course — magic-link access architecture

For the "pay via Stripe → emailed access link → members area → certificate" course flow. This is the app-side (Next.js + Node) access layer, distinct from the static marketing page. Apply the Phase-0 doc at `docs/plans/2026-09-07-course-magic-link-phase-0.md`.

## Access-control decision: magic-link sign-in, not a hidden URL

For a paid course, identity matters, so passwordless magic-link (email = identity) beats a hidden no-crawl URL:
- A hidden URL is security-by-obscurity: anyone with the link can forward it, you can't identify/reach the viewer, you can't revoke on refund, and you **cannot issue a certificate** — a certificate is tied to someone, and a shared link has no identity.
- Magic link gives per-user, revocable access + per-viewer completion tracking + a real certificate (name + completion + verify URL).
- Magic link (not full email+password) keeps friction low — no password to remember, no reset flow. Buyer clicks the emailed link → session cookie.

## Reuse points already in this repo (do NOT rebuild these)

| Primitive | Where | What it gives |
|---|---|---|
| **Email-OTP verify** (the "click the link" half) | `src/auth-session.js` `verifySupabaseEmailOtpFromUrl()` | reads `?token_hash&type`, POSTs `/auth/v1/verify`, stores session + `tantra-auth-token` cookie |
| **OTP landing** | `app/auth/callback/page.tsx` | existing OAuth/OTP redirect target; magic-link redirect_to can hit this |
| **Supabase service-role email** | `server.js` `sendSupabaseInviteEmail()` | proves Supabase Auth email delivery works (team invites); the SAME mechanism via `/auth/v1/otp` |
| **Public (unauthenticated) API gate** | `server.js` `path.startsWith('/api/public/')` | `/api/public/waitlist` is the POST pattern to mirror for `/api/public/course/start` and `/enroll` |
| **Store collections + methods** | `src/store.js` | `leads`/`waitlist`/`referrals`, `.addWaitlist`/`.addLead`/`findWaitlistByEmail` — mirror for a new `enrollments` collection |
| **App Router** | `app/` | route handlers under `app/api/**`, pages under `app/**`; `/auth`, `/book`, `/invite` already public |

## Gaps (net-new work this session confirmed)
- **No magic-link SEND trigger**: the verify half exists, but there is no `sign_in_with_otp` / `/auth/v1/otp` call anywhere. This is the first new endpoint.
- **No Stripe checkout endpoint/webhook** (`STRIPE_SECRET_KEY`/`STRIPE_PUBLISHABLE_KEY`/`STRIPE_WEBHOOK_SECRET` are read in `src/config.js` but unimplemented).
- **No `enrollments` store collection** and no protected `/members` route.
- **No email provider for buyer receipts** — magic-link email rides Supabase; Stripe receipt is separate.

## BLOCKER to confirm before building
- The access email depends on **Supabase Auth email being configured/live** (what `sendSupabaseInviteEmail` already relies on). Confirm `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` + Supabase Auth SMTP/email are enabled before building the send path. If Supabase email isn't live, magic links never arrive → need a separate mailer (Resend/Brevo). This is the decision that gates Slice 1.

## Flow (short)
- Buy CTA → Stripe Checkout (hosted session, buyer email).
- Stripe webhook `checkout.session.completed` → verify sig → store `.enroll(email, status=paid, purchaseId)` upsert → Supabase `/auth/v1/otp?email&create_user=true` (magic-link email).
- Buyer clicks → `/auth/callback?token_hash&type=email` → `verifySupabaseEmailOtpFromUrl()` → session cookie → redirect `/members`.
- `/members` (protected, `noindex`): module list + Cloudflare Stream signed-URL player + per-module progress. 100% done → issue signed certificate + public `/verify?cert=...` URL.

## Slice order (walking skeleton first)
1. Magic link: `/api/public/course/start` → Supabase OTP; `/members` protected placeholder. Gate: link → authenticated session → /members sees paid enrollment.
2. Stripe checkout + `/api/stripe/webhook` → enroll + send access email; `/checkout/success`. Gate: test checkout → webhook → enroll row + email delivered.
3. `/members` lists 10 modules / 57 videos, signed URLs, progress persistence. Gate: watch a module → progress survives reload.
4. Certificate on 100% + verify URL. Gate: cert generated + externally verifiable.

## Pitfalls
- **Don't put the members area on the static site** — it must live on the app that can enforce auth. The static marketing page (`site/sessions/tantra-online-course.html`) stays a landing page; the buy button links out to Stripe.
- **Never send raw video files to buyers** — once a customer has the mp4 it's gone (no access control, no progress, no cert). Signed expiring URLs are the floor for "no download."
- **"Cannot download" is best-effort with signed URLs** — true DRM is paid and likely not worth it. Set that expectation before the build.
- **Supabase project isolation** (AGENTS): each project gets its own schema/table naming (`projectname_tablename`) — name the enrollments table per project convention.
- **Single-course scope**: keep a `courseId` field on enrollments so a catalog can be added later without a migration.
- **GET `/api/public/course/start` must always return 200** regardless of whether the email exists — do not leak enrollment status (email-enumeration).

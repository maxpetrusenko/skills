# Course entitlements, test access, and live gates

## The course surface (what "the paid course is served" means)

- Routes live on the APP host only (`app.tantrastudio.app`): `/api/public/course/lead` (free magnet), `/api/public/course/start` (magic link), `/api/public/course/checkout` (Stripe session), `/api/public/course/enroll` (catalog + `lessonsByModule`), `/api/public/course/progress`, `/api/public/course/video` (short-lived signed R2 URL), `/api/admin/course` (admin only).
- An entitlement is one record in the store's `enrollments` array, keyed by normalized email + `courseId` (`shibari-online-course`, `tantra-online-course`), `status: "paid"`, lifetime. Store state lives in Supabase: table `tantra_state`, row `production`, JSONB column `body`, enrollments under `body->'enrollments'`.
- Gating contract: `401 {"error":"auth_required"}` without an identity, `403 {"error":"enrollment_not_paid"}` (or `not_entitled`) with an identity but no paid record. A 200 on an entitlement route for an anonymous caller means the paid catalog is wide open, and that is the alarm case.
- The members surface is `/members` (page title "Courses | Tantra Studio"): the buyer types their email there, receives a Supabase magic link, and lands back on the library.

## Granting test access without a purchase (real path, not a DB write)

Do NOT insert into the store JSONB by hand while the app runs: the app holds state in memory and flushes the whole body, so a manual row is overwritten by the next write. Drive the real grant path instead — a signed `checkout.session.completed` delivered to the app's own webhook. That runs `grantEntitlement`, flushes, sends the confirmation email and sends the buyer a magic link.

1. Read what you need from the running container, never printing it: `docker exec <container> printenv TANTRA_STUDIO_STRIPE_WEBHOOK_SECRET` and `… AUTH_ALLOWED_EMAILS`. Env names here are `TANTRA_STUDIO_*`-prefixed; a bare `STRIPE_WEBHOOK_SECRET` does not exist.
2. Payload the handler accepts (see `sessionCompletedPayload` in `src/stripe.js`):
   `{"id":"evt_<labelled-test>","type":"checkout.session.completed","data":{"object":{"id":"cs_<labelled-test>","payment_intent":"pi_<labelled-test>","amount_total":0,"amount_subtotal":0,"payment_status":"paid","customer_details":{"email":"<buyer>","name":"<label>"},"metadata":{"course":"shibari"}}}}`
   `metadata.course` picks the course (`courseKeyFromValue` accepts the key, the id or an alias). Keep amounts at 0 and label the ids as tests so revenue reporting is not polluted.
3. Sign it the way Stripe does: header `t=<unix-seconds>,v1=<hex hmac_sha256(secret, "<t>.<raw-body>")>`, timestamp computed at send time (the verifier tolerates ±300s), HMAC over the exact bytes posted.
4. POST to `https://<app-host>/api/stripe/webhook`. Success reads `{"received":true,"course":"shibari","granted":true}`; the same event id again is a no-op (`duplicate:true`).
5. Verify from outside — this is also what proves it to Max: `POST /api/public/course/start {"email":"<buyer>"}` must answer `200 {"ok":true,"sent":true}` (it answers `403 enrollment_not_paid` when there is no entitlement). Only then hand over the link.
6. Say that the record exists, that it is a labelled test grant at amount 0, and offer to delete it when the user is done.

## Live gates for a gated surface: assert the refusal, not the success

A post-deploy gate can grade a paid surface from outside with no credentials and no side effects by probing the failure modes:

- `GET` a POST-only route and assert `405 method_not_allowed` — proves the route is live without creating a Stripe session.
- POST each entitlement route with no token and assert `401 auth_required` — a 200 here is exactly what the gate exists to catch.
- POST the magic-link route with a reserved `example.com` address that holds no entitlement and assert `403 enrollment_not_paid` — proves the live entitlement lookup runs and emails nobody.
- `GET /members` 200; `GET /course-art/<file>.webp` 200 with an image content-type; the sales page containing the app's checkout URL — proves the delivery surfaces and the funnel wiring.

The gate is `.github/scripts/live-course-gate.mjs`, runnable as `pnpm test:course-gate:live`, wired as a step in the live gate workflow and guarded by that workflow's `deployed` output so it never grades a container the triggering run did not ship.

## Catalog facts worth re-checking whenever the course is touched

`lib/courses.json` is the registry (key, id, course page, bucket, priceId, aliases). Each per-course catalog JSON is an ARRAY of lesson objects (`videoId`, `key`, `module`, `collection`, `lesson`, `title`, `ordinal`, `course`, `categories`) — not `{modules:[{lessons:[]}]}`, so a naive `c.modules` count reports zero and looks like a broken catalog. The shibari catalog is the current bar: 1016 lessons, 33 modules, 33 categories, 21 authors, 26 art files. Course videos are private in R2 and only leave through a signed URL from `/api/public/course/video`.

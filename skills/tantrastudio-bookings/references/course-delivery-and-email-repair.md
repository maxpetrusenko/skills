# Course delivery + email repair (TantraStudio online course)

Trigger: a buyer says "I bought the course and never got an email" — usually arriving as a WhatsApp
`STUCK — client-waiting-again` escalation, sometimes as a Resend/refund complaint.

Constants: course key `tantra` (the only/default one), title "Tantra Studio Online Course", member
path `/dashboard/course/tantra`, app `https://app.tantrastudio.app`, sender
`Tantra Studio <hello@tantrastudio.app>`.

## The failure mode that is not a failure

Checkout is Stripe Checkout and the buyer's email comes from the WALLET (Apple Pay / Link), which is
often NOT the address the buyer reads. Measured 2026-09-29: a buyer paid $49 via Apple Pay, Stripe
recorded `@hotmail.de`, BOTH emails (confirmation + magic link) were delivered to that address in the
same minute as the payment — and he asked for `@outlook.com`, which had never been in the flow. So:
check the ADDRESS before touching the entitlement, and ask the buyer which address they read instead
of assuming delivery failed.

Entitlement = one row in the relational `tantra_enrollments` keyed by (email, course_key) with
`status='paid'`. That table is now the source of truth: `tantra_state.body->'enrollments'` went stale
on 2026-09-17 (its `updated_at` still says so), so a state-body query showing nothing proves nothing.

## Triage, in this order

1. **Stripe — did money land?** The key lives in the app container's env, so run the probe THERE
   (`sqg8nsbluilspwmnppzlkye2-062358895539` on max-vps is the app container; confirm with
   `docker ps --format '{{.Names}} {{.Image}}' | grep tantrastudio`). Never pull the key into chat:
   write the probe locally, `ssh max-vps "docker exec -i <app> sh -c 'cat > /tmp/x.mjs'" < local.mjs`,
   then `docker exec <app> node /tmp/x.mjs`. Look at `checkout/sessions?created[gte]` and `charges
   ?created[gte]`: the charge's `payment_method_details.card.wallet.type` names the wallet, and
   `customer_details.email` / `billing_details.email` is the address the emails used. `pay: paid /
   status: complete` is the gate; open/unpaid sessions are abandoned carts, not purchases.
2. **Entitlement** — `docker exec supabase-tantra-db psql -U postgres -d postgres -c "select email,
   course_key, status, source, amount_cents, created_at from tantra_enrollments where lower(email)
   like '%<buyer>%';"`. A `paid` row here plus a delivered Resend entry means the buyer simply never
   opened the right inbox.
3. **Email reality** — `GET https://api.resend.com/emails?limit=N` with the container's
   `RESEND_API_KEY`; `last_event: delivered` is the proof. A 200 from the sender is not, and
   `docker logs` may be empty because a redeploy since the purchase wiped the window.
4. Only if (1) shows a real payment and (2) has no row: grant, then send.

## Repair — deliver to the address the buyer asks for

Write one `.mjs` and run it inside the app container. Use ABSOLUTE imports (`/app/src/config.js`,
`/app/src/course.js`, `/app/src/course-confirmation.js`, `/app/src/auth-session.js`) — relative
imports resolve from the script's own directory (`/tmp`), not the app root, and fail as
`ERR_MODULE_NOT_FOUND`. Always dry-run first and print the resolved values (course key, title,
subject, `config.appUrl`, `memberCoursePath(key)`), then re-run with `--send`.

1. **Grant:** `POST {appUrl}/api/admin/grant-course` with `Authorization: Bearer config.adminApiToken`
   and body `{"email":"...","course":"tantra"}` → `{ok:true, granted:true, courseId:
   'tantra-online-course', enrollmentStatus:'paid', membership:'pending_first_login'}`. This route
   deliberately sends NO mail ("the confirmation/magic-link mail belongs to the Stripe webhook"), and
   it is idempotent for an already-paid email.
2. **Then send what the webhook would have sent** — the app's own functions, so the mail matches:
   `sendCourseConfirmationEmail({ to, amount, courseTitle, subject: def.confirmationSubject ||
   `Your ${def.title} course is confirmed`, accessUrl: appUrl + memberCoursePath(key), purchaseId })`
   and `sendSupabaseMagicLink({ supabaseUrl, supabaseServiceRoleKey, email, redirectTo:
   `${appUrl}/auth/callback?redirect_to=${memberCoursePath(key)}`, data:{courseId: def.id},
   createUser:true })`.
3. **Verify externally:** Resend list shows both messages to the new address with `delivered`, and
   `tantra_enrollments` shows the new row (`source:'admin_grant'`, `amount_cents 0` — the original
   paid row keeps its Stripe provenance and must not be rewritten).
4. Delete the script from the container afterwards; leave no debris in `/app`.

Related lanes: the WhatsApp side of the same case (`STUCK — client-waiting`) is
`whatsapp-tantra-lead-reminders`; the app's course code and admin routes are `tantrastudio-app`.

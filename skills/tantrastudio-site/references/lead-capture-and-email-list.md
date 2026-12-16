# Lead capture and the email list (TantraStudio)

Read when: building, fixing or auditing anything that collects an email for this project, or when planning promotion/traffic work that assumes a list already exists.

## Where an email can be captured, and where it actually lands

| Surface | Code | Where the address ends up |
| --- | --- | --- |
| Course buy button → Stripe Checkout | `site/sessions/tantra-online-course.html` posts `{email: ''}`; `src/stripe.js` skips `customer_email` when empty | Stripe collects it on the hosted page; the `checkout.session.completed` webhook writes it into `enrollments[]` in the app's JSON store |
| Members magic-link sign-in | `POST /api/public/course/start` → Supabase `/auth/v1/otp` | Supabase `auth.users` — and it CREATES a user for any address, buyer or not |
| Concierge chat | `src/public-concierge-flow.js` regex-extracts an optional email | `clients[].websiteContact.email` / `threads[].websiteContact.email` (never `client.email`) |
| Inbound WhatsApp agent | `src/whatsapp-intake-flow.js` (email only if volunteered) | `clients[]` / `threads[]` in the JSON store |
| Public waitlist | `POST /api/public/waitlist` | `waitlist[]` — but NO site page posts to it |
| Shibari free-guide magnet | `site/sessions/shibari-guide.html` → `MAGNET_ENDPOINT` | **nowhere** — the endpoint returns 404. The form has since been REMOVED and the guide is now a real, ungated, printable page at `/guide/shibari-starter` (collects nothing) |

The JSON store is `/data/tantra-store.json` inside the app container; the authoritative production snapshot is the Supabase `tantra_state` table (see the zero-trace rule).

## Interest is not the email list — record it as an interest record

When the ask is "record the interest" for an offering that has no booking flow (a group jam, a retreat cohort, a new city), do NOT reuse `POST /api/public/waitlist`: it demands an email + city and sends nothing, so pointing a clean "text us for details" CTA at it swaps a working handoff for a dead form.

- **Site side** — a small public route (`POST /api/public/<offering>-interest`) written in `server.js` **and** mirrored under `app/api/public/**` (a lane that adds only the mirror ships nothing — main's `server.js` answers every `/api/*`), keyed on `visitorId + offeringId` so a replay is idempotent, storing into a dedicated `store.data.<offering>Interests[]` array added to EVERY array-init / state-import / state-export path in `src/store.js` (prove the round-trip with a save+load test; production's authoritative snapshot is the Supabase `tantra_state` row, not the container's JSON file).
- **Record on the CTA CLICK, not only in the conversation** — a visitor who never presses send in WhatsApp is still demand, and the consent basis is the one `recordWebsiteHandoffConsent()` already uses (`website_whatsapp_click`).
- **Agent side** — the inbound WhatsApp path writes the same record with `phone`/`threadId`, and the offering keyword goes into `DEFAULT_INTENT_KEYWORDS` so a one-word "jam?" is not gated as no-intent. Additive only: it must not alter draft, auto-reply, rate-limit or spam behaviour, and it must swallow its own errors rather than block a real client.
- **A click is interest, not consent to be marketed to, and not a booking.** Never let an interest record migrate into the email list, and never report demand from click counts alone — read the conversation records beside them.

An interest array gets read the way an operator actually asks it (`all <city> interest since <date>`); if the ask needs a dashboard rather than a query, that is a separate card. Full class notes (offerings, generated surfaces, lane split): `references/group-offerings-and-interest-capture.md`.

## Rules

- **A form is not capture until its endpoint exists.** Probe it before trusting it:
  `curl -s -o /dev/null -w '%{http_code}' -X POST <endpoint> -H 'Content-Type: application/json' -d '{"email":"x@example.com"}'`
  The lead magnet has looked like working capture while posting into a 404. Treat every capture surface as unverified until you have run this.
- **Do not tell Max a list can be emailed until all three check out**: a real ESP/audience exists, an unsubscribe mechanism exists (`grep -ri 'unsubscribe\|List-Unsubscribe'`), and the privacy policy actually mentions marketing email. All three were absent at once.
- **Consent is not implied by the other captures.** The only consent source recorded anywhere is `website_whatsapp_click` — consent to a WhatsApp handoff, not to promotional email. Buyer addresses from Stripe are transactional; enrollment records are not a marketing list.
- **Check both directions of the wiring.** Dead endpoints behind live forms (above), AND live endpoints with no form (`POST /api/public/waitlist` validates email + city and nothing calls it).
- **A 201 is not delivery.** An endpoint that accepts the address and writes a CRM row can still deliver nothing: `POST /api/public/waitlist` takes email + city and stores a row, but sends no email and serves no file, so pointing a dead magnet form at it would replace a 404 with a false 201 — the same broken promise with a healthier status code. Before repointing any capture, grep for the delivery path: `src/course-confirmation.js` is the only Resend sender in the repo and it is the PAID purchase confirmation. A lead magnet needs a sender AND a file, and neither exists yet.
- **The public route surface is small — read it before assuming a route exists.** `app/api/public/` contains `chat`, `invites/[token]`, `invites/[token]/accept`, `onboarding`, `practitioner-onboarding{,-chat,/verify-email}`, `team`, `team/[slug]`, `waitlist`. There has never been a `course/lead` route, so a magnet posting there 404s in production no matter what the page promises.
- **A probe against a live capture endpoint is a PRODUCTION WRITE.** `curl -X POST` on `/api/public/waitlist` creates a real row in the client's CRM. Probe with a marker address (`probe@example.com`) only when you already have a removal path, and then remove it — nobody else will. Where it actually lands: `waitlist[]` in `/data/tantra-store.json` inside the app container, NOT the Supabase `tantra_waitlist` table (that table can read as empty while the store holds the row, so a clean SQL count is not proof the write never happened). Removal that works: back up the file first, filter with node inside the container (`sudo docker exec <app-container> node -e`), then re-read and assert the store still parses AND zero marker references remain anywhere in it.
- **Hunt for a list provider in the container env, not just the repo** — a provider can be configured at runtime without appearing in the source:
  `ssh contabo-tailnet 'sudo docker exec <container> env | cut -d= -f1 | grep -iE "RESEND|MAILCHIMP|MAILERLITE|CONVERTKIT|BREVO|SENDGRID|KLAVIYO|AUDIENCE"'`
- Transactional sending is Resend-only (`src/course-confirmation.js`), with no Resend **audience** — so a marketing list has to be created and wired, not merely switched on.
- Build the capture on the **server** (`server.js` + the mirrored `app/api/**` route — see the MIRROR RULE) and store it where a redeploy cannot lose it, then add the unsubscribe and the policy line in the same change. Capturing addresses you cannot lawfully mail, or cannot export, is worse than not capturing them.

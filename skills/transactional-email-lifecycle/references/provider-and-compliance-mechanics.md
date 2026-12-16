# Provider + compliance mechanics

Detail layer for `transactional-email-lifecycle`. Read the section you need; do not restate these facts in
SKILL.md.

## Sending path

| Provider state | What it can send as | What to do |
|---|---|---|
| Mailgun, subdomain verified (`mg.<domain>`) | any From on the org domain, apex included | `From: support@<apex>` is accepted through the verified `mg.<apex>` domain: return-path stays `mg.<apex>` (spf=pass), DKIM is `d=mg.<apex>` and is relaxed-aligned with an `@<apex>` From (dkim=pass, dmarc=pass). Confirm per provider with one real send + the delivered `Authentication-Results`; a From the provider will not accept is rejected at the API |
| Resend, domain verified | any address on the verified domain | preferred when the apex is already verified there; check which domains are actually verified before claiming it |
| SES records present, no keys | nothing | presence of `_amazonses`/DKIM CNAMEs is not proof of a working sender — verify credentials exist (env/Doppler), not just DNS |

- Read env var NAMES from the sending module instead of assuming (`MAILGUN_API_KEY`, `MAILGUN_DOMAIN`,
  `MAILGUN_FROM` style), and pull values from the project's secret store (Netlify env / Doppler) rather
  than scraping a dotenv. Never echo a key.
- Inbound replies: Cloudflare Email Routing MX + a routing rule to the business mailbox, or a Mailgun
  route. Repair procedure and the `PATCH /email/routing` no-op trap:
  `domain-operations` -> `references/cloudflare-email-routing-inbound-repair.md`.
- Deliverability proofs that matter: the provider's own event log reaching `delivered` with an MX host,
  and the receiving mailbox showing `Delivered-To`/`X-Forwarded-To`. A 200 from the provider API is not
  delivery. For any From/alignment question, read the RECEIVED message's headers
  (`From`, `Reply-To`, `Return-Path`, `Authentication-Results`) — `dmarc=pass` plus a DKIM `header.i` whose
  domain aligns with the visible From is the claim; the API's 200 says nothing about it. Decode the
  returned `text/plain` and `text/html` parts too and assert the footer content (postal address,
  unsubscribe URL) that shipped, rather than trusting the renderer's local preview.
- Send the whole class of customer-facing addresses through ONE constant. Building a From, a `mailto:`, or
  a footer address out of the provider's sending domain (`support@${MAILGUN_DOMAIN}`) puts `mg.` in front of
  customers from every file that does it — grep for the provider-domain env var across the functions tree
  and fix every occurrence, not the one the user pointed at.

## Stripe side

- **Portal session** (the cancel/update surface when the site has none):
  `stripe.billingPortal.sessions.create({ customer, return_url })` -> `.url` on `billing.stripe.com`.
  Portal features that need to be on for it to be useful: invoice history, payment-method update,
  customer detail update, and cancellation (at period end and immediately, with reasons).
- **Portal configuration is account state, not code.** Verify it exists (read the configuration back)
  before telling the user the portal works.
- **Lifecycle events worth wiring our own mail to**: `checkout.session.completed` (receipt + welcome),
  `invoice.payment_succeeded` (receipt — skip the first invoice already covered by checkout),
  `invoice.payment_failed` (dunning), `customer.subscription.updated` with `cancel_at_period_end`
  (cancellation notice with the access-until date; a true->false transition is a reactivation),
  `customer.subscription.deleted` (ended).
- **Claim the event id before doing work** (idempotency), and keep sending outside the claim's failure path
  so a mail error cannot make Stripe retry a completed license change.
- **Stripe's own customer emails** (receipts, failed-payment, cancellation) are configured in the
  dashboard, not the API, on standard accounts — treat "turn Stripe's receipt off" as a human action with
  an exact Settings path in your report, and never assume it is already off.

## Compliance / unsubscribe

- **Headers** on marketing mail:
  `List-Unsubscribe: <https://<domain>/api/unsubscribe?e=<email>&t=<token>>` and
  `List-Unsubscribe-Post: List-Unsubscribe=One-Click`.
- **Custom header names need the provider's prefix or they vanish.** Mailgun builds per-message headers from
  `h:`-prefixed fields; a bare `List-Unsubscribe` is posted as an ordinary form parameter, the API accepts
  the request, and the header never appears on the delivered message. A sender that forwards caller headers
  verbatim therefore ships marketing mail with no unsubscribe header while its own logs and tests look clean.
  Map anything that is not a Mailgun parameter (`from`, `to`, `subject`, `text`, `html`, `o:*`, `v:*`) to
  `h:<name>` inside the sender, and assert in the spec on the API payload (`h:List-Unsubscribe`) rather than
  on the caller's argument.
- **Endpoint behaviour**: POST (RFC 8058, body ignored) -> flip state, 200 with an EMPTY body. GET with a
  confirm parameter -> confirm state + a human-readable branded page. GET with no action -> unsubscribe +
  a page offering resubscribe and (for payers) a link to the cancellation surface.
- **Token**: HMAC-SHA256 of the lowercased address, truncated, key from a dedicated env var with a
  documented fallback, compared with `timingSafeEqual`.
- **Postal/contact requirement**: CAN-SPAM wants a real physical postal address on list/marketing mail —
  one theme constant (e.g. `THEME.postalAddress`) rendered in the html and text footer of every template,
  so a new template cannot ship without it. Never invent an address: when the user supplies a partial one
  (a bare street line), resolve the locality from a lookup, print the exact string you used, and invite the
  one-line correction; when they supply none, ship a contact line (brand, support address, site URL,
  privacy link) and flag the gap.
- **Store shape for a list**: `mass_unfollow_subscribers`-style table (projectname_tablename) with email
  unique + lowercased, status in (`pending`/`subscribed`/`unsubscribed`), `marketing_opt_in`, source,
  consent text + timestamp, confirmed/unsubscribed timestamps, reason, metadata jsonb, timestamps. A
  subscriber store is a new table — check the project's existing table names before inventing a schema.

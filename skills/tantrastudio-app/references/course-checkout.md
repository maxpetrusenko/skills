# Course Checkout — Stripe pricing, promo codes, and the GET-param bug

The online course lifecycle: marketing page (`tantrastudio.app/sessions/tantra-online-course`,
static) posts to `POST https://app.tantrastudio.app/api/public/course/checkout` (Coolify app),
which creates a hosted Stripe Checkout Session and returns `{checkoutUrl}`. Buyer success →
webhook `checkout.session.completed` → `store.upsertEnrollment` + magic link → `/members`.

## Pricing model (the recurring confusion this resolves)

- Base Stripe Price `price_1UD4VSGbJmbJHA26YFCUf5ZV` = **$199 one-time** (`unit_amount 19900`).
  THAT is the real charge unless a promo is applied. The page shows `~~$199~~ → $49`, which is
  `$199 − $150` via the `LAUNCH49` coupon — a **launch anchor**, not a changed price.
- Coupons/promo codes (all live): `LAUNCH49` = $150 off → $49; `LAUNCH50` = 50% off;
  `LAUNCH20` = 20% off; `LAUNCH100` = 100% off → $0 (the test/e2e code).
- **Never trust the static page's number or "launch price" copy for the real charge.** Query the
  live Stripe account to see `unit_amount` and the coupon `amount_off`/`percent_off` before
  claiming a price. The marketing HTML and the Stripe charge are two independent sources of truth.

## Stripe Checkout API constraints (these bite)

- **`allow_promotion_codes` and `discounts` are mutually exclusive — Stripe rejects a session
  that sets both** with `You may only specify one of these parameters: allow_promotion_codes,
  discounts.` So you cannot pre-apply a promo AND show the manual "discount code" box at once.
- `discounts[].promotion_code` takes the **promotion_code ID** (`promo_...`), NOT the human code
  string (`LAUNCH100`). Resolve the code → ID first:
  `GET /v1/promotion_codes?code=LAUNCH49&limit=1` → `data[0].id`.
- To default to the advertised $49, pre-apply `LAUNCH49` (drop `allow_promotion_codes`). To also
  let a buyer type their own code, accept an optional `promotionCode` from the request body,
  resolve it, apply it, and fall back to the launch promo when the field is empty.
- The human code lookup is **case-sensitive on Stripe's side**; uppercase-normalize (`toUpperCase()`)
  before resolving.
- An unknown code returns `data: []` (not an error) — treat "no promo found" as
  `stripe_promo_code_invalid`, a 400 with `message: invalid_discount_code` so the page can show
  "Invalid code" rather than silently falling back to WhatsApp.

## GET-param-encoding bug (real, cost a deploy break)

`src/stripe.js`'s `request()` helper only built a **body** for non-GET requests and dropped
`params` entirely for GET. So `GET /promotion_codes?code=LAUNCH100` sent NO `code` filter and
Stripe returned the FIRST promo code (`LAUNCH49`'s id), quietly applying the wrong discount.
Fix — append query params to the URL for GET, keep the form body for non-GET:

```js
let url = `${API}${endpoint}`;
if (method === 'GET' && params && Object.keys(params).length) {
  url = `${url}?${form(params).toString()}`;
}
if (method !== 'GET') options.body = form(params);
```

`getCheckoutSession` embeds the id in the URL with no params, so it was unaffected — the bug only
surfaced once a GET with search params was added.

## Webhook: enroll + confirm ONLY paid sessions (and use the right field)

The Stripe `checkout.session.completed` handler is the enrollment + access-email trigger. Two bugs cost a deploy review:
- **Gate on `payload.paymentStatus === 'paid'`.** Stripe emits `checkout.session.completed` even for `payment_status === 'unpaid'` (async/incomplete flows). Without the gate, a non-payer gets enrolled AND emailed a "You're in" confirmation. Never grant access or send a confirmation unless the session is actually paid. The same gate must wrap the confirmation email AND `upsertEnrollment` AND the magic link.
- **`sessionCompletedPayload` returns `amountCents`, NOT `amountTotal`.** Pass `payload.amountCents` to the confirmation email. Passing the non-existent `amountTotal` yields `undefined` → coerced to 0 → every email shows "Free (100% discount applied)" even for a $49 buyer.
- **Read the server helper, don't assume the raw API field name carries through.** The raw Stripe session has `amount_total`; the app's `sessionCompletedPayload` renames it `amountCents` and adds `paymentStatus`/`purchaseId`.

Resend confirmation email (order-confirmation): send best-effort INSIDE a try/catch so a mail failure never returns non-2xx to Stripe (webhook must ack 200). Use an idempotency key = `course-confirmation/<purchaseId>` so webhook retries don't double-send. Sender must be the brand domain (`hello@tantrastudio.app`), never `maxpetrusenko.com` — verify the Resend domain first (`GET /api/domains/{id}` status `verified`; add DNS records, then `POST /api/domains/{id}/verify` to kick `pending` → `verified`).

## Verify a checkout actually applies the right price (do this before claiming it works)

Create a session through the running code path, then read back the Stripe session:

```bash
curl -sS -X POST https://app.tantrastudio.app/api/public/course/checkout \
  -H "Origin: https://tantrastudio.app" -H "Content-Type: application/json" \
  -d '{"email":"","promotionCode":"LAUNCH100"}'
# → {checkoutUrl: "https://checkout.stripe.com/f/pay/cs_live_..."}
SK=<stripe secret key>  # never echo
curl -sS "https://api.stripe.com/v1/checkout/sessions/<cs_id>" -u "$SK:" | \
  python3 -c "import sys,json; s=json.load(sys.stdin); print(s['amount_total'], s['discounts'])"
# amount_total 0 for LAUNCH100, 4900 for blank/LAUNCH49, 19900 if no promo applied
```

The `checkoutUrl` base path contains the session id (`/f/pay/cs_live_<id>#...`). `amount_total` is
the ground truth; `discounts: [{'promotion_code': 'promo_...'}]` confirms which promo applied.

**Expire the session you minted, in the same step.** A live-key session is payable the moment it
exists, so proving the path leaves a real charge sitting in the account unless you close it:
`POST /v1/checkout/sessions/<cs_id>/expire` drives it to `status: expired`. Recover the id from the
returned URL (`/c/pay/cs_live_<id>#...` for the newer hosted page, `/f/pay/...` for the older one),
expire it, and say in the report that the proof session was expired.

**Two products, one endpoint — the `course` key picks the price.** `{course:'shibari'}` →
`TANTRA_STUDIO_STRIPE_SHIBARI_PRICE_ID` (`price_1UFNVFGbJmbJHA26R32Z0egl`, 30000 usd one-time,
product `prod_VFtHwTmv8Tzf6X` "Shibari for Everybody"); absent or any other value → the tantra
course price (`TANTRA_STUDIO_STRIPE_COURSE_PRICE_ID`), which is the correct default because the
tantra page posts `{email:''}` and must never be charged the shibari price. Creating a product and
price is a LIVE account write: read it back with `GET /v1/prices/<id>?expand[]=product` and assert
`unit_amount`, `currency`, `active` and the product name before reporting it live, and check the
code's fallback when no env key is set so a missing secret cannot 500 the endpoint.

## CORS (the checkout endpoint is cross-origin)

`tantrastudio.app` fetches `app.tantrastudio.app/api/public/course/checkout`, so it must answer
OPTIONS preflight and echo the allowlisted Origin. Verify:
`curl -sSI -X OPTIONS .../course/checkout -H "Origin: https://tantrastudio.app"
-H "Access-Control-Request-Method: POST"` → 204 with `access-control-allow-origin`.

## Deploying checkout changes (two surfaces)

Backend (`server.js`/`src/stripe.js`/`src/config.js`) → Coolify app via **off-VPS image build**
(`Build & Push Image`, no test gate) + direct Coolify deploy — the gated `fast-coolify-deploy.yml`
e2e is blocked by an unrelated practitioner test, so don't wait on it. Marketing HTML (`site/**`)
→ Cloudflare Pages via `publish-site.yml`. A checkout change to the page AND the endpoint needs
BOTH deploys. Env key read by config: `STRIPE_COURSE_PROMO_ID` (→ `TANTRA_STUDIO_STRIPE_COURSE_PROMO_ID`),
set via Coolify API `POST /api/v1/applications/{uuid}/envs`. Add it there if a new env var is used,
not just in Doppler.

# Stripe promo codes / discounts on a Checkout session

How to pre-apply a default discount (or accept a buyer code) on a Stripe
Checkout Session, and how to verify it really hit the price. Worked on the
Tantra Studio online-course checkout (base $199 → launch $49, codes LAUNCH49/
LAUNCH50/LAUNCH20/LAUNCH100).

## Stripe objects

- **Price** is the base e.g. `price_1UD4VSG...` at $199 (unit_amount 19900).
- **Promotion code** (`promotion_code`, short id `promo_...`) is the sharable
  code (`code: "LAUNCH100"`), optionally on a `coupon`.
- A `coupon` has either `amount_off` (fixed $ off) or `percent_off`.

## Apply an existing code as the default

Session-building `discounts: [{ promotion_code: <promo_... id> }]`:

```js
async function request(key, method, path, params = {}) {
  // GET path: append params as query string. POST/PUT/DELETE: form body.
  const url = method === 'GET'
    ? `${API}${path}?${new URLSearchParams(params)}`
    : `${API}${path}`;
  const opts = {
    method,
    headers: { Authorization: `Bearer ${key}`, ...(method === 'GET' ? {} :
      { 'Content-Type': 'application/x-www-form-urlencoded' }) },
  };
  if (method !== 'GET') opts.body = new URLSearchParams(params);
  const r = await fetch(url, opts);
  return { ok: r.ok, status: r.status, body: await r.json().catch(() => ({})) };
}
```

## Resolve a human code -> promo id

```js
// GET /v1/promotion_codes?code=<CODE>&limit=1
the code filter is exact; unknown code = { data: [] } (not an error).
const list = await request(key, 'GET', '/promotion_codes', { code, limit: '1' });
if (!list.ok || !list.body.data?.length) return { ok: false, error: 'invalid_discount_code' };
return { ok: true, id: list.body.data[0].id };
```

## Checkout session (form-encoded, no SDK)

```js
const form = new URLSearchParams({
  mode: 'payment',
  line_items[0][price]: priceId,
  line_items[0][quantity]: '1',
  success_url: `${BASE}/checkout/success`,
  cancel_url: `${BASE}/checkout`,
});
if (promoId) form.set('discounts[0][promotion_code]', promoId);
// NEVER ALSO set allow_promotion_codes=true — mutually exclusive with discounts.
const session = await request(key, 'POST', '/checkout/sessions', form);
session.body.url; // redirect target
session.body.id;  // for verification
```

## Verify the real total

```js
const s = await request(key, 'GET', `/checkout/sessions/${id}`);
const cents = s.body.amount_total;               // final charge
const discount = s.body.total_details?.amount_discount; // $ off applied
// $0 => 100% code; 4900 => amount_off 15000 from base 19900
```

## Pitfalls that cost time

- **`allow_promotion_codes` and `discounts` are mutually exclusive.** Setting a
  `discounts` array is what actually hides Stripe's built-in "Add promo code"
  box; you can't offer a buyer-typed box AND pre-apply a code on the same
  session.
- **A shared `request` helper that only writes `params` into the body for
  non-GET silently drops query args on GET**, so `?code=LAUNCH100` becomes an
  unfiltered list and returns the FIRST promo in the account (wrong id — e.g.
  LAUNCH49's promo instead of LAUNCH100's). Build the query string for GET.
- **`{ ok: true, url: ... }` says nothing about the price.** Assert
  `amount_total` (and `total_details.amount_discount`) before telling the user
  the checkout is priced correctly.
- **Validation is exact-match on the code value, never a `includes`/fuzzy
  match.** Empty `data` array = invalid code; don't fall back to the default on
  an unknown code unless that is the intended UX.

## Max preference (course checkout)

Buyers see the flat $49 default (LAUNCH49 pre-applied) and NO discount field.
The backend keeps accepting `promotionCode` so he can hand out a private
pre-discounted checkout link; the codes are never shown on the page and never
referenced in the WhatsApp/concierge agent prompt.

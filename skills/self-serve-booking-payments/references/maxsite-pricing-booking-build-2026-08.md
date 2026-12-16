# maxpetrusenko.com — Paid Booking/Pricing Build (2026-08-05)

Worked example: adding a self-serve paid booking surface to a Next.js 15 site
deployed on Cloudflare Pages (edge runtime). Goal was promoting Max's $150/hr
AI consulting: dedicated /pricing page + Stripe checkout + calendar booking +
analytics + expert positioning, all NDA-safe (client work can't be named).

## Decisions (Max, 2026-08-05)

1. Dedicated /pricing page with $150/hr + Stripe checkout + calendar booking.
2. Price schema in structured data: YES (PriceSpecification, USD 150, HUR).
3. Weekly article from best-performing SMM post of the week. NO news lanes.
4. YES — pursue client permission for anonymized outcome stats. PLUS analytics:
   session duration, click paths, popular content.

## Files built (maxpetrusenko.com/nextjs)

- `lib/pricing.ts` — single source of truth: AI_CONSULTING_RATE_USD ($150),
  HOUR_BLOCKS (1/5/10), blockPriceUsd, WHAT_AN_HOUR_BUYS, ENGAGEMENT_SHAPES,
  HOW_IT_WORKS, CALENDAR_CONFIG (TidyCal bookingUrl from env).
- `app/api/checkout/route.ts` — Stripe Checkout Session via REST fetch,
  edge-safe with NO SDK dependency:
  POST https://api.stripe.com/v1/checkout/sessions, form-encoded body,
  `Authorization: Bearer $STRIPE_SECRET_KEY`,
  mode=payment, `line_items[0][price_data][unit_amount]` = hours*150*100,
  product_data name/description + metadata hours/rate,
  success_url=`{base}/pricing?checkout=success&hours=N`, cancel_url likewise.
  Validates hours against an allowlist; returns 503 with a clear message when
  STRIPE_SECRET_KEY is unset (good for pre-config smoke tests).
- `components/booking/PrepaidHours.tsx` (client) — POSTs /api/checkout,
  tracks begin_checkout + cta_click, redirects to returned url, loading/error.
- `components/booking/CalendarBooking.tsx` (client) — TidyCal iframe embed
  (src from env, ~640px, lazy) with an email/concierge fallback panel when the
  URL is unset; calendar_view / calendar_open events.
- `lib/analytics/track.ts` + `components/analytics/EngagementTracker.tsx` —
  GA4-gated analytics (NEXT_PUBLIC_GA_ENABLED=true):
  - engagement heartbeats at 10s/30s/60s with page_path (session duration);
  - delegated click capture: any element with `data-track="label"` → cta_click,
    external-origin links → outbound_click (what users click);
  - every event tagged page_path (popularity by page).
- `app/pricing/page.tsx` — hero, proof strip, what-an-hour-buys, engagement
  shapes, prepaid blocks, calendar, how-it-works, FAQ, email capture. JSON-LD:
  generatePricingServiceSchema + generatePricingFAQSchema + breadcrumbs + Person.
- `lib/seo/pricing-faq.ts` + `lib/seo/pricing-faq.test.mjs` — FAQ entries shared
  by visible section AND schema (same pattern as home-faq); test asserts the
  rate text ("$150", "per hour").
- Schema additions in `lib/seo/structured-data.ts`:
  generatePricingServiceSchema() — ProfessionalService + makesOffer with
  PriceSpecification { price: 150, priceCurrency: "USD", unitCode: "HUR" } +
  per-block Offers; generatePricingFAQSchema().
- Wiring: nav "Pricing" after Tech; homepage badge → Link to /pricing; /tech
  dark-zone pricing CTA band; sitemap static entry; .env.local.example
  (STRIPE_SECRET_KEY, NEXT_PUBLIC_SITE_URL, NEXT_PUBLIC_TIDYCAL_URL);
  concierge pricing-intent reply now states $150/hr; home-faq + tech FAQ
  answers state the rate.

## Doppler / tool state (checked 2026-08-05)

- Doppler CLI: there is NO `doppler secrets list` subcommand. Use
  `doppler secrets --project api_keys --config dev --only-names` (names only,
  values masked). Check existence with `--only-names | grep`, never `get`.
  Layout: one project `api_keys`, configs dev/dev_personal/stg/prd; app keys
  get UPPER_APP_PREFIX (e.g. GEO_ANALYZER_STRIPE_SECRET_KEY).
- No site-level STRIPE_SECRET_KEY in Doppler for maxpetrusenko.com. Only other
  products' keys exist (GEO_ANALYZER_STRIPE_*, MASS_UNFOLLOW_EXTENSION_STRIPE_*)
  — do NOT reuse those for a new checkout without Max's explicit account call.
- Calendar product Max already pays for = TidyCal (AppSumo lifetime $29, order
  2026-04-08). SMM API = Late (AppSumo $116.10, 2025-10-29) — already the
  social-publisher backend.
- Calendar embed: TidyCal iframe (src=NEXT_PUBLIC_TIDYCAL_URL, 640px, lazy),
  graceful email fallback when unset. TidyCal can also collect payments at
  booking time (Stripe/PayPal in TidyCal settings) — offer this when the user
  wants paid-first scheduling without Stripe Checkout.

## AppSumo / owned-tool discovery pattern

To find which SaaS Max already pays for (before wiring a new integration),
scan local Apple Mail for purchase receipts:

```python
# ~/Library/Mail/V10/*.emlx — Apple Mail stores one .emlx per message
# BytesParser(policy=policy.default); filter '[Gmail].mbox/All Mail.mbox/'
# or 'Sent Mail.mbox'; match From/Subject containing 'AppSumo' and
# 'Order Confirmation:'; regex product names in body.
```

Worked: `Order Confirmation: TidyCal` and `Order Confirmation: Late` found in
seconds. Redact order numbers/emails in any output. GBrain did NOT have this —
mail is the source of truth for AppSumo purchases.

## Verification gotchas

- Next.js renders client-component text with HTML comments between text nodes
  (`Buy <!-- -->1<!-- -->h`), so `grep 'Buy 1h'` fails. Grep `data-track`
  attributes or the raw section HTML instead.
- Runtime smoke test: start built app on a port
  (`npm run start -- -p 3999` in background), then curl /pricing and grep for
  `$150`, `PriceSpecification`, `FAQPage`, sitemap entry, and POST
  /api/checkout expecting the clean 503 until the key is set.
- Tests: `node --import ./scripts/register-ts-tests.mjs --test lib/seo/pricing-faq.test.mjs`,
  `npx tsc --noEmit`, `npm run build`.

## Open items (as of 2026-08-05)

Max to provide: (1) TidyCal booking URL to set NEXT_PUBLIC_TIDYCAL_URL;
(2) which Stripe account/key to use for checkout; (3) flip
NEXT_PUBLIC_GA_ENABLED=true. Then deploy to Cloudflare Pages and verify live.
Weekly article loop (best SMM post → article) is the next content phase.

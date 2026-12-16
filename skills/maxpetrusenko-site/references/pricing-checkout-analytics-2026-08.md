# Pricing / Checkout / Analytics Build — 2026-08-05

Session: Max approved a plan to promote a $150/hr AI consulting rate on
maxpetrusenko.com with a dedicated page + Stripe + calendar booking + analytics
(duration, clicks, popular content). Decisions: dedicated /pricing page, price
schema YES, weekly article from best SMM post (no news), client permission for
anonymized stats.

Plan doc (canonical, has full status + go-live list):
`~/Desktop/Projects/maxpetrusenko.com/nextjs/docs/plans/ai-consulting-rate-expert-positioning.md`

## Files created

- `lib/pricing.ts` — rate + blocks + copy + CALENDAR_CONFIG (single source of truth)
- `app/pricing/page.tsx` — server component; hero, proof strip, blocks, FAQ, capture
- `app/api/checkout/route.ts` — POST /api/checkout {hours} → Stripe Checkout URL
- `lib/analytics/track.ts` — gated trackEvent/trackCta/trackCheckout/trackEngagement
- `components/analytics/EngagementTracker.tsx` — heartbeats + delegated click capture
- `components/booking/CalendarBooking.tsx` — Cal.com inline embed + email fallback
- `components/booking/PrepaidHours.tsx` — client component, POSTs to /api/checkout
- `lib/seo/pricing-faq.ts` + `lib/seo/pricing-faq.test.mjs` — FAQ source + tests

## Files modified

- `lib/seo/structured-data.ts` — generatePricingServiceSchema (Offer +
  PriceSpecification 150 USD unitCode HUR), generatePricingFAQSchema; tech FAQ
  "how do you price" answer now states $150/hr
- `lib/seo/home-faq.ts` — added "What does AI consulting cost?" (tech lane)
- `config/site.ts` — nav: Pricing after Tech
- `app/page.tsx` — stale "Open for Q2 projects" badge → "Now booking — AI
  consulting $150/hr →" linking /pricing
- `app/tech/page.tsx` — pricing CTA band at end of dark-zone section
- `app/layout.tsx` — mounted <EngagementTracker />
- `app/sitemap.ts` — added /pricing to manual static list
- `.env.local.example` — added STRIPE_SECRET_KEY, NEXT_PUBLIC_SITE_URL,
  NEXT_PUBLIC_CAL_USERNAME, NEXT_PUBLIC_CAL_EVENT_SLUG, NEXT_PUBLIC_CAL_BOOKING_URL
- `lib/concierge/lead.ts` — pricing intent reply mentions $150/hr + /pricing

## Stripe Checkout on edge runtime (no SDK) — the pattern

stripe-node doesn't play nice on CF Pages edge; plain REST fetch does:

```ts
// app/api/checkout/route.ts
export const runtime = "edge";
const STRIPE_API = "https://api.stripe.com/v1";
function formEncode(params: Record<string, string>): string {
  return Object.entries(params).map(([k, v]) =>
    `${encodeURIComponent(k)}=${encodeURIComponent(v)}`).join("&");
}
// POST body form-encoded to /checkout/sessions with:
//   Authorization: Bearer ${process.env.STRIPE_SECRET_KEY}
//   Content-Type: application/x-www-form-urlencoded
// fields: mode=payment, line_items[0][quantity]=1,
//   line_items[0][price_data][currency]=usd,
//   line_items[0][price_data][unit_amount]=<cents>,
//   line_items[0][price_data][product_data][name]=...,
//   success_url / cancel_url (origin from NEXT_PUBLIC_SITE_URL || request origin)
// returns { url } → client redirects (window.location.href = url)
```

Allowed hours validated server-side (Set [1,2,3,4,5,8,10,20,40]); missing
STRIPE_SECRET_KEY returns 503 "Stripe is not configured yet" — the API is
graceful before config, not broken.

## Analytics — the pattern

Root layout mounts `<EngagementTracker />` once. It:
1. sets setTimeout heartbeats at 10s/30s/60s → gtag "engagement" with
   engagement_time_sec + page_path (session duration by page)
2. document-level click listener (delegated): [data-track] → cta_click with
   cta_label; external-origin <a> → outbound_click with url + link_text

Everything gated on `NEXT_PUBLIC_GA_ENABLED === "true"` AND real GA ID, same
gate as the existing `components/analytics/GoogleAnalytics.tsx` loader.

## Verification transcript (what "done" looked like)

- `npx tsc --noEmit` clean
- pricing-faq tests + home-faq tests: 7/7 pass
- `npm run build` passes; /pricing listed in build output
- Runtime smoke via `next start -p 3999` + curl:
  - /pricing → HTTP 200, `$150` present, PriceSpecification ×1, FAQPage ×1
  - sitemap.xml contains https://www.maxpetrusenko.com/pricing
  - POST /api/checkout {hours:5} → 503 "Stripe is not configured yet" (expected)
  - Buy buttons present as data-track="pricing_checkout_1h/5h/10h" — plain
    text grep for "Buy 1h" FAILS because Next SSR injects <!-- --> comments
    between text nodes.

## Go-live checklist (still pending as of this session)

1. STRIPE_SECRET_KEY (live sk_live_...) in Doppler / CF Pages env
2. NEXT_PUBLIC_CAL_USERNAME (+ event slug) or keep email fallback
3. NEXT_PUBLIC_GA_ENABLED=true to start collecting (local + prod)
4. Deploy to Cloudflare Pages + verify /pricing live
5. Start weekly article loop (best SMM post → data/articles/*.md)

## Future work noted

- "How I work" positioning section on /tech
- Anonymized engagements page (client written permission for outcome stats)
- Publish AI Infra / LLM Evals backlog series (already seeded in article-backlog.ts)

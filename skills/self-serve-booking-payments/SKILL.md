---
name: self-serve-booking-payments
description: "Use when adding paid booking surfaces to Max's public sites."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [stripe, checkout, booking, calendar, analytics, pricing, payments, nextjs, public-site]
    related_skills: [public-web-property-ops, secure-secrets, max-social-publisher]
---

# Self-Serve Booking & Payments (public sites)

## Overview

Use this when Max wants to sell services from a public site: an hourly rate,
prepaid hour blocks, calendar booking, or conversion analytics. Covers the
repeatable build pattern for a Next.js/Cloudflare-Pages site, the
prerequisites to check before writing code, and how to verify the surface
actually works.

First worked example: maxpetrusenko.com `/pricing` ($150/hr AI consulting) —
full detail in `references/maxsite-pricing-booking-build-2026-08.md`.

## Before writing code

1. **Check Doppler for keys first.** There is NO `doppler secrets list`
   subcommand. Use:
   ```bash
   doppler secrets --project api_keys --config dev --only-names | grep -iE 'STRIPE|CAL'
   ```
   Layout: one project `api_keys`, configs dev/dev_personal/stg/prd; shared
   provider keys keep natural names; app keys get an UPPER_APP_PREFIX.
   Keys that exist for OTHER products (GEO_ANALYZER_STRIPE_*,
   MASS_UNFOLLOW_EXTENSION_STRIPE_*) are NOT free to reuse — confirm which
   Stripe account a new checkout should use with Max.
2. **Inventory tools he already pays for** before wiring a new calendar or
   payments provider. AppSumo purchases are discoverable by scanning local
   Apple Mail (`~/Library/Mail/V10/*.emlx`) for `Order Confirmation:` subjects
   from `AppSumo <support@appsumo.com>` — parse with Python
   `BytesParser(policy=policy.default)` + `decode_header`, filter the
   `[Gmail].mbox/All Mail.mbox/` path. GBrain does NOT index AppSumo purchases;
   mail is the source of truth. Known: TidyCal (calendar, $29 lifetime
   2026-04-08), Late (SMM API, $116.10 2025-10-29).
3. **Prefer the paid calendar he already has.** TidyCal embeds via a simple
   iframe (`src=NEXT_PUBLIC_TIDYCAL_URL`, ~640px, lazy). TidyCal can also
   collect payments at booking time (Stripe/PayPal in its settings) — offer
   that when paid-first scheduling is wanted without Stripe Checkout.

## Multiple Stripe accounts: pin the account, never the default

Max's machine has several Stripe accounts (unfollow-x, Tantra Studio, and others), and standing rule is
that an action for one product must never touch another product's account — he will say so as
"use <account> for <project>, don't use <other> for it". Treat that as a hard constraint on every read
AND write, for the whole session, and repeat it verbatim in any lane brief that touches Stripe.

- **Prove the account by ID before acting, and again before reporting.** Read `id` plus
  `business_profile.name` from `GET https://api.stripe.com/v1/account` with the exact key you are about
  to use, and assert it equals the intended `acct_…`. A key's name, file, or Doppler secret name is not
  evidence of which account it belongs to — one project holds keys for several accounts, and two keys can
  share a tail. Never report "done" with only a business name or a key prefix as the evidence.
- **The Stripe CLI's default project is machine-global state; a bare `stripe` command is not safe.**
  `~/.config/stripe/config.toml` holds one section per account (plus a top-level `project-name`), so any
  process that runs `stripe login` — including a subagent lane reaching for the account it needs — can
  rewrite that file, add another account, and re-point the DEFAULT for every later session. Pass
  credentials explicitly on every invocation (`stripe --api-key "$KEY" …` with the key read from the
  secret store), never rely on the default profile, and never run `stripe login` as a way to "switch
  account".
- **Do not hand-write a live key into that config file — the CLI ignores it.** It prints `Livemode value
  found for the field 'live_mode_api_key' in your config file. Livemode values from the config file will
  be redacted and will not be used`, so an account cannot be pinned by editing the file, and the file ends
  up carrying secret material for nothing. Keep it free of `*_mode_api_key` values and verify the account
  through the API instead.
- **Read-only access to the forbidden account is still touching it.** Querying the other account "just to
  check which is which" is the thing being prohibited; verify identity from the key belonging to the
  intended account, not by probing the other one.
- **After any fan-out or long session, re-check the global Stripe state.** Read the config, confirm the
  default project, strip secret values from it (`chmod 600`), and inspect the CLI's own timestamped
  `config.toml.bak.*` — a stray login leaves another account's key material there, and any restricted key
  it created must be revoked by Max in the dashboard (name the key's last 4 chars and its expiry so he can
  find it). Then state which account ID every lane's writes landed on.

Depth, with the exact commands and the restore recipe: `references/stripe-account-guard.md`.

## Core pattern (Next.js, edge runtime)

- **Single source of truth** for the rate: `lib/pricing.ts` exporting the
  hourly rate, hour blocks, prices, engagement shapes — used by page, API,
  FAQ schema, and tests. Never hardcode the rate in multiple files.
- **Stripe Checkout without the SDK** (works on edge):
  `POST https://api.stripe.com/v1/checkout/sessions` via fetch, form-encoded,
  `Authorization: Bearer $STRIPE_SECRET_KEY`, `mode=payment`,
  `line_items[0][price_data][unit_amount]` = hours*rate*100, product metadata,
  success_url/cancel_url on the site. Validate hours against an allowlist.
  Return 503 with a clear message when the key is unset — that makes
  pre-config smoke tests clean.
- **Calendar embed** client component with graceful fallback: iframe when the
  env URL is set, email/concierge panel when it isn't. Never render a broken
  embed section.
- **GA4 conversion analytics** gated on `NEXT_PUBLIC_GA_ENABLED=true`:
  engagement heartbeats at 10s/30s/60s (session duration), delegated click
  capture (any `data-track="label"` → cta_click; external-origin links →
  outbound_click), every event tagged page_path (popularity).
- **Price schema**: `PriceSpecification { price, priceCurrency: "USD",
  unitCode: "HUR" }` inside `makesOffer` on a ProfessionalService node + a
  FAQPage schema, so search and LLM answers surface the exact rate.
- **FAQ shared source**: one entries file feeding both the visible FAQ section
  and the JSON-LD (same pattern as the site's home-faq), with a test asserting
  the rate text.
- **Wiring checklist**: nav entry, homepage CTA badge, service-page CTA band,
  sitemap static entry, concierge/pricing-intent reply states the rate,
  .env.local.example updated with the new env names.

## Promo codes & discounts (Stripe Checkout)

Always-on rules for any checkout whose price can be adjusted by a code:

- **`allow_promotion_codes` and `discounts` are mutually exclusive on one
  session.** To pre-apply a default price (e.g. launch $49 from a $199 base)
  you MUST use `discounts: [{ promotion_code: <id> }]`; a buyer-typed code
  box is `allow_promotion_codes: true`. You cannot have both — setting the
  `discounts` array is what silently hides the Stripe "Discount code" box,
  so a `promotionCode` param only reaches Stripe when the session is built
  with `discounts`.
- **Resolve a human code to its Stripe id** by listing the code, then take
  `data[0].id`: `GET /v1/promotion_codes?code=<CODE>&limit=1`. The `code`
  filter is exact (case-insensitive on the code, Stripe normalizes), and an
  unknown code returns an empty `data` array, not an error — treat empty as
  `invalid_discount_code`, never as a silent fallback to the default.
- **A generic fetch wrapper must append params to the URL for GET requests.**
  A shared `request(key, 'GET', path, params)` helper that only writes
  `params` into the body for non-GET silently drops every query arg, so
  `?code=LAUNCH100` becomes an unfiltered list request and returns the WRONG
  promo (first `data[0]`). Build the query string for GET; only set a body
  for POST/PUT/DELETE.
- **Verify the real total, not the request echo.** After creating a session,
  `GET /v1/checkout/sessions/<id>` and read `amount_total` (cents) plus
  `total_details.amount_discount`. $49 (amount_off $150) and $0 (100% off)
  are the two outcomes to assert — a session object that says `ok:true`
  proves nothing about the final charge.

**Max's standing rule on codes:** discount codes are a PRIVATE sharing
surface. Never render a public discount-code input on the page and never
reference the codes in the WhatsApp/concierge agent prompt — buyers get a
flat default price and an optional field only if Max explicitly asks. When
he asks to "remove it from the UI," delete the field/JS from the marketing
page but keep the backend `promotionCode` path so a direct checkout link can
still apply a code he hands out privately.

## Selling ACCESS TO CONTENT (a course, a video library)

The service path above assumes he is selling his own time. Selling access to a library adds two gates
that come BEFORE any checkout code, and both are cheap to get wrong.

- **Reconcile the price in every place it is stated before wiring checkout:** page copy, the JSON-LD
  (`offers.price` / `PriceSpecification`), any FAQ answer that repeats the number, and the Stripe
  price object. When the number the user says in chat differs from the number already published, that
  is a pricing DECISION — a price change, a launch price, or a second tier — so name the conflict and
  ask which is authoritative. Creating a Stripe price at the new number while the page and schema
  still advertise the old one ships a page that contradicts its own checkout, and the mismatch is
  invisible in the Stripe dashboard.
- **Confirm the content is his to sell before the checkout goes live.** A library that is a third
  party's catalogue — their brand watermark burned into every frame, their episode titles, their
  instructors — is redistribution, not a product, no matter what was paid to obtain it. Say it in one
  line, ask for the distribution right explicitly, and keep building the parts that are needed either
  way (nav entry, page, upload, entitlement) instead of stalling the whole task on the answer. This is
  the one place where the flag outranks momentum, and he wants it raised before launch, not after.

### Two gates, and ownership is the first one

"Can we sell this on <marketplace>?" is two questions with separate evidence, and answering only one of
them is the failure mode. State both in the verdict:

1. **Ownership** — is the library his to distribute at all?
2. **Channel policy** — may it be sold on that marketplace, through that marketplace's processors?

They never substitute. Content can be spotless and still not his; content can be unambiguously his and
still barred by the channel's payment partners. Ownership outranks, because a policy-clean listing of
unowned content is a rights problem in a compliance costume, and a marketplace is the most PUBLIC
version of it: the listing names the seller, the lesson titles carry the upstream instructors' names,
and the marketplace's own merchant-of-record identity is what absorbs the takedown.

**Prove provenance from the artifact, not from the folder name.** A directory called `shibari` proves
nothing. What does:

- **Upstream instructor names inside the paths** — `.../basic-knots-by-<instructor>`,
  `.../<instructor>-hip-harness`, `.../<instructor>s-tk`. Cross-check each against the upstream site's
  own instructor page before naming it.
- **A scrape cache left beside the media** — `_cache/<collection>.collection.html` plus
  `.program.html` pairs are captured upstream product pages; `_renames.jsonl` / `_index.jsonl` are
  bulk-install bookkeeping.
- **The directory tree matching the upstream nav one for one**, including the upstream's own category
  names promoted to folders.
- **A purpose-built de-branding tool** — a script whose stored template is the upstream's title card,
  plus a state doc naming the exact block being cut ("black leader, safety slate, pink <BRAND> card").
- **The SHIPPING catalogue, not just the disk.** Read the app's own `lib/*catalog*.json`: if the lesson
  titles are the upstream's episode titles, the provenance problem is in the product the buyer gets.
- **A missing licence.** Search both hosts for `*licen*`, `*agreement*`, `*contract*`, `*permission*`.
  Finding none is not proof none exists, so report "I could not find one, what are the terms" rather
  than an accusation.

State the asymmetry rather than averaging it: a doc calling the library "licensed" is an assertion,
while a de-branding pass over the same files is evidence pointing the other way.

**Run the channel's content test against the DELIVERED content, never the category word.** Tantra,
massage and shibari read as adult to a model and not necessarily to a payment processor. Read the
platform's own stated test (Gumroad's: "is the average customer buying this product because it is
presented in a sexually appealing way?"), read the upstream producer's own content statement, and
check whether the delivered lesson titles are technique or gratification. Declaring an adult-content
violation from the genre alone is a wrong verdict and Max will correct it.

**Rewording a listing to slip a policy test converts one violation into two.** When the platform's test
is the product rather than the copy, an innocuous sales page over explicit lesson titles is the
original violation plus `deceptive marketing practices`. The tell worth handing him: the video titles
sit inside the members area, so the mismatch is visible to buyer and reviewer at the same moment, and
an innocuous listing is more likely to clear Discover and therefore attracts more eyes.

**Ask for written pre-clearance before listing, not after a flag.** Marketplace policy pages invite
exactly this, one email, dated, is the only thing that protects a balance later, and it costs nothing.

Platform clauses, the pre-clearance shape, and why a marketplace adds risk without adding capability
for these products: `references/marketplace-policy-gates.md`.
- **Paid media needs an entitlement gate, not an obscure URL.** A public bucket plus a path nobody
  links is not delivery: private objects, minted as short-lived signed URLs, released only to a
  verified buyer inside the app. Check what object storage the app ALREADY has before assuming it
  fits — an integration sized for small profile uploads (per-file MB cap) is not a course-video path,
  which needs the multipart/s3 route. Mechanics: skill `cloudflare-r2-private-delivery`.

### Prove the money path without charging anyone
- **Mint a real Checkout Session on the live key, read it back, then EXPIRE it.** Run the app locally against the live keys, POST its own checkout endpoint, then `GET /v1/checkout/sessions/<id>?expand[]=line_items` and assert `mode`, `amount_total`, the line-item price id and the metadata. Finish with `POST /v1/checkout/sessions/<id>/expire` → `status: expired`, which makes the session you created for testing unpayable. This is the only check that exercises the real key + price wiring; a unit test with a fake key proves just that the request builder runs. Assert the amount against the LIVE price object, since that is where the number actually lives.
- **Probe the DEPLOYED endpoint — not only a local run — when the question is "what does the live site actually sell?"** POST the payload the page itself sends (some backends also pick the product from the `referer`, so send that too) to the live app and read the created session's line items. Assert the LINE ITEM's product description and `price` id rather than the total: an auto-applied promotion code makes the amount ambiguous, so a reduced total cannot distinguish a discount from the wrong product. A `200` whose line item names a different product than the page advertises is the real failure — the storefront and the app deploy from different hosts, so the live page can be selling a course the live app build has never heard of (a backend that ignores an unknown parameter answers `200` with a wrong-but-plausible default). Expire every session you created and say so. Deploy-surface skew checks: skill `prod-app-infra-triage`.
- **Check the LIVE webhook URL against a path your code serves.** `GET /v1/webhook_endpoints` and compare every `url` to the routes you implemented. A buyer can pay successfully while the endpoint points at a path that 404s — nothing in the payment flow reports it, and the entitlement silently never grants. When Stripe already has an older path live (`/webhooks/stripe`) and the new code serves another (`/api/stripe/webhook`), serve BOTH by aliasing the legacy path in the router rather than re-pointing Stripe, so paid events never fall in the gap. Duplicate endpoint records for the same URL + event are common: keep one, delete the rest.
- **Add the price id as a named secret and verify it landed.** `doppler secrets set <APP>_STRIPE_<PRODUCT>_PRICE_ID=price_… -p api_keys -c prd --silent`, then confirm with `doppler secrets -p api_keys -c prd --only-names | grep -i <product>`; `doppler secrets get <name>` answering "Could not find requested secret" is the only reliable not-set signal, and code that falls back to a hardcoded price id hides that gap. Read the tool's own output rather than `$?` here — `cmd | tail; echo $?` reports TAIL's exit status, so a green `$?` after a pipe proves nothing (`set -o pipefail`, or check the output).

## Verification

- `npx tsc --noEmit`, `npm run build`, and the repo's node --import tests.
- Runtime smoke: start built app on a port, curl the page and grep for the
  rate, `PriceSpecification`, `FAQPage`, sitemap entry; POST the checkout API
  and expect the clean 503 until the key is set.
- **Gotcha**: Next.js SSR inserts HTML comments between text nodes
  (`Buy <!-- -->1<!-- -->h`), so grepping button text fails — grep
  `data-track` attributes or raw section HTML instead.

## References

- `references/maxsite-pricing-booking-build-2026-08.md` — full worked example:
  file-by-file build, Doppler/tool state, AppSumo discovery pattern, open items.
- `references/stripe-promo-discounts-applying.md` — applying a Stripe promo
  code as a default discount (or accepting a buyer code): `discounts` vs
  `allow_promotion_codes` mutual-exclusion, resolve code→promo id, form-encoded
  session, verify `amount_total`/`amount_discount`, and the GET query-param
  trap in a shared fetch helper.
- `references/stripe-account-guard.md` — multi-account guard: identify an account by ID (not key
  name), why the Stripe CLI's default project and its config file cannot be trusted to pick the right
  account, and the post-session restore/inspection recipe.
- `references/tidycal-booking-type-creation-2026-08.md` — creating/editing
  TidyCal booking types via AX automation when TCC blocks screen capture:
  $1-per-booking default trap, stale dashboard AX price labels, public-page
  verification, coordinate drift between captures.
- `references/marketplace-policy-gates.md` — selling a course through a third-party
  marketplace: the quoted policy clauses and the content test, fee/Discover/MoR
  mechanics, written pre-clearance, why a marketplace adds risk without capability
  when the site already runs Stripe + R2, the high-risk-processor category, and cover
  art specs plus the compliance rail for the artwork.

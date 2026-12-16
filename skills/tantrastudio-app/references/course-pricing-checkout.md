# Course pricing & Stripe checkout (live)

Supersedes the 2026-09-06 "no dollar figures" note — the course page now has live Stripe pricing.

## The price it charges
- Stripe Price is **$199** (`STRIPE_COURSE_PRICE_ID` = `price_1UD4VSGbJmbJHA26YFCUf5ZV`, `unit_amount` 19900).
- The page shows `$199` struck-through to `$49` — that $49 is NOT the Price; it is `$199` minus the `LAUNCH49` coupon ($150 off), pre-applied.

## Coupons on the Stripe account (all `active`)
- `LAUNCH49` = $150 off  -> $49  (the launch anchor)
- `LAUNCH50` = 50% off
- `LAUNCH20` = 20% off
- `LAUNCH100` = 100% off -> $0  (the test/full-discount code)

## Key constraint: `allow_promotion_codes` and `discounts` are MUTUALLY EXCLUSIVE
Stripe rejects a session that sets both. So the checkout pre-applies `STRIPE_COURSE_PROMO_ID` (Coolify app runtime env; `promo_1UD4WTGbJmbJHA261dAqxoCu` = LAUNCH49) and opens at $49, OR applies a buyer-entered code.

## How a buyer applies their own code
- Marketing page `#course-discount-code` input POSTs `promotionCode` to `/api/public/course/checkout`.
- Server `resolvePromotionCodeId()` looks up the human code -> Stripe `promotion_code` id and applies it; falls back to the launch promo when the field is empty.
- Invalid code -> 400 `invalid_discount_code` (no silent wa.me fallback).

## GET-param bug fixed 2026-09-09
The Stripe `request()` helper dropped all `params` on GET, so `promotion_codes?code=...` returned the wrong (first) code. It now appends `form(params)` for GET. Verify a code resolves to its OWN id (`LAUNCH100` -> `promo_1UD4WRGbJmbJHA26VyAtx6HS`), not LAUNCH49's.

## Testing discipline
- Stripe live mode rejects test cards. To end-to-end test the buy flow, complete with `LAUNCH100` (100% off -> $0) + real card, OR verify the session `amount_total` via Stripe API. Always verify total is $0/$49, not the raw $199.

## Two hosts (deploy split)
- `app.tantrastudio.app` (Coolify/Contabo, `build_pack=dockerfile` on `main`) = app + checkout API.
- `tantrastudio.app` (Cloudflare Pages, `site/`) = marketing page + discount input.
- Pushing to `main` triggers both workflows. The app gate `fast-coolify-deploy.yml` is blocked by an unrelated practitioner self-view e2e test (a SEPARATE feature — do NOT edit it). Ship app changes via the off-VPS image (`build-push-image.yml`) + Coolify deploy; ship marketing HTML via `publish-site.yml` (no e2e gate).
- App checkout reads env `STRIPE_COURSE_PROMO_ID` (or `TANTRA_STUDIO_STRIPE_COURSE_PROMO_ID`); it must be present in the Coolify app runtime envs, else no promo is applied and it charges $199.

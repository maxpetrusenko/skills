# TantraStudio marketing-site funnel pages (`tantrastudio.app`, static `site/`)

Applies when building or editing sales, course, or lead-magnet pages on the static marketing site (repo `tantraStudio/site/`, served by Cloudflare Pages). Separate from the Next.js app under `app/`. The model to copy is `site/sessions/tantra-online-course.html` — read it first.

## File + chrome conventions
- Course/session/funnel pages live flat in `site/sessions/<slug>.html`; canonical URL is `https://tantrastudio.app/sessions/<slug>`.
- Reuse the page chrome VERBATIM from a sibling session page: the `.site-header` block (with the `.nav-drop` / `.drop-menu` / `.drop-grid` markup) and the `.site-footer` block. The nav CSS depends on that exact class structure — do not hand-roll it.
- Per-page CSS goes in an embedded `<style>` in `<head>`, referencing the shared tokens from `site/assets/site.css` (`--bg`, `--card`, `--ink`, `--muted`, `--accent`, `--accent-deep`, `--dark`, `--line`, `--line-dark`, `--radius`). Link it as `/assets/site.css?v=<version>` and `/assets/chat.css?v=<version>` using the version string already on sibling pages.
- Scripts at the end of `<body>`: `/assets/chat.js?v=2` and `/assets/analytics.js` (defer). Fire `window.__track('<event>', {...})` for analytics; `window.__openChat()` opens the concierge.
- `--display` is NOT defined in `site.css`. Course pages reference `var(--display)` but it resolves to nothing and falls back to Inter. Use `var(--sans)` for headings; never rely on `--display`.
- Add new URLs to `site/sitemap.xml`.

## Asset paths (a frequent 404 source)
- Session images are NESTED: `/assets/session-imgs/<name>.jpg` (e.g. `couples-tantra.jpg`), not `/assets/<name>.jpg`.
- Top-level assets sit at `/assets/<name>` (e.g. `free-flow-shibari.jpg`, `logo.png`, `zarya-*.jpg`).
- Before referencing any image, list `site/assets` and `site/assets/session-imgs` (or grep) to confirm the real path. A wrong path silently 404s; the browser console shows it.

## Buy / checkout wiring
- One-time purchase: `POST https://app.tantrastudio.app/api/public/course/checkout` with `{ email }` returns `{ checkoutUrl }`; then `window.location.href = checkoutUrl`. Server side: `src/stripe.js` `createCheckoutSession` (Stripe `mode: payment`), price from `STRIPE_COURSE_PRICE_ID`; webhook `checkout.session.completed` enrolls the buyer and emails a magic link. The endpoint hard-maps to the Tantra course price, so a different product needs its own price ID / route.
- There is NO subscription route yet. Selling a subscription requires a new recurring-price route (e.g. `/api/public/course/checkout-subscription`, `mode: subscription`) plus a recurring Stripe price. Until it exists, point subscription CTAs at a clearly-commented placeholder constant.
- The only email-capture endpoint is `app/api/public/waitlist`, which REQUIRES a `city` (it is for local-session leads) — not suitable for an online-course magnet. A magnet needs its own lead endpoint / email provider; wire it as a commented constant.
- ALWAYS pair every checkout / capture CTA with a WhatsApp fallback (`https://wa.me/19542759666?text=...`) on fetch failure, so a buyer is never blocked. Copy the inline pattern from `tantra-online-course.html`.

## Combo pricing + checkout order-bump upsell (Max's preference)
- Preferred course monetisation is a COMBO shown side by side: subscription (Monthly + Annual, annual discounted / free trial) AND one-time Lifetime. Feature the Annual card as the "Best value" anchor.
- Add a pre-checkout order-bump modal (the shibaristudy technique): clicking a plan opens a dark modal offering the NEXT tier up at a limited-time discount — crossed-out anchor price then a discounted amount, prominent gold "Accept Offer" vs muted "No thanks", plus first-charge fine print ("Free for 7 days … discounted first charge … then $X per period").
- Drive it from a JS `UPSELLS` object keyed by plan (`monthly` → annual, `annual` → lifetime, `lifetime` → null = straight to checkout). Stash the clicked plan on the overlay element so "No thanks" checks out exactly what the buyer clicked.

## Placeholders while content / access is pending
- Max often greenlights the build BEFORE prices, names, and Stripe access land. Ship with obvious bracketed placeholders he can find-and-replace: `[Course Name]`, `[Instructor Name]`, `[NN]` modules, `[XX]` lessons, `$[XX]` monthly, `$[LIFETIME]`, `[ANCHOR]` was-price, `[NN]%`.
- Do NOT invent real-looking prices or stats. Keep endpoints as commented constants with WhatsApp fallback, and in the hand-off report exactly which wiring is pending.
- Do NOT deploy while placeholders are live — publishing dummy prices is worse than waiting. Offer a Cloudflare preview / temporary subdomain for phone review instead.

## Local build + QA loop (verify without deploying)
- Serve the static site (background): `cd site && python3 -m http.server 8788`, then load `http://localhost:8788/sessions/<slug>.html`.
- Headless verify with the gstack browse binary:
  `B="$HOME/.hermes/skills/gstack/browse/dist/browse"`
  `$B goto <url>`; `$B console --errors`; `$B network` (grep for 404 / 5xx); `$B viewport 1280x900` then `$B viewport 390x844` with `$B js "<expr>"` to assert no horizontal overflow (`document.documentElement.scrollWidth <= clientWidth`), grid column counts, and nav-toggle display; `$B screenshot <path>` for full-page evidence.
- Expected responsive breakpoints (from `site.css`): `.nav-toggle` appears at `max-width:900px`; pricing grids collapse to 1 col at `max-width:860px`; stats grid goes 2-up at `max-width:720px`. Confirm BOTH ~1280 and ~390 widths before declaring a page responsive.
- Full-page screenshots can exceed the vision API size cap; downscale first (`sips -s format jpeg -Z 1000 in.png --out out.jpg`) before vision-checking.

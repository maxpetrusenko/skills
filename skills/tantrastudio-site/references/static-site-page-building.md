# tantrastudio.app static marketing site — page building

Applies to the static `site/` folder (Cloudflare Pages), esp. course/sales funnels.
Sibling model to copy: `site/sessions/tantra-online-course.html`.

## Hard-won pitfalls

- **Use RELATIVE asset paths (`../assets/...`), NOT root-absolute (`/assets/...`).**
  Pages under `site/sessions/` opened directly from disk (file://) 404 on every
  `/assets/*` request, so the page renders unstyled (Times, transparent bg, no images/JS).
  Production serves clean URLs with NO trailing slash (`/sessions/<slug>` -> 200;
  `.html` and trailing-slash 308-redirect to the clean URL), so `../assets/` resolves to
  `/assets/` — works BOTH served and from disk. Keep internal nav links absolute.
- **`var(--display)` is NOT defined in site.css** — the tantra course page's "display" font
  silently falls back to Inter (--sans). Don't rely on a display font.
- Reuse site.css tokens: Inter sans, amber `--accent:#fec76f` / `--accent-deep:#e0a63f`,
  dark `--dark:#111110`, `--bg:#e8e8e5`. Sections: `.section` / `.section.alt` (dark).

## Buy / checkout wiring

- Course CTA POSTs `https://app.tantrastudio.app/api/public/course/checkout` — Stripe hosted
  Checkout, `mode:'payment'` (ONE-TIME), price from env `STRIPE_COURSE_PRICE_ID`. On failure
  the page falls back to a wa.me link so a buyer is never blocked.
- **Subscription (recurring) checkout does NOT exist yet** — needs a new route + a recurring
  Stripe price. The one-time endpoint is bound to the tantra price, so a second product needs
  its own price.
- Lead capture: the only endpoint is `app/api/public/waitlist`, which REQUIRES `city`
  (local-session leads). Not suitable for an online-course email magnet — needs a course-lead endpoint.

## Checkout upsell = order-bump modal (Max's reference technique)

On plan click, show a "Limited-Time Offer" modal that upgrades to the NEXT tier at a discounted
FIRST charge: crossed-out anchor -> discounted price, big gold "Accept Offer" + muted "No thanks",
and fine print ("Free for 7 days… then $[full] every [period]"). Reference: shibaristudy.com.

## Pricing model Max chose for the shibari course

COMBO = subscription (monthly + annual, annual ~20% off, featured "best value") **plus**
one-time lifetime access. Research: shibaristudy is subscription-only; the combo captures both
recurring buyers and commitment-averse buyers.

## Verify before reporting

Use gstack browse `~/.hermes/skills/gstack/browse/dist/browse`: `goto` (http://localhost or
file:// scoped to cwd/TMPDIR), `viewport WxH`, `js "..."`, `screenshot path`, `console --errors`,
`network`. Confirm: no console errors, no 404s, no horizontal overflow, expected grid columns,
body bg `rgb(232,232,229)`, font Inter, hero image `naturalWidth>0`.

## Pages built (2026-09)

- `site/sessions/shibari.html` — course page (hero, stats, curriculum, showcase, why, benefits,
  combo pricing, guarantee, FAQ, upsell modal). Nav "Shibari course" now resolves here.
- `site/sessions/shibari-guide.html` — lead magnet (free starter guide -> email capture -> soft CTA).
- Both added to `site/sitemap.xml`. Existing `/blog/shibari` is a separate article — no collision.

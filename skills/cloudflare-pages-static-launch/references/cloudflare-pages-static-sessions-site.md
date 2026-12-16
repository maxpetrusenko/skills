# Cloudflare Pages — Static HTML Sessions Site: Tantra Studio Pattern

## Deploy command (static HTML, no build step)

```bash
cd site && wrangler pages deploy . --project-name=tantra-studio --branch=main
```

- Run from inside `site/` directory (NOT repo root).
- No build step — pure static HTML.
- `branch=main` deploys to production.
- Output: `https://<id>.tantra-studio.pages.dev` — use this for immediate verification before custom domain catches up.
- Custom domain (`tantrastudio.app`) lags ~30s; verify against pages.dev URL first, then retry custom domain.

## Post-deploy verification sequence

```bash
sleep 6
# pages.dev quick checks
curl -s https://<id>.tantra-studio.pages.dev/sessions | grep -c "lingam"   # expect ≥1
curl -s -o /dev/null -w "%{http_code}" https://<id>.tantra-studio.pages.dev/sessions/lingam-healing  # 200
curl -s -o /dev/null -w "%{http_code}" https://<id>.tantra-studio.pages.dev/sessions/yoni-healing  # 200
# then custom domain
curl -s -o /dev/null -w "%{http_code}" https://tantrastudio.app/sessions   # 200
curl -s -o /dev/null -w "%{http_code}" https://tantrastudio.app/sessions/lingam-healing  # 200
curl -s -o /dev/null -w "%{http_code}" https://tantrastudio.app/sessions/yoni-healing  # 200
```

## Card-grid equal-height fix (CSS)

**Problem**: `.media-card` items in a `.grid` render with uneven heights within the same row (e.g., ~317px vs ~161px). `.media-card` uses `display: flex; flex-direction: column` with `.media-body { flex: 1 }` — without `align-items: stretch` on the parent grid, items only grow to their content height.

**Fix** in `site/assets/site.css`:
```css
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 20px; align-items: stretch; }
.grid > .media-card { height: auto; min-height: 100%; }
```

## New sessions detail page checklist

Every new `/sessions/<name>.html` detail page needs ALL of:

### 1. Chat widget markup (required on every page)
```html
<link rel="stylesheet" href="/assets/chat.css">
<!-- .chat-toggle + .chat-panel markup — copy exactly from existing pages -->
<script src="/assets/chat.js" defer></script>
```

### 2. JSON-LD — ProfessionalService + FAQPage
```json
{
  "@context": "https://schema.org",
  "@type": "ProfessionalService",
  "name": "X Healing — Tantra Studio",
  "description": "...",
  "url": "https://tantrastudio.app/sessions/x-healing",
  "provider": { "@type": "Organization", "name": "Tantra Studio", "url": "https://tantrastudio.app/" },
  "serviceType": "X Healing",
  "areaServed": { "@type": "Place", "name": "Ubud, Bali" },
  "offers": { "@type": "Offer", "price": "222", "priceCurrency": "USD", "description": "Indicative price — varies by practitioner, confirmed privately." }
}
```
FAQPage with 6 Q&As including:
- "Is it sexual?" → "No. Healing bodywork. Never sexual."
- "What to expect?"
- "Who is it for?"
- "How is it different from tantra massage?"
- "Availability and booking"
- "Price"

### 3. A/B test markup on price fact pills
```html
<span class="detail-fact price-fact" data-ab data-ab-price><span class="lbl">Price</span><span class="val">from $222</span></span>
<span data-ab-cta style="display:none" class="detail-fact"><span class="lbl">Price</span><span class="val"><a href="https://wa.me/19542759666?text=..." target="_blank" rel="noopener" style="color:#25D366;font-weight:600;text-decoration:none">Message for pricing →</a></span></span>
```

### 4. detail-hero fact pills
- Duration (~120 minutes or "2 hours")
- Format (1:1 private)
- Practitioners (Selected — by inquiry) or Format
- Price fact pill with A/B markup

### 5. WhatsApp CTA
```html
<a class="btn primary" href="https://wa.me/19542759666?text=Hi%2C%20I%27d%20like%20to%20ask%20about%20..." ...>Ask about X on WhatsApp</a>
```

### 6. Canonical URL
```html
<link rel="canonical" href="https://tantrastudio.app/sessions/x-healing">
```

### 7. Boundaries language
Explicit statement: "this is NOT a sexual service", "no happy endings", "consent-led", "no genital sexual activity in standard sessions", "availability confirmed privately before booking".

## Sessions hub card ordering convention

Max's priority order (flagship first):
1. **Private tantra massage** (`private-tantra-massage.html`) — tag: `Flagship`, ~120 min, from $222
2. **Lingam healing + Yoni healing** — side by side, same practice-block, from $222 / 2 hours each
3. **Deep repatterning** — from $222
4. **Couples tantra** — from $400
5. **90-minute reset** — tag: `First visit`, demoted to last (lightest entry, NOT the lead)

## sitemap.xml update rule for new session pages

When adding `/sessions/<name>.html`:
- Insert after `private-tantra-massage` entry (follows card order).
- Keep `90-minute-reset` at the end of the session pages section.
- All session pages: `<priority>0.8</priority>`, `<changefreq>monthly</changefreq>`.

## llms.txt update rule for new session pages

Core pages list must reflect the same card order. Add:
```
- [Lingam Healing](https://tantrastudio.app/sessions/lingam-healing) — pelvic-region somatic healing for men; consent-led, non-sexual. ~2 hours. From $222.
- [Yoni Healing](https://tantrastudio.app/sessions/yoni-healing) — pelvic-region somatic healing for women; consent-led, non-sexual. ~2 hours. From $222.
```

## Pricing conventions (Tantra Studio)

| Session | Price |
|---------|-------|
| Private 1:1 (2h tantra massage) | from $222 |
| Lingam / Yoni healing | from $222, "2 hours" label |
| Deep repatterning | from $222 |
| Couples | from $400 |
| 90-minute reset | from $222 |

- Always: "indicative, varies by practitioner — confirmed privately"
- Never invent other prices.

## Clean URLs on CF Pages vs local preview

- **CF Pages**: serves `lingam-healing.html` at `/sessions/lingam-healing` (no .html suffix). Always verify with clean URLs.
- **Local Python http.server**: requires `.html` suffix — `/sessions/lingam-healing.html` not `/sessions/lingam-healing`.

## Blog links vs session detail pages

If informational blog posts exist (e.g., `/blog/lingam-healing`, `/blog/yoni-healing`) alongside new session detail pages, the practice-links in the sessions hub cards should point to the session detail pages (`/sessions/lingam-healing`), not the blog posts. Blog posts remain as educational content; session detail pages are the booking-relevant surfaces.

## Key wrangler output to capture

After deploy, save:
- The `id` from `https://<id>.tantra-studio.pages.dev` — used for immediate verification before custom domain updates.
- The full `wrangler pages deploy` output (exit_code, deployment ID).

## Asset paths: served vs opened locally

Root-absolute asset URLs (`/assets/site.css`, `/assets/*.jpg`, `/assets/chat.js`) resolve ONLY when the page is served from the domain root. Opened directly from disk (`file://…/site/sessions/foo.html`) every `/assets/*` request 404s (`ERR_FILE_NOT_FOUND`) → no CSS/JS/images → the page renders unstyled (computed `body` = transparent + Times).

Fix: for any page under a subdirectory, reference assets RELATIVELY (`../assets/…`) and keep internal nav links (`/sessions`, `/blog`) absolute. Correct in both contexts: CF Pages serves the clean URL (`/sessions/foo`) as 200 with NO trailing slash (`.html` and trailing-slash variants 308 to it), so `../assets/` resolves to `/assets/`; from the local file it resolves to the sibling `assets/` dir. Only the `src`/`href` asset refs change — leave og/twitter/JSON-LD absolute URLs and nav links untouched.

Verify both paths before declaring done:
- Served: `python3 -m http.server 8788` from `site/`, load `http://localhost:8788/sessions/foo.html`, confirm no console/network 404s.
- Local: open `file://…/site/sessions/foo.html`; computed `body` background/font must equal the real theme and a hero `img.naturalWidth > 0`.

## Course / sales-funnel page pattern

Start from `site/sessions/tantra-online-course.html` — it is the proven model. Copy its chrome (header nav + footer, `/assets/chat.js?v=2`, `/assets/analytics.js`) and add a page-local `<style>` reusing the `site.css` tokens (`--bg --card --ink --ink-2 --muted --muted-dark --accent --accent-deep --dark --line --line-dark --sans --radius`). There is NO `--display` token (undefined → falls back to Inter) — use `var(--sans)`.

Section order that works: hero (eyebrow → H1 → promise → lede → ✓ bullets → CTAs → trust line → hero image) → dark members/at-home stats band → curriculum (numbered modules + lesson counts) → "what you'll learn" showcase cards → "why choose" + price-note → dark benefits → pricing → guarantee → FAQ (`<details class="faq-item">`).

Buy path: CTAs `fetch('https://app.tantrastudio.app/api/public/course/checkout', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({email:''})})` → `{checkoutUrl}` → redirect; on ANY failure fall back to `https://wa.me/19542759666?text=…` so a buyer is never blocked. Server side this is a one-time Stripe session (`mode:'payment'`, price from `STRIPE_COURSE_PRICE_ID`). A SUBSCRIPTION route does NOT exist yet — recurring plans need a new `mode:'subscription'` endpoint + a recurring price.

Magnet email capture: `app/api/public/waitlist` REQUIRES `city` (it is for local session leads) — do NOT reuse it for an online-course lead magnet. Point the magnet form at a dedicated course-lead endpoint (placeholder until wired) with a WhatsApp fallback and a success state.

Add every new page to `site/sitemap.xml` (course `0.9`, magnet `0.8`).

## Checkout upsell / order-bump modal (plan upgrade at discount)

Technique Max asked for: when the buyer clicks a plan, show a dark "Limited-Time Offer" modal upgrading them to the NEXT tier at a discounted FIRST charge. Contents: crossed-out anchor price → discounted price + `/per`, offer banner ("Limited-Time Offer: N% off <tier>"), gold "Accept Offer" + muted "No thanks", and first-charge fine print ("Free for 7 days. With this coupon you'll be charged the discounted price of $X for the first charge. Then you'll pay $Y every <period>.").

Implement data-driven: an `UPSELLS` object keyed by the clicked plan (`monthly → annual`, `annual → lifetime`, `lifetime → null` = straight to checkout); plan buttons carry `data-plan`; accept routes to `openCheckout(upsellPlan)`, decline/close/overlay-click/Escape routes to `openCheckout(clickedPlan)`. Keep every amount/percent a bracketed placeholder until real prices land.

## Content sourcing boundary (do not skip)

Never download/rip a third party's paid content (e.g. a competitor course behind signed Mux/HLS tokens) and re-host it on R2 to resell. That is copyright infringement and puts the domain (DMCA), the Stripe/Mux/Cloudflare accounts (ToS termination), and the tantra brand at legal and reputational risk. Before building ANY "download → mini 4TB → R2" pipeline, require a WRITTEN license/reseller/distribution agreement naming the content. Without one, offer instead: affiliate/reseller partnership, a license deal with individual artists, or original production. The R2 + short-lived-signed-URL pipeline itself is fine for content Max owns or licenses.

## Verification tooling for new pages

gstack headless browser: `B="$HOME/.hermes/skills/gstack/browse/dist/browse"`. Commands: `$B goto <url>`, `$B console --errors`, `$B network`, `$B viewport 1280x900` / `390x844`, `$B js "<expr>"`, `$B screenshot <path>` (full page). Assert with `js`:
- no horizontal overflow: `document.documentElement.scrollWidth > clientWidth` must be false.
- responsive grid: pricing `gridTemplateColumns` = 3 cols desktop → 1 col mobile; stats 4 → 2; `.nav-toggle` display `none` desktop → `flex` at ≤900px.
- modal: click a `[data-plan]` button, then `#upsell-overlay` classList contains `open`.
gstack `file://` is scoped to cwd/TMPDIR — to test a local open, copy the page + its `assets/` into a temp dir preserving `sessions/` + `assets/` structure, then `goto file:///tmp/<dir>/sessions/foo.html`.

Placeholders: Max supplies names/prices later, so ship bracketed tokens (`[Course Name]`, `[Instructor Name]`, `[XX]`, `$[LIFETIME]`) rather than inventing them.

Promotion gate, though: placeholders are right to SHIP but a page still showing
`[XX]` / `[00]` / `$[LIFETIME]` must not be promoted (nav link, marketing, link
sharing) until the values land. Audit before promoting:
`grep -oE '\[[A-Za-z-]+\]' <page>`. A live page whose price reads `$[XX]` costs
the brand more than the page being absent.

## Dark practice-page treatment + looping video background

Light/editorial pages (`site.css`) and the dark practice pages are two separate
systems. The dark video pages (`sessions/lingam-healing.html`,
`yoni-healing.html`, `tantra-for-women.html`) load ONLY
`/assets/dark-article.css` (+ `chat.css`) — never `site.css`.

`dark-article.css` supplies `#bgwrap` (fixed, z-index 0), `#video` (`object-fit:
cover`), `#scrim` (the gradient that keeps text readable over motion), `#grain`,
the dark header/nav, and `main{position:relative;z-index:10}`. The body
background sits behind the fixed video, so the video stays visible — do not
"fix" it by making the body transparent.

To convert a page that was built on `site.css` layout classes (`.section`,
`.wrap`, `.btn`, `.eyebrow`):

1. `<meta name="color-scheme" content="dark">` and `theme-color` `#141f1c`.
2. KEEP the `site.css` link (the layout classes live there) and add
   `<link rel="stylesheet" href="/assets/dark-article.css?v=20260909">` AFTER
   it, so the dark tokens and body background win.
3. Insert the background block immediately after `<body>`:
   ```html
   <div id="bgwrap">
     <video id="video" muted playsinline loop autoplay preload="auto" aria-hidden="true">
       <source src="/assets/videos/<name>.webm?v=1" type="video/webm" />
       <source src="/assets/videos/<name>.mp4?v=1" type="video/mp4" />
     </video>
     <div id="scrim"></div><div id="grain"></div>
   </div>
   ```
4. Append a token/override block to the page's own `<style>`.
   `dark-article.css` defines only `--dark --dark2 --ink --muted --accent
   --accent-deep --line --sans --display`; the light tokens `--ink-2 --card
   --muted-dark --line-dark --shadow-lg` remain at their light values and MUST be
   redefined, or cards/tables render as pale panels on black. Set `--accent-deep`
   to the gold accent — as a brown it is unreadable on dark.
5. `.btn` is NOT in `dark-article.css`. Every dark page defines it in its own
   inline style; copy that block (`.btn.primary` = gold on `#1c1510`, padding
   15px 28px, radius 8px). Without it `.btn.primary` inherits the light theme's
   `background: var(--dark)` — a near-black button on a black page.
6. Give content-bearing surfaces a semi-opaque dark plate
   (`background: rgba(12,18,16,.72)` and up) so text stays legible over moving
   video, and let prose sections stay transparent so the video reads through.

### Verify the video, not just the screenshot

A still cannot prove a video is playing, and "the element exists in the HTML"
proves even less. Assert DOM state:

```bash
browser-use --session <name> open "<url>?cb=$(date +%s)"
browser-use --session <name> eval "(() => {const v=document.getElementById('video'); return JSON.stringify({readyState:v.readyState,paused:v.paused,w:v.videoWidth,h:v.videoHeight,t:+v.currentTime.toFixed(1),src:(v.currentSrc||'').split('/').pop()});})()"
browser-use --session <name> screenshot /tmp/render.png   # then vision-check the theme
```

Expect `readyState: 4`, `paused: false`, a real `videoWidth`, a rising
`currentTime`, the `.webm` source selected, and `#scrim`/`#grain` present. The
screenshot pass is for theme/layout only (dark theme applied, headline
readable, no unstyled blocks).

### Video asset encoding

Match the existing set: ~60s loop, no audio, mp4 (h264 CRF 28, `+faststart`) plus
webm (vp9 CRF 36, `-row-mt 1`), into `site/assets/videos/<name>.{mp4,webm}`. To
bring a bright source down to the other practice pages' brightness, filter before
encoding: `-vf "eq=brightness=-0.08:saturation=0.88"`.

ALWAYS verify an encode. A write that runs out of disk leaves a file that still
exists at a plausible size and is silently truncated:

```bash
ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 <file>  # a real duration
ffmpeg -v error -i <file> -f null - 2>&1 | head                             # must print nothing
```

`duration=N/A` together with `File ended prematurely` = truncated (seen as a
7,340,032-byte webm that looks fine to `ls` and `ffprobe -show_streams`).
Re-encode once there is disk space; never ship it. A vp9 pass over a few minutes
of video outruns a foreground timeout — run it as a background process and check
the exit status instead of trusting a "success" you did not observe.

## Public hero and og:image content check

`og:image` is the picture that renders in every WhatsApp, LinkedIn, X and Google
link preview — audit it separately from the hero. Vision-check images before a
page goes public: a partially nude crop that reads as considered art on the page
is still what someone's colleagues see in a chat preview. This brand is anonymous
and reputation-sensitive, so prefer rope/texture/craft stills or clothed context
shots over explicit body imagery. Alt text must describe what is actually in
frame — the site's existing convention describes macramé as macramé, and a
mislabeled "rope" alt is an accessibility fault, not a style choice.

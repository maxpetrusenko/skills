# Header UI overflow fix — tantrastudio.app (2026-08-14)

Commits `f40060f` + `1c01ebe` on main, deployed via `site-tools/publish.sh`.

## Symptom

Max reported "same screenshot, same UI issues" after the favicon/og:image
deploy. The SEO/meta fixes were correct but INVISIBLE; the real complaint was
rendered header layout. Apple Vision OCR of his screenshot (`2422x1316`, which
is 1211x658 CSS @2x) read the header as:

```
TantraStudioApproach        <- brand glued to first nav link
Sessions
Modalities
...
Start an
inquiry                     <- CTA wrapped to two lines
```

## Root causes

1. Brand markup had NO space: `<span>Tantra<em>Studio</em></span>` →
   rendered "TantraStudio".
2. 9 nav links + CTA exceeded the 1080px `.header-inner` container at desktop
   width; `.nav` had gap 24px and no `white-space: nowrap`, so links squeezed,
   brand collided with "Approach", and the CTA text wrapped.
3. Mobile (≤480px) was worse: nav + CTA clipped off-screen entirely.

## Fixes

HTML (all 71 files):
- `<span>Tantra<em>Studio</em></span>` → `<span>Tantra&nbsp;<em>Studio</em></span>`

CSS (`site/assets/site.css` header block):
- `.brand` / `.nav a` / `.nav a.cta`: `white-space: nowrap`
- `.brand` and `.nav a.cta`: `flex-shrink: 0`
- `.header-inner`: `gap: 16px; flex-wrap: nowrap;`
- `.nav`: gap 24px → 18px, add `min-width: 0`

New breakpoints:
- `@media (max-width: 980px)`: tighter header gap/padding, brand 1.1rem, nav
  gap 12px, nav font 0.82rem, CTA padding 8px 14px
- `@media (max-width: 860px)`: hide `[href="/research"]` and
  `[href="/referral"]` (still reachable in footer)
- `@media (max-width: 720px)`: hide modalities/research/referral/
  practitioners/trust; keep Approach/Sessions/Blog/FAQ + CTA
- `@media (max-width: 480px)`: keep only Sessions + CTA; brand 1.05rem,
  logo 28px, CTA padding 8px 12px font 0.76rem

Hidden links remain accessible via the site footer (all pages have a full
footer nav).

## Verification workflow (worked)

1. Reproduce the user's exact viewport, not a default one. Their screenshot
   was 2422x1316 @2x = 1211x658 CSS:
   ```
   B="$HOME/.hermes/skills/gstack/browse/dist/browse"
   export PATH="$HOME/.bun/bin:$PATH"
   export BROWSE_SERVER_SCRIPT="$HOME/Desktop/Projects/oss/gstack/browse/src/server.ts"
   $B viewport 1211x658 --scale 2
   $B goto https://tantrastudio.app/sessions
   $B screenshot ".site-header" /tmp/header.png
   ```
2. Read RENDERED text via Apple Vision OCR (more reliable than the vision
   model, which truncated): `swift /tmp/ocr.swift /tmp/header.png`
   - Desktop pass: "Tantra Studio Approach Sessions Modalities Research Blog
     Referral FAQ Practitioners Trust Start an inquiry" all on one line.
   - Mobile pass (375x812): "Tantra Studio Sessions Start an inquiry".
3. Deploy then VERIFY THE BROWSER ISN'T SERVING STALE CSS. After the first
   deploy the headless browser still showed the old mobile layout because the
   page load predated propagation — check with:
   ```
   $B js "fetch('/assets/site.css').then(r=>r.text()).then(t=>t.includes('max-width: 480px')?'NEW_CSS':'OLD_CSS')"
   ```
   or navigate to `https://tantrastudio.app/?v=2` (cache-busting query param)
   before re-screenshotting.

## Related lesson

SEO/meta fixes (favicon, og:image, titles) never change what the user sees in
the browser. When Max says "same screenshot / nothing was pushed", first
determine whether the complaint is about VISIBLE rendered UI — audit the
screenshot for layout bugs before assuming deploy failure. He asked to "name
the issues first" — give the audit list before fixing.

# Responsive mobile nav menu (hamburger + accordion) — tantrastudio.app

The static marketing site nav is a **desktop hover-dropdown** that becomes a
**mobile hamburger + tap-to-expand accordion** at `@media (max-width: 900px)`.
The hamburger button (`.nav-toggle`) and the accordion JS live in
`site/assets/chat.js` (appended `Mobile nav: hamburger + accordion` block); the
CSS lives in `site/assets/site.css`. Drive it with Playwright at the user's
real viewport (390x844, `is_mobile=True`) and reproduce the actual interaction
(tap hamburger, tap the accordion row) — measuring only the closed state hides
regressions.

## The real mobile bug class: leftover desktop layout properties

Symptom: expand an accordion (Practice / Practitioners) and the submenu items
(men / women / couples / teachings …) start **off-screen left**. Measured:
`left:-144px, right:176, width:320, transform:matrix(1,0,0,1,-160,0)`,
`position:static`.

Root cause: the desktop rule
`.nav .drop-menu { position:absolute; top:calc(100%+10px); left:50%;
transform:translateX(-50%); width:320px; … }` is inherited by the mobile
accordion. Setting `position:static` neutralizes `left`/`top`, but a
**`transform` applies even to a `position:static` element**, so the submenu is
still shifted left by half its own width. The `.nav-drop:hover` /
`.nav-drop:focus-within .drop-menu` rule ALSO sets
`transform:translateX(-50%)` and, being **higher specificity (0,4,0) than the
plain reset (0,2,0)**, re-applies the transform on tap.

Generalizable rule: when re-purposing a desktop-positioned element for mobile,
reset **every** layout property the desktop rule sets (`top/left/right/bottom/
transform/width/margin`), not just `position`. And if the desktop rule has
higher specificity (a `:hover`/`:focus-within` variant), you must **match or
exceed that specificity or use `!important`** — otherwise the desktop rule wins.

Working mobile reset (inside the 900px block, after the `display:none` rule):

```css
.nav .drop-menu { display: none; position: static; top: auto; left: auto; right: auto; bottom: auto;
  transform: none !important; width: auto; margin: 0; opacity: 1; visibility: visible;
  pointer-events: auto; box-shadow: none; border: none; background: transparent;
  padding: 0 0 10px 14px; min-width: 0; max-width: none; }
.nav .nav-drop:hover .drop-menu, .nav .nav-drop:focus-within .drop-menu { transform: none !important; left: auto; }
```

## Self-contained pages ignore `site.css`

Find pages that do **not** link `site.css` but carry their own inline `<style>`
with `.nav`/`.drop-menu` rules (e.g. `sessions/tantra-for-women.html` — the
dark, full-bleed-video theme). A fix to `site.css` will NOT reach them; apply
the **same reset inline** in that page's `@media(max-width:900px)` block. Find
them with: any `<head>` without `site.css` link AND inline `drop-menu` style.
The dark page still loads `/assets/chat.js`, so the hamburger + accordion JS
works there — a "no JS toggles nav-open" warning about such a page is almost
always wrong; verify by driving it before believing it.

## iOS Safari specifics

- Use `max-height: calc(100dvh - 90px)` with a `100vh` fallback (dynamic
  viewport height; `100vh` includes the URL-bar region so the panel overshoots
  the fold).
- A translucent sticky header + `backdrop-filter: blur` bleeds page content
  through the open menu on iOS. When the menu opens, give the header/panel a
  **solid `background: var(--bg)`** and `backdrop-filter: none`.

## Playwright regression gate (static site)

`tests/browser/mobile-nav.spec.ts`, `tests/e2e/serve-static.mjs`,
`playwright.static.config.ts` — wired as `mobile-nav-test` in
`.github/workflows/publish-site.yml`. Run: `SITE_DIR="${PWD}/site" pnpm exec
playwright test --config=playwright.static.config.ts`. Key patterns:

- Serve `site/` via a `node` static server, not `wrangler`. The config
  `webServer` starts it; `SITE_DIR` env lets it target a clean tree in CI.
- `waitUntil: "domcontentloaded"` + a fixed settle, **not `networkidle`** — the
  `tantra-for-women` page has a full-bleed looping `<video>` that keeps the
  network busy forever.
- Assert the expanded submenu stays inside the viewport, with a poll for the
  transition to settle: `r.left > -8 && r.right <= innerWidth + 8`.

## Other findings for this site

- Chasing a "menu overlays the page" report: check BOTH the closed state
  (nothing covering content) and the expanded accordion (no off-screen shift).
  The desktop-emulated viewport can render fine while a real iPhone shows the
  leak — reproduce with `isMobile=True` and the exact tap sequence.
- `.chat-toggle` is `position:fixed; right/bottom`, so on mobile add footer
  bottom clearance (`padding-bottom: calc(60px + 92px)` inside a 600px media
  query) so the last content scrolls above it.
- Google News SWG `publisher.js` injects an invisible 4x4px service iframe at
  `(-10,-10)`; hide it with `iframe[src*="swg"], iframe[src*="serviceiframe"]
  { display:none !important; visibility:hidden !important; }`.
